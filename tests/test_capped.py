"""A capped answer raises.

An answer with `cap_reached` true is the API's basics for a key whose organization's lookups
with every field are used, and it keeps answering, so reading it quietly ran an integration on
without the fields it was built on. From 6.0.0 it raises `quota_exceeded` instead: `retryable`
false, status 200, never retried, the answer as `result`, with no option to turn it off. The
corpus pins the lookup, the batch entry and the cache hit; these tests pin the rest.
"""

from __future__ import annotations

import asyncio
import json
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Any

import httpx
import pytest
from helpers import ClientFactory, Stub

from vpndetection import AsyncVPNDetection, Result, VPNDetection, VPNDetectionError

MESSAGE = "the organization's lookups with every field are used; this answer has the basics"
IP = "146.70.116.130"

# The basics a key past its organization's lookups with every field is answered, as the API
# serves them: no `is_vpn`, no AS `type`, and `cap_reached` true.
CAPPED: dict[str, Any] = {
    "ip": IP,
    "is_relay": False,
    "is_tor": False,
    "asn": {
        "asn": 9009,
        "name": "M247 Europe SRL",
        "domain": "m247global.com",
        "prefix": "146.70.116.0/24",
        "country": "US",
        "rpki_status": "valid",
    },
    "cap_reached": True,
}
FULL: dict[str, Any] = {"ip": "1.1.1.1", "is_vpn": True, "cap_reached": False}


class Everywhere:
    """A transport answering every request with the capped answer, so `my_ip`'s own path
    needs no route, and counting what it was asked."""

    def __init__(self) -> None:
        self.paths: list[str] = []
        self.transport = httpx.MockTransport(self._handle)

    def _handle(self, request: httpx.Request) -> httpx.Response:
        self.paths.append(request.url.path)
        return httpx.Response(200, json=CAPPED)


def _capped(client: Any, call: str = "lookup") -> VPNDetectionError:
    with pytest.raises(VPNDetectionError) as caught:
        getattr(client, call)(*([IP] if call == "lookup" else []))
    return caught.value


@pytest.mark.parametrize("call", ["lookup", "my_ip"])
def test_a_capped_answer_raises_quota_exceeded_carrying_the_basics(
    make_client: ClientFactory, call: str
) -> None:
    stub = Everywhere()
    client = make_client(transport=stub.transport, cache=False, retries=2, api_key="k")

    err = _capped(client, call)

    assert (err.kind, err.status, err.retryable) == ("quota_exceeded", 200, False)
    assert str(err) == MESSAGE
    assert err.retry_after_seconds is None
    result = err.result
    assert isinstance(result, Result), "the answer is typed as the call's own"
    assert result.cap_reached is True and result.ip == IP
    assert result.is_vpn is None and result.asn is not None and result.asn.type is None
    assert result.is_relay is False and result.asn.country == "US"
    assert result.raw == CAPPED
    assert len(stub.paths) == 1, "a spent allowance is never retried"


def test_no_client_option_turns_the_raise_off(make_client: ClientFactory) -> None:
    for options in ({"cache": False}, {"retries": 0}, {"cache": False, "retries": 0}):
        stub = Stub({IP: {"body": CAPPED}})
        client = make_client(transport=stub.transport, **options)
        assert _capped(client).kind == "quota_exceeded", options
        assert len(stub.calls) == 1, options


def test_my_ip_is_not_cached_so_a_capped_one_raises_from_each_request(
    make_client: ClientFactory,
) -> None:
    stub = Everywhere()
    client = make_client(transport=stub.transport, api_key="k")
    for _ in range(2):
        assert _capped(client, "my_ip").kind == "quota_exceeded"
    assert len(stub.paths) == 2


def test_an_answer_that_is_not_capped_is_returned(make_client: ClientFactory) -> None:
    stub = Stub(
        {"1.1.1.1": {"body": FULL}, "8.8.8.8": {"body": {"ip": "8.8.8.8", "is_vpn": False}}}
    )
    client = make_client(transport=stub.transport)
    assert client.lookup("1.1.1.1").cap_reached is False
    assert client.lookup("8.8.8.8").cap_reached is None, "a keyless answer carries no flag"


def test_a_bogon_never_raises(make_client: ClientFactory) -> None:
    stub = Stub({})
    client = make_client(transport=stub.transport)
    result = client.lookup("10.0.0.1")
    assert result.is_bogon is True and result.cap_reached is None
    assert stub.calls == []


def test_a_capped_entry_is_that_addresss_error_and_the_batch_returns(
    make_client: ClientFactory,
) -> None:
    stub = Stub({IP: {"body": CAPPED}, "1.1.1.1": {"body": FULL}})
    client = make_client(transport=stub.transport, cache=False, retries=2, api_key="k")

    got = client.lookup_batch([IP, "1.1.1.1", "10.0.0.1"])

    assert list(got) == [IP, "1.1.1.1", "10.0.0.1"]
    capped = got[IP]
    assert isinstance(capped, VPNDetectionError) and capped.kind == "quota_exceeded"
    assert capped.retryable is False and capped.status == 200 and str(capped) == MESSAGE
    assert capped.result is not None and capped.result.cap_reached is True
    assert isinstance(got["1.1.1.1"], Result) and isinstance(got["10.0.0.1"], Result)
    assert len(stub.calls) == 1, "one request, and the capped entry is not retried"


def test_a_capped_entry_asked_twice_is_one_error_per_key(make_client: ClientFactory) -> None:
    stub = Stub({IP: {"body": CAPPED}})
    client = make_client(transport=stub.transport, api_key="k")
    first = client.lookup_batch([IP])
    second = client.lookup_batch([IP, IP])
    assert isinstance(first[IP], VPNDetectionError) and isinstance(second[IP], VPNDetectionError)
    assert len(stub.calls) == 1, "the second batch was the cache's, and raised again"


def test_every_waiter_on_one_capped_request_raises_with_the_answer() -> None:
    """Concurrent lookups of one address share one request. The shared answer is the
    basics, so each waiter raises its own error rather than being handed a quiet result."""
    seen: list[str] = []

    def handle(request: httpx.Request) -> httpx.Response:
        seen.append(request.url.path)
        time.sleep(0.3)
        return httpx.Response(200, json=CAPPED)

    with VPNDetection(retries=0, transport=httpx.MockTransport(handle)) as client:
        with ThreadPoolExecutor(max_workers=6) as pool:
            futures = [pool.submit(client.lookup, IP) for _ in range(6)]
        errors = [future.exception() for future in futures]

    assert seen == [f"/{IP}"], "the six shared one request"
    assert all(isinstance(e, VPNDetectionError) and e.kind == "quota_exceeded" for e in errors)
    assert len({id(e) for e in errors}) == 6, "each waiter raises its own error"
    assert all(isinstance(e, VPNDetectionError) and e.result is not None for e in errors)


def test_every_async_waiter_on_one_capped_request_raises_with_the_answer() -> None:
    seen: list[str] = []

    async def handle(request: httpx.Request) -> httpx.Response:
        seen.append(request.url.path)
        await asyncio.sleep(0.2)
        return httpx.Response(200, content=json.dumps(CAPPED), headers={"content-type": "x/json"})

    async def run() -> list[object]:
        async with AsyncVPNDetection(retries=0, transport=httpx.MockTransport(handle)) as client:
            return await asyncio.gather(
                *(client.lookup(IP) for _ in range(5)), return_exceptions=True
            )

    outcomes = asyncio.run(run())

    assert seen == [f"/{IP}"]
    assert all(isinstance(o, VPNDetectionError) and o.kind == "quota_exceeded" for o in outcomes)
    assert all(isinstance(o, VPNDetectionError) and o.result is not None for o in outcomes)
