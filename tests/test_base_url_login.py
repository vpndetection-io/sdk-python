"""A user and a password inside a base URL go on each request as a Basic header where there
is no API key, which otherwise takes that header, and reach nothing the library prints nor a link for a visitor's browser. One no request
could be sent to is refused where the client is built, without being repeated."""

from __future__ import annotations

import asyncio
import logging
import pprint
import threading
import traceback
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import httpx
import pytest
from helpers import TESTDATA, ClientFactory

from vpndetection import AsyncVPNDetection, VPNDetection, VPNDetectionError
from vpndetection.middleware import Core, Options, RequestView, bind_selectors

PASSWORD = "hunter2"
BASIC = "Basic Ym9iOmh1bnRlcjI="


@pytest.fixture
def origin() -> Iterator[tuple[str, list[tuple[str, str | None]]]]:
    """A local server answering every request with a 404: its host and port, and each path
    asked with the `Authorization` it came with."""
    asked: list[tuple[str, str | None]] = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            asked.append((self.path, self.headers.get("Authorization")))
            self.send_response(404)
            self.send_header("Content-Length", "2")
            self.end_headers()
            self.wfile.write(b"{}")

        def log_message(self, format: str, *args: object) -> None:
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, args=(0.01,), daemon=True).start()
    try:
        yield f"127.0.0.1:{server.server_address[1]}", asked
    finally:
        server.shutdown()
        server.server_close()


def dumped(value: object) -> str:
    """Everything a dump of `value` shows, three attributes deep."""
    seen: list[str] = []

    def walk(at: object, depth: int) -> None:
        seen.append(repr(at))
        if depth == 3:
            return
        members = getattr(at, "__dict__", None)
        if members is None:
            members = {n: getattr(at, n, None) for n in getattr(at, "__slots__", ())}
        for member in members.values():
            walk(member, depth + 1)

    walk(value, 0)
    return pprint.pformat(seen)


@pytest.mark.parametrize("key", ["k_1", None], ids=["keyed", "keyless"])
def test_a_login_goes_as_a_header_and_is_printed_nowhere(
    make_client: ClientFactory,
    caplog: pytest.LogCaptureFixture,
    origin: tuple[str, list[tuple[str, str | None]]],
    key: str | None,
) -> None:
    host, asked = origin
    client = make_client(base_url=f"http://bob:{PASSWORD}@{host}", api_key=key, retries=0)

    with caplog.at_level(logging.DEBUG):
        for call in (lambda: client.lookup("8.8.8.8"), client.database.list):
            with pytest.raises(VPNDetectionError) as refused:
                call()
            assert PASSWORD not in "".join(traceback.format_exception(refused.value))

    sent = f"Bearer {key}" if key else BASIC
    assert asked == [("/8.8.8.8", sent), ("/api/v1/database/list", sent)]
    assert PASSWORD not in caplog.text
    assert PASSWORD not in dumped(client.client)
    link = client.oauth.authorization_url("cid", "https://app.example/cb", "challenge")
    assert link.startswith(f"http://{host}/oauth/authorize?"), link


@pytest.mark.parametrize("key", ["k_1", None], ids=["keyed", "keyless"])
def test_a_gateway_still_gets_its_login_on_the_sign_in_calls(
    make_client: ClientFactory,
    origin: tuple[str, list[tuple[str, str | None]]],
    key: str | None,
) -> None:
    host, asked = origin
    client = make_client(base_url=f"http://bob:{PASSWORD}@{host}", api_key=key, retries=0)

    with pytest.raises(VPNDetectionError):
        client.oauth.metadata()

    assert asked == [("/.well-known/oauth-authorization-server", BASIC)]


def test_a_login_on_the_api_host_leaves_the_oauth_calls_where_they_were(
    make_client: ClientFactory,
) -> None:
    client = make_client(base_url=f"https://bob:{PASSWORD}@api.vpndetection.io/")

    link = client.oauth.authorization_url("cid", "https://app.example/cb", "challenge")

    assert link.startswith("https://api.vpndetection.io/oauth/authorize?"), link


UNSENDABLE = [
    f"bob:{PASSWORD}@api.example",
    f"//bob:{PASSWORD}@api.example",
    f"ftp://bob:{PASSWORD}@api.example",
    f" https://bob:{PASSWORD}@api.example",
    f"https://bob:{PASSWORD}@",
    f"https://bob:{PASSWORD}@api.example:abc",
    f"https://bob:{PASSWORD}@[::1",
    f"https://bob:{PASSWORD}#x@api.example",
    f"https://bob:{PASSWORD}?x@api.example",
    f"https://bob:{PASSWORD}/x@api.example",
    f"https://bob:{PASSWORD}\n@api.example",
]


@pytest.mark.parametrize("kind", [VPNDetection, AsyncVPNDetection])
@pytest.mark.parametrize("base_url", UNSENDABLE, ids=ascii)
def test_a_login_no_request_could_carry_is_refused_without_being_repeated(
    kind: type[VPNDetection | AsyncVPNDetection], base_url: str
) -> None:
    with pytest.raises(ValueError, match="base_url") as refused:
        kind(base_url=base_url)

    assert PASSWORD not in "".join(traceback.format_exception(refused.value))
    assert refused.value.__context__ is None


def test_a_middleware_refuses_one_where_it_is_built() -> None:
    def view(_: None) -> RequestView:
        return RequestView(header=lambda _: None, framework_ip=lambda: None)

    selectors = bind_selectors(view)
    with pytest.raises(ValueError, match="base_url"):
        Core(Options(api_key="k_1", base_url=f"ftp://bob:{PASSWORD}@h"), selectors.default)


@pytest.mark.parametrize("flavor", ["sync", "async"])
def test_a_base_url_with_no_login_is_taken_as_before(flavor: str) -> None:
    kind = VPNDetection if flavor == "sync" else AsyncVPNDetection
    seen: list[str] = []

    def serve(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        return httpx.Response(404, json={})

    client = kind(
        base_url="https://h.example/a%40b", transport=httpx.MockTransport(serve), retries=0
    )
    with pytest.raises(VPNDetectionError):
        if isinstance(client, VPNDetection):
            client.lookup("8.8.8.8")
        else:
            asyncio.run(client.lookup("8.8.8.8"))
    assert seen == ["https://h.example/a%40b/8.8.8.8"]


CORPUS = TESTDATA["baseUrlLogin"]
REFUSED = [
    *CORPUS["refused"],
    "https://bob:pw@alice:123/456@api.vpndetection.io",
    "https://alice:123\u2028/456@api.vpndetection.io",
    "https://alice:123/\u2028456@api.vpndetection.io",
    "https://proxy.example.test/v1/@edge",
    "https://proxy.example.test/v1?to=a@b",
    "https://proxy.example.test/v1#a@b",
]


@pytest.mark.parametrize("kind", [VPNDetection, AsyncVPNDetection])
@pytest.mark.parametrize("base_url", REFUSED)
def test_an_at_sign_past_the_host_is_refused_where_the_client_is_built(
    kind: type[VPNDetection | AsyncVPNDetection], base_url: str
) -> None:
    sent: list[str] = []

    def serve(request: httpx.Request) -> httpx.Response:
        sent.append(str(request.url))
        return httpx.Response(404, json={})

    with pytest.raises(ValueError, match="base_url") as refused:
        kind("k_1", base_url=base_url, transport=httpx.MockTransport(serve))

    told = str(refused.value)
    assert "%40" in told
    for part in ("alice", "123", "456", "vpndetection", "proxy", "edge", base_url):
        assert part not in told
    assert refused.value.__context__ is None and sent == []


@pytest.mark.parametrize("kind", [VPNDetection, AsyncVPNDetection])
@pytest.mark.parametrize(
    "base_url", [*CORPUS["accepted"], "https://bob:hunter2@proxy.example.test/v1"]
)
def test_a_base_url_with_no_at_sign_past_the_host_is_taken(
    kind: type[VPNDetection | AsyncVPNDetection], base_url: str
) -> None:
    kind("k_1", base_url=base_url)


@pytest.mark.parametrize("kind", [VPNDetection, AsyncVPNDetection])
@pytest.mark.parametrize(
    "base_url",
    [
        "https://proxy.example.test\\@edge",
        "https://proxy.example.test:8443\\@edge/v1",
        "https://alice:123\\456@edge",
        "https://proxy.example.test\t@edge",
        "https://proxy.example.test\x7f@edge",
    ],
)
def test_ambiguous_authorities_are_refused_at_construction(
    kind: type[VPNDetection | AsyncVPNDetection], base_url: str
) -> None:
    def unused(request: httpx.Request) -> httpx.Response:
        pytest.fail("the constructor must not send a request")

    transport = httpx.MockTransport(unused)
    for accepted in (
        "https://alice%5Cuser:pa%09ss@proxy.example.test",
        "https://proxy.example.test/a\\b",
    ):
        kind("example", base_url=accepted, transport=transport)
    with pytest.raises(ValueError, match="base_url") as refused:
        kind("example", base_url=base_url, transport=transport)
    assert refused.value.__context__ is None
    for part in ("alice", "123", "456", "proxy", "edge", base_url):
        assert part not in str(refused.value)
