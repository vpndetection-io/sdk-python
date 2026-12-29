"""The asyncio client.

Mirrors `client.py` field for field; only the waiting differs. The two are written out
rather than shared because every difference between them is an `await`, and the wrappers
that hide that are harder to read than the duplication.
"""

from __future__ import annotations

import asyncio
import builtins
import os
import threading
from collections.abc import Awaitable, Callable, Iterable, Mapping, Sequence
from types import TracebackType
from typing import Any, NamedTuple, Self, TypeVar

import httpx

from ._core import (
    DEFAULT_BASE_URL,
    DEFAULT_CACHE_MAX_SIZE,
    DEFAULT_CACHE_TTL,
    DEFAULT_CONCURRENCY,
    DEFAULT_DOWNLOADS_LIMIT,
    DEFAULT_RETRIES,
    DEFAULT_TIMEOUT,
    DEVICE_CODE_GRANT,
    OAUTH_DEVICE_AUTHORIZATION_PATH,
    OAUTH_METADATA_PATH,
    OAUTH_REGISTER_PATH,
    OAUTH_REVOKE_PATH,
    OAUTH_TOKEN_PATH,
    POLL_DEADLINE_CAP,
    TRANSFER_CHUNK_BYTES,
    Abandoned,
    Address,
    AsyncClock,
    Cache,
    Flights,
    Key,
    as_error,
    assert_whole_transfer,
    authorization_url,
    batch_answers,
    batch_body,
    batch_chunks,
    batch_request,
    build_async_transfer_client,
    build_client,
    call_retries,
    check_address,
    check_addresses,
    check_base_url,
    check_client_concurrency,
    check_concurrency,
    check_ip_address,
    check_retries,
    check_timeout,
    check_user_agent,
    check_user_agents,
    checksums_of,
    create_pkce,
    databases_of,
    downloads_of,
    entitlement_of,
    entry_of,
    landed_error,
    metadata_of,
    oauth_body,
    oauth_request_async,
    own_answer,
    parse_body,
    part_file,
    pkce_challenge,
    raise_if_capped,
    redirect_location,
    registration_body,
    request_async,
    retry_delay,
    split_login,
    storage_refusal,
    transferred_async,
    unsendable,
)
from ._generated.api.database import (
    database_checksum,
    database_metadata,
    download_database,
    list_databases,
    list_downloads,
)
from ._generated.api.entitlement import my_entitlement
from ._generated.api.lookup import lookup_batch, lookup_ip, lookup_my_ip
from ._generated.client import AuthenticatedClient
from ._generated.models.database import Database
from ._generated.models.database_metadata import DatabaseMetadata
from ._generated.models.download import Download
from ._generated.models.entitlement import Entitlement
from ._generated.types import UNSET
from .bogon import bogon_result, carried, is_bogon
from .errors import OauthError, OauthExpiredTokenError, VPNDetectionError
from .models import (
    ClientRegistration,
    DeviceAuthorization,
    Format,
    OauthMetadata,
    Pkce,
    Result,
    TokenResponse,
    to_client_registration,
    to_device_authorization,
    to_oauth_metadata,
    to_result,
    to_token_response,
    wire_format,
)

__all__ = ["AsyncDatabaseApi", "AsyncOauthApi", "AsyncVPNDetection"]

T = TypeVar("T")

# Past this many, an event loop that isn't running is forgotten too: one dropped without
# being closed would otherwise be held, with its connections, for good.
_LOOPS_KEPT = 32


class _PerLoop(NamedTuple):
    """What one event loop holds: its connections, and the requests its tasks share."""

    client: AuthenticatedClient
    transfer: httpx.AsyncClient
    flights: Flights


class AsyncVPNDetection:
    """A client for the VPNDetection API, for asyncio.

    Identical in behavior to `VPNDetection`, including the per-instance cache and the
    bogon short-circuit, and `api_key` is the same: create a free key in the console at
    https://app.vpndetection.io. Close it with `await client.aclose()`, or use it as an
    async context manager.

    One client may serve one event loop after another, as each `asyncio.run` is, or several
    at once: each loop gets connections and requests in flight of its own, and the cache is
    shared by them all. A `transport` you pass is the one thing they would share besides, so
    pass one that keeps connections only to a client a single loop uses.
    """

    database: AsyncDatabaseApi
    """The licensed dataset downloads, for keys that carry the `db.download` scope."""

    oauth: AsyncOauthApi
    """Signing a person in with OAuth, to hand a program on their machine one of their keys."""

    def __init__(
        self,
        api_key: str | None = None,
        *,
        base_url: str = DEFAULT_BASE_URL,
        cache: bool = True,
        cache_max_size: int = DEFAULT_CACHE_MAX_SIZE,
        cache_ttl: float = DEFAULT_CACHE_TTL,
        concurrency: int = DEFAULT_CONCURRENCY,
        retries: float = DEFAULT_RETRIES,
        timeout: float | None = DEFAULT_TIMEOUT,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        timeout = check_timeout(timeout)
        concurrency = check_client_concurrency(concurrency)
        # Built before any connection, so a size or TTL no cache can keep is refused with
        # nothing opened.
        self._cache = Cache(cache_max_size, cache_ttl) if cache else None
        # A user and password in the base URL go on each request as a header, and are kept in
        # no URL.
        base_url = check_base_url(base_url)
        clean, auth = split_login(base_url)

        def connections() -> tuple[AuthenticatedClient, httpx.AsyncClient]:
            return (
                build_client(api_key, clean, timeout, transport, auth),
                build_async_transfer_client(timeout, transport),
            )

        # Built now, so what they refuse is refused here, and handed to the first loop.
        self._connect = connections
        self._unused: tuple[AuthenticatedClient, httpx.AsyncClient] | None = connections()
        self._loops: dict[asyncio.AbstractEventLoop, _PerLoop] = {}
        self._loops_lock = threading.Lock()
        self._closed = False
        self._base_url = clean
        self._concurrency = concurrency
        self._retries = check_retries(retries)
        self._timeout = timeout
        self.database = AsyncDatabaseApi(self)
        self.oauth = AsyncOauthApi(self)

    def is_bogon(self, ip: str) -> bool:
        """Whether an address is private, loopback, link-local, documentation, multicast
        or otherwise not routable, including the IPv6 equivalents and the 6to4 and
        Teredo ranges.

        Answered from a local table, so it is a plain function rather than a coroutine.
        """
        return is_bogon(ip)

    async def lookup(
        self,
        ip: Address,
        *,
        user_agent: str | None = None,
        retries: float | None = None,
        timeout: float | None = None,
    ) -> Result:
        """Classify one address, given as a string or an `ipaddress` address. Anything else,
        and text that is no IPv4 or IPv6 address, is a `bad_request` with nothing sent.

        A bogon is answered locally and never reaches the network. Everything else is
        served, then cached for this instance. Calls that miss the cache while a request
        for their address is in flight, a batch's included, await that request rather than
        sending their own, and take its answer, sent under the options of the call that led
        it. A caller cancelled while it leads one hands it on: a waiter asks again.

        `user_agent` is the `User-Agent` of the client that came from this address: on a
        plan that answers it, the answer's `user_agent` then says whose bot it names and
        whether this address is it. The empty string sends none. An answer to one is cached
        apart from the address's plain answer and from another agent's, and a bogon carries
        none.

        An answer that ever carries `cap_reached` true raises `CappedAnswerError`, a
        `VPNDetectionError` of kind `quota_exceeded` (`retryable` false, `status` 200) with the
        answer as its `result`: a cached one raises again on every call, for the minute it is
        held. A spent quota is a `429` without `Retry-After`, raised as `quota_exceeded` and
        never retried. A bogon never raises.
        """
        # Here as well as in _bound: a bogon or a cached answer returns before any request.
        check_timeout(timeout)
        call_retries(retries)
        agent = check_user_agent(user_agent)
        ip = carried(check_address(ip))
        if is_bogon(ip):
            return bogon_result(ip)
        check_ip_address(ip)
        return raise_if_capped(own_answer(await self._answer((ip, agent), retries, timeout)))

    async def _answer(self, key: Key, retries: float | None, timeout: float | None) -> Result:
        """The answer for an address, a capped one included: the cache holds it a minute,
        and `lookup` raises it for every caller."""
        if self._cache is None:
            return await self._serve(key, retries, timeout)
        while True:
            hit = self._cache.get(key)
            if hit is not None:
                return hit
            flights = self._here().flights
            led, joined = flights.board([key])
            if key in led:
                return await self._lead(flights, key, led[key], retries, timeout)
            try:
                # Shielded, so a waiter cancelled cancels only itself.
                result: Result = await asyncio.shield(joined[key])
                return result
            except VPNDetectionError as err:
                raise landed_error(err) from None
            except Abandoned:
                continue

    async def _lead(
        self, flights: Flights, key: Key, flight: Any, retries: float | None, timeout: float | None
    ) -> Result:
        assert self._cache is not None
        try:
            # A request that landed between the miss and boarding cached its answer before
            # it left the board, so it is found here.
            result = self._cache.get(key)
            if result is None:
                result = await self._serve(key, retries, timeout)
        except VPNDetectionError as err:
            flights.land(key, flight, err)
            raise
        except BaseException:
            flights.land(key, flight, Abandoned())
            raise
        self._cache.put(key, result)
        flights.land(key, flight, result)
        return result

    async def _serve(self, key: Key, retries: float | None, timeout: float | None) -> Result:
        ip, agent = key

        async def call() -> Result:
            res = await request_async(
                lookup_ip,
                self._client,
                self._bound(timeout),
                decode=False,
                ip=ip,
                user_agent=agent or UNSET,
            )
            return parse_body(res, to_result)

        return await self._retrying(call, self._retries if retries is None else retries)

    async def my_ip(
        self,
        *,
        user_agent: str | None = None,
        retries: float | None = None,
        timeout: float | None = None,
    ) -> Result:
        """Classify the address this client is calling from.

        The same answer `lookup` would give for that address, counted against your
        organization's quota the same way. The address is the one our edge observed, so a
        call made through a proxy or a VPN reports the exit it left through - usually the
        point of asking.

        Deliberately NOT cached. The cache is keyed by address, and which address this
        is IS the question: a machine that moves between networks would otherwise be
        told where it used to be.

        `user_agent` is sent as `lookup` sends it, the empty string sending none. An answer
        with `cap_reached` true raises `CappedAnswerError` as `lookup`'s does.
        """

        call_retries(retries)
        agent = check_user_agent(user_agent)

        async def call() -> Result:
            res = await request_async(
                lookup_my_ip,
                self._client,
                self._bound(timeout),
                decode=False,
                user_agent=agent or UNSET,
            )
            return parse_body(res, to_result)

        return raise_if_capped(
            await self._retrying(call, self._retries if retries is None else retries)
        )

    async def my_entitlement(
        self, *, retries: float | None = None, timeout: float | None = None
    ) -> Entitlement:
        """What this client's key is entitled to, and how much of it has been used.

        Named for what it answers rather than `me`, which sits one letter from `my_ip`
        and means something quite different: one is which address you are calling FROM,
        the other is what the key you are calling WITH may spend.

        Usage counts against the organization's quota, from `window_start` to
        `window_end`: the same number a lookup is gated on. `hard_limit` is where answers
        stop (on the free plan, the quota); None means never, the normal state of a paid
        plan with no overage cap, which is not the same as zero. It can lag by a few
        seconds, because requests are counted in memory and flushed in aggregate.

        Deliberately NOT cached: the whole point is what has been spent, and a cached
        answer is a wrong one within seconds of the next request.
        """

        call_retries(retries)

        async def call() -> Entitlement:
            res = await request_async(my_entitlement, self._client, self._bound(timeout))
            return parse_body(res, entitlement_of)

        return await self._retrying(call, self._retries if retries is None else retries)

    async def lookup_batch(
        self,
        ips: Iterable[Address],
        *,
        user_agents: Mapping[str, str] | None = None,
        concurrency: int | None = None,
        retries: float | None = None,
        timeout: float | None = None,
    ) -> dict[str, Result | VPNDetectionError]:
        """Classify many addresses in as few requests as possible.

        `ips` is a list of addresses, each a string or an `ipaddress` address, keyed in the
        answer by its text. A string or bytes passed as the batch, or an entry that is not an
        address, is a `bad_request` for the whole call, with nothing sent.

        Bogons are answered locally and cached answers are reused; everything else goes
        to the batch endpoint in chunks of up to 1000 addresses and 3 MB of body, with at
        most `concurrency` chunks in flight. Keyed by address rather than positional, so
        duplicates in the input collapse to a single entry and the caller never has to
        line two lists up. An address that fails carries its error as its value, so one
        bad entry cannot lose the rest of the answers: the API reports a per-entry
        failure with the status the single lookup would have answered, and a chunk that
        fails as a whole marks every address in it, one a spent quota refuses (a `429` without
        `Retry-After`) as `quota_exceeded`, never retried. The batch endpoint needs a paid
        plan: a free-plan key's request of two or more addresses is a `bad_request` (HTTP
        402). A request of one address is answered as its lookup would be.

        Each batch gets its own semaphore sized for THIS call, so a per-call concurrency
        really is the ceiling rather than being silently capped by the client's. A per-call
        `concurrency` below 1 is refused as `bad_request` before anything is sent.

        `user_agents` maps an address to the `User-Agent` its client sent, as `lookup`'s
        `user_agent`, an address left out or given the empty string sending none. A chunk
        sends them only when one of its addresses has one.

        An entry that ever carries `cap_reached` true is that address's `CappedAnswerError`,
        with its answer as `result`, as `lookup` raises it, and the batch itself returns: the
        value is the error, as a failing address's is. A cached capped entry is the error again.
        """
        check_concurrency(concurrency)
        check_timeout(timeout)
        call_retries(retries)
        agents = check_user_agents(user_agents)
        asked = list(dict.fromkeys(check_addresses(ips)))
        unique = list(dict.fromkeys(carried(ip) for ip in asked))
        answers: dict[str, Result | VPNDetectionError] = {}
        pending: list[str] = []
        for ip in unique:
            if is_bogon(ip):
                answers[ip] = bogon_result(ip)
                continue
            refused = unsendable(ip, agents.get(ip))
            if refused is not None:
                answers[ip] = refused
                continue
            hit = self._cache.get((ip, agents.get(ip))) if self._cache is not None else None
            if hit is not None:
                answers[ip] = hit
                continue
            pending.append(ip)
        # Each address with a request in flight for its agent awaits it, and the rest are
        # boarded before any chunk is built. A request that landed since the cache was read
        # cached its answer first, so a led address is looked up there once more before it
        # is sent. Each address carries one agent here, so the address alone keys the rest.
        flights = self._here().flights if pending and self._cache is not None else None
        boarded = flights.board([(ip, agents.get(ip)) for ip in pending]) if flights else ({}, {})
        led = {key[0]: flight for key, flight in boarded[0].items()}
        joined = {key[0]: flight for key, flight in boarded[1].items()}
        send: list[str] = []
        for ip in pending:
            if ip in joined:
                continue
            key: Key = (ip, agents.get(ip))
            hit = self._cache.get(key) if ip in led and self._cache is not None else None
            if flights and hit is not None:
                flights.land(key, led[ip], hit)
                answers[ip] = hit
                continue
            send.append(ip)
        try:
            if send:
                workers = self._concurrency if concurrency is None else concurrency
                gate = asyncio.Semaphore(max(1, workers))

                async def one(chunk: list[str]) -> dict[str, Result | VPNDetectionError]:
                    async with gate:
                        return await self._lookup_chunk(
                            chunk, agents, retries, timeout, flights, led
                        )

                for chunk_answers in await asyncio.gather(
                    *(one(chunk) for chunk in batch_chunks(send, agents))
                ):
                    answers.update(chunk_answers)
        finally:
            if flights:
                for ip, flight in led.items():
                    flights.land((ip, agents.get(ip)), flight, Abandoned())
        abandoned: list[str] = []
        for ip, flight in joined.items():
            try:
                answers[ip] = await asyncio.shield(flight)
            except VPNDetectionError as err:
                answers[ip] = landed_error(err)
            except Abandoned:
                abandoned.append(ip)
        if abandoned:
            # Their leader stopped before the answers landed, so they are asked again, together.
            answers.update(
                await self.lookup_batch(
                    abandoned,
                    user_agents={ip: agents[ip] for ip in abandoned if ip in agents},
                    concurrency=concurrency,
                    retries=retries,
                    timeout=timeout,
                )
            )
        entries = {ip: entry_of(answer) for ip, answer in answers.items()}
        return {ip: entries[carried(ip)] for ip in asked}

    # One POST /batch, mapped back onto the addresses it was asked about. A chunk-level
    # failure - the call refused, the transport failing, the retries exhausted - becomes
    # every address's error, exactly as it would have been had each been looked up alone.
    async def _lookup_chunk(
        self,
        chunk: list[str],
        agents: dict[str, str],
        retries: float | None,
        timeout: float | None,
        flights: Flights | None,
        led: dict[str, Any],
    ) -> dict[str, Result | VPNDetectionError]:
        async def call() -> dict[str, Any]:
            res = await request_async(
                lookup_batch,
                self._client,
                self._bound(timeout),
                decode=False,
                body=batch_request(chunk, agents),
            )
            return batch_body(res)

        try:
            body = await self._retrying(call, self._retries if retries is None else retries)
        except VPNDetectionError as err:
            answers: dict[str, Result | VPNDetectionError] = {ip: err for ip in chunk}
        else:
            answers = batch_answers(chunk, body)
        for ip, answer in answers.items():
            key: Key = (ip, agents.get(ip))
            if self._cache is not None and isinstance(answer, Result):
                self._cache.put(key, answer)
            if flights and ip in led:
                flights.land(key, led[ip], answer)
        return answers

    async def aclose(self) -> None:
        """Close this client, on every event loop: no later call sends anything. The running
        loop's connections are closed now, and another loop's are left to be collected."""
        if self._closed and asyncio.get_running_loop() not in self._loops:
            return
        here = self._here(closing=True)
        self._closed = True
        await here.client.get_async_httpx_client().aclose()
        await here.transfer.aclose()

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        await self.aclose()

    # The running loop's own. A connection belongs to the loop that opened it, and so does a
    # future: shared with a second loop, each failed some lookups there with a bare
    # `RuntimeError`. A closed loop's are dropped once another loop arrives, and past
    # `_LOOPS_KEPT` so are a stopped one's, which connects again if it runs once more.
    def _here(self, *, closing: bool = False) -> _PerLoop:
        loop = asyncio.get_running_loop()
        with self._loops_lock:
            if self._closed and not closing:
                raise RuntimeError("Cannot send a request, as the client has been closed.")
            here = self._loops.get(loop)
            if here is not None:
                return here
            full = len(self._loops) >= _LOOPS_KEPT
            for gone in [
                other
                for other in self._loops
                if other.is_closed() or (full and not other.is_running())
            ]:
                del self._loops[gone]
            client, transfer = self._unused or self._connect()
            self._unused = None
            # Only a client that caches shares a request: without a cache every lookup is
            # served, as `cache=False` promises.
            flights = Flights(loop.create_future)
            here = self._loops[loop] = _PerLoop(client, transfer, flights)
            return here

    @property
    def _client(self) -> AuthenticatedClient:
        return self._here().client

    @property
    def _transfer(self) -> httpx.AsyncClient:
        return self._here().transfer

    # A per-call timeout, checked, or the client's own when the call gave none.
    def _bound(self, timeout: float | None) -> float | None:
        return self._timeout if timeout is None else check_timeout(timeout)

    async def _retrying(self, call: Callable[[], Awaitable[T]], retries: float) -> T:
        attempt = 0
        while True:
            try:
                return await call()
            except (VPNDetectionError, httpx.HTTPError) as exc:
                err = as_error(exc)
                delay = retry_delay(err, attempt, retries)
                if delay is None:
                    raise err
                await asyncio.sleep(delay)
                attempt += 1


class AsyncDatabaseApi:
    """The licensed dataset downloads. Access is granted by contract: every organization can
    download Tor IP, Relay IP and Relay Provider from the start, and the others need a
    license.

    `list` is a method here, which shadows the builtin for everything else in the class
    body, so the return annotations name `builtins.list` explicitly.

    Every call here that asks the API a question takes `timeout`, in seconds, bounding
    each ATTEMPT of that call alone and overriding the client's. The two transfers take
    none and refuse one rather than ignoring it: a dataset runs to gigabytes and minutes,
    so any bound that suits a JSON call would abandon a healthy download.
    """

    def __init__(self, owner: AsyncVPNDetection) -> None:
        self._owner = owner

    async def list(self, *, timeout: float | None = None) -> builtins.list[Database]:
        """Every database there is, with `standing` saying which your organization is licensed
        to download.

        `timeout` bounds each attempt at this call alone, in place of the client's.
        """

        async def call() -> builtins.list[Database]:
            res = await request_async(list_databases, self._client, self._bound(timeout))
            return parse_body(res, databases_of)

        return await self._retrying(call)

    async def metadata(self, dataset_id: str, *, timeout: float | None = None) -> DatabaseMetadata:
        """What is inside one dataset: schema, samples, row count and sizes.

        `timeout` bounds each attempt at this call alone, in place of the client's.
        """

        async def call() -> DatabaseMetadata:
            res = await request_async(
                database_metadata, self._client, self._bound(timeout), id=dataset_id
            )
            return parse_body(res, metadata_of)

        return await self._retrying(call)

    async def checksums(
        self, dataset_id: str, format: Format, *, timeout: float | None = None
    ) -> dict[str, str]:
        """Every checksum published for one dataset file, keyed by algorithm.

        `timeout` bounds each attempt at this call alone, in place of the client's.
        """

        async def call() -> dict[str, str]:
            res = await request_async(
                database_checksum,
                self._client,
                self._bound(timeout),
                id=dataset_id,
                format_=wire_format(format),
            )
            return parse_body(res, checksums_of)

        return await self._retrying(call)

    async def downloads(
        self, limit: int = DEFAULT_DOWNLOADS_LIMIT, *, timeout: float | None = None
    ) -> builtins.list[Download]:
        """Your organization's recent download attempts, newest first.

        `timeout` bounds each attempt at this call alone, in place of the client's.
        """

        async def call() -> builtins.list[Download]:
            res = await request_async(
                list_downloads, self._client, self._bound(timeout), limit=limit
            )
            return parse_body(res, downloads_of)

        return await self._retrying(call)

    async def download_url(
        self,
        dataset_id: str,
        format: Format,
        *,
        build: str | None = None,
        timeout: float | None = None,
    ) -> str:
        """The time-limited URL for one dataset file.

        The API answers `302` to object storage. The URL is returned rather than the
        bytes so the caller decides how to transfer a file that routinely runs to
        gigabytes; the link authorizes the START of a transfer, so one already running is
        not interrupted when it lapses.

        `timeout` bounds each attempt at MINTING the link, which is an ordinary API
        request, and says nothing about the transfer you then run with it.

        `build` names one build of the dataset, as a `database.updated` webhook gives it,
        so the file is the one whose `sha256` the webhook carries; without it, the build
        that is live. A build is kept 7 days, and one pruned since is a `bad_request`
        with status 410.
        """

        async def call() -> str:
            res = await request_async(
                download_database,
                self._client,
                self._bound(timeout),
                id=dataset_id,
                format_=wire_format(format),
                build=build,
            )
            return redirect_location(res)

        return await self._retrying(call)

    async def download(
        self,
        dataset_id: str,
        format: Format,
        path: str | os.PathLike[str],
        *,
        build: str | None = None,
    ) -> int:
        """Download one dataset file to `path`, and return the bytes written.

        The bytes are streamed straight to disk, so nothing larger than a chunk is ever
        held in memory whatever the dataset weighs. They land in a neighboring `.part`
        file that is moved into place only once the whole transfer has arrived, so a
        failure leaves neither a truncated file at `path` nor the `.part` behind, and an
        existing copy at `path` survives a refresh that fails.

        A link that cannot be fetched, or a transfer that dies part way, is a `network`
        error. A full disk surfaces as the `OSError` it is.

        `build` asks for one build of the dataset, as `download_url` does.

        Each chunk is written from a worker thread. A gigabyte of blocking writes on the
        event loop would stall every other task in the process for the length of the
        transfer, which is the one thing an async caller cannot afford.
        """
        res = await self._open_transfer(dataset_id, format, build)
        try:
            loop = asyncio.get_running_loop()
            with part_file(path) as sink:

                async def copy() -> int:
                    written = 0
                    async for chunk in res.aiter_bytes(TRANSFER_CHUNK_BYTES):
                        await loop.run_in_executor(None, sink.write, chunk)
                        written += len(chunk)
                    return written

                written = await transferred_async(copy, res.status_code)
                # Inside, so a short transfer fails before anything is moved into place.
                assert_whole_transfer(res, written)
            return written
        finally:
            await res.aclose()

    async def download_bytes(
        self, dataset_id: str, format: Format, *, build: str | None = None
    ) -> bytes:
        """Download one dataset file and hand back its bytes.

        **This holds the entire file in memory**, and databases run to gigabytes:
        `resproxy_ip_90d_v1` is 1.79 GB. Reach for it on a small one, where the bytes go
        straight into a parser, and use `download` for anything you have not measured.
        `build` asks for one build of the dataset, as `download_url` does.
        """
        res = await self._open_transfer(dataset_id, format, build)
        try:
            body = await transferred_async(res.aread, res.status_code)
            assert_whole_transfer(res, len(body))
            return body
        finally:
            await res.aclose()

    # Follows the 302 as a SECOND, unauthenticated request rather than by loosening the
    # redirect guard: the presigned URL authorizes itself, so forwarding the API key
    # would hand a credential to a host with no business holding it.
    #
    # Returns the response with its body still unread, so the caller decides whether a
    # dataset is going to disk or into memory.
    async def _open_transfer(
        self, dataset_id: str, format: Format, build: str | None
    ) -> httpx.Response:
        url = await self.download_url(dataset_id, format, build=build)
        transfer = self._owner._transfer

        async def call() -> httpx.Response:
            res = await transferred_async(
                lambda: transfer.send(transfer.build_request("GET", url), stream=True)
            )
            if res.status_code != httpx.codes.OK:
                await res.aclose()
                raise storage_refusal(res)
            return res

        return await self._retrying(call)

    @property
    def _client(self) -> AuthenticatedClient:
        return self._owner._client

    def _bound(self, timeout: float | None) -> float | None:
        return self._owner._bound(timeout)

    async def _retrying(self, call: Callable[[], Awaitable[T]]) -> T:
        return await self._owner._retrying(call, self._owner._retries)


class AsyncOauthApi:
    """`OauthApi`, for asyncio. Cancelling the task stops a poll's wait and any request in
    flight at once, and surfaces as `asyncio.CancelledError`."""

    def __init__(self, owner: AsyncVPNDetection) -> None:
        self._owner = owner
        self._clock = AsyncClock()

    async def metadata(self, *, timeout: float | None = None) -> OauthMetadata:
        """The authorization server's discovery document."""

        async def call() -> OauthMetadata:
            res = await self._send("GET", OAUTH_METADATA_PATH, None, timeout)
            return to_oauth_metadata(oauth_body(res), res.status_code)

        return await self._owner._retrying(call, self._owner._retries)

    async def device_authorization(
        self,
        client_id: str,
        *,
        scope: str | None = None,
        resource: str | None = None,
        timeout: float | None = None,
    ) -> DeviceAuthorization:
        """Start a device sign-in; see `OauthApi.device_authorization`."""
        form = {"client_id": client_id}
        if scope is not None:
            form["scope"] = scope
        if resource is not None:
            form["resource"] = resource

        async def call() -> DeviceAuthorization:
            res = await self._send("POST", OAUTH_DEVICE_AUTHORIZATION_PATH, form, timeout)
            return to_device_authorization(oauth_body(res), res.status_code)

        return await self._owner._retrying(call, self._owner._retries)

    async def exchange_device_code(
        self, client_id: str, device_code: str, *, timeout: float | None = None
    ) -> TokenResponse:
        """Redeem an approved device code, once; see `OauthApi.exchange_device_code`."""
        form = {"grant_type": DEVICE_CODE_GRANT, "device_code": device_code, "client_id": client_id}
        return await self._exchange(form, timeout)

    async def exchange_refresh_token(
        self, client_id: str, refresh_token: str, *, timeout: float | None = None
    ) -> TokenResponse:
        """Trade a refresh token for a new pair, once; see `OauthApi.exchange_refresh_token`."""
        form = {
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
            "client_id": client_id,
        }
        return await self._exchange(form, timeout)

    async def exchange_authorization_code(
        self,
        client_id: str,
        code: str,
        code_verifier: str,
        redirect_uri: str,
        *,
        timeout: float | None = None,
    ) -> TokenResponse:
        """Trade a redirect's code for tokens, once; see `OauthApi.exchange_authorization_code`."""
        form = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": redirect_uri,
            "client_id": client_id,
            "code_verifier": code_verifier,
        }
        return await self._exchange(form, timeout)

    def authorization_url(
        self,
        client_id: str,
        redirect_uri: str,
        code_challenge: str,
        *,
        scope: str | None = None,
        state: str | None = None,
        resource: str | None = None,
    ) -> str:
        """The authorization code flow's URL, made with no request; see
        `OauthApi.authorization_url`.
        """
        return authorization_url(
            self._owner._base_url,
            client_id,
            redirect_uri,
            code_challenge,
            {"scope": scope, "state": state, "resource": resource},
        )

    def create_pkce(self) -> Pkce:
        """A fresh PKCE pair for one sign-in, from the system's secure random source."""
        return create_pkce()

    def pkce_challenge(self, verifier: str) -> str:
        """The `S256` challenge for a PKCE verifier: its SHA-256, as unpadded base64url."""
        return pkce_challenge(verifier)

    async def register(
        self,
        redirect_uris: Sequence[str],
        *,
        client_name: str | None = None,
        timeout: float | None = None,
    ) -> ClientRegistration:
        """Register a client for the authorization code flow; see `OauthApi.register`."""
        body = registration_body(redirect_uris, client_name)

        async def call() -> ClientRegistration:
            res = await self._send("POST", OAUTH_REGISTER_PATH, None, timeout, body)
            return to_client_registration(oauth_body(res), res.status_code)

        return await self._owner._retrying(call, self._owner._retries)

    async def revoke(self, client_id: str, token: str, *, timeout: float | None = None) -> None:
        """End a token; revoking the refresh token signs the machine out."""

        async def call() -> None:
            form = {"token": token, "client_id": client_id}
            await self._send("POST", OAUTH_REVOKE_PATH, form, timeout)

        await self._owner._retrying(call, self._owner._retries)

    async def poll_device_token(
        self, client_id: str, device: DeviceAuthorization, *, timeout: float | None = None
    ) -> TokenResponse:
        """Wait for the person to approve a device sign-in; see `OauthApi.poll_device_token`.
        Cancel the task to stop waiting."""
        # Refused before the first wait, not after it.
        check_timeout(timeout)
        interval = device.interval if device.interval >= 1 else 5
        # Capped where a deadline stops meaning anything, since the clock is a float and
        # `expires_in` is the server's integer, of any size.
        deadline = self._clock.now() + min(device.expires_in, POLL_DEADLINE_CAP)
        while True:
            # No wait runs past the deadline: an interval ending after it waits only the
            # time left, and the expiry follows with nothing sent. In full, an interval of
            # 2147483647 held a poll with 2 s left for 68 years (5.5.2). A remainder not
            # above 0 is none left: a hand-built `expires_in` of NaN, which compares false
            # with everything, polled every interval for good (5.12.3). `max(0, ...)` is 0
            # for NaN only in that order; `max(nan, 0)` is NaN.
            left = max(0, deadline - self._clock.now())
            to_deadline = left <= interval
            await self._clock.sleep(left if to_deadline else interval)
            # A wait that ran to the deadline ends the poll without reading the clock again:
            # a timer may wake before the clock has moved the whole wait, and the deadline
            # would then read as not yet reached, so one more request would go out at it.
            if to_deadline or self._clock.now() >= deadline:
                raise OauthExpiredTokenError()
            try:
                return await self.exchange_device_code(
                    client_id, device.device_code, timeout=timeout
                )
            except OauthError as err:
                # RFC 8628: slow_down widens the interval for every later request, not the next.
                if err.error_code == "slow_down":
                    interval += 5
                elif err.error_code != "authorization_pending":
                    raise

    async def _exchange(self, form: dict[str, str], timeout: float | None) -> TokenResponse:
        async def call() -> TokenResponse:
            res = await self._send("POST", OAUTH_TOKEN_PATH, form, timeout)
            return to_token_response(oauth_body(res), res.status_code)

        return await self._owner._retrying(call, 0)

    async def _send(
        self,
        method: str,
        path: str,
        form: dict[str, str] | None,
        timeout: float | None,
        body: dict[str, Any] | None = None,
    ) -> httpx.Response:
        bound = self._owner._bound(timeout)
        return await oauth_request_async(self._owner._client, method, path, form, bound, body)
