"""The `User-Agent` this library sends, which names it on every request.

Without one a request reads as httpx's default `python-httpx/<x>`, so neither this library's
traffic nor which releases are still in use can be counted. Every flavor and every call is
asserted here: the API's lookups and batch, the database calls, OAuth's, and the object
storage leg of a download, which a client of its own makes.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx
import pytest
from helpers import ClientAdapter, ClientFactory, FakeClock, LoopBound

import vpndetection
from vpndetection import DeviceAuthorization

API = "https://api.example"
STORAGE = "https://storage.example"
PUBLIC_IP = "8.8.8.8"
BLOB = b"id,provider\n45.83.91.1,mullvad\n"

# Satisfies every OAuth operation's required members at once.
OAUTH_ANSWER = {
    "issuer": API,
    "authorization_endpoint": f"{API}/oauth/authorize",
    "token_endpoint": f"{API}/oauth/token",
    "device_code": "mo_dc_x",
    "user_code": "BCDF-GHJK",
    "verification_uri": "https://app.example.test/device",
    "expires_in": 900,
    "interval": 5,
    "access_token": "mo_at_x",
    "token_type": "Bearer",
    "client_id": "dcr_x",
    "client_id_issued_at": 1792304178,
    "client_name": "Example CLI",
    "redirect_uris": ["http://127.0.0.1/cb"],
    "token_endpoint_auth_method": "none",
}

DEVICE = DeviceAuthorization(
    device_code="mo_dc_x",
    user_code="BCDF-GHJK",
    verification_uri="https://app.example.test/device",
    expires_in=900,
    interval=5,
)

DATABASE = {
    "id": "vpn_ip_v1",
    "updated": "2026-10-20",
    "entries": 5,
    "schema": {"csv": [{"name": "ip", "type": "string"}]},
    "size": {"mmdb": 760},
    "update_freq": "daily",
}


SUMS = {"md5": "a", "sha1": "b", "sha256": "c", "sha512": "d"}


class Origin:
    """The API and the object storage its download redirects to, on one transport, so one
    record holds every request that left the client whichever host it went to."""

    def __init__(self) -> None:
        self.requests: list[httpx.Request] = []
        self.transport = httpx.MockTransport(self._handle)

    def sent(self) -> list[str]:
        """Each request as `<host><path>`, in the order it was made."""
        return [f"{r.url.host}{r.url.path}" for r in self.requests]

    def agents(self) -> list[list[str]]:
        """Every `User-Agent` header each request carried, so a doubled one shows."""
        return [r.headers.get_list("user-agent") for r in self.requests]

    def _handle(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        path = request.url.path
        if request.url.host == "storage.example":
            return httpx.Response(200, content=BLOB)
        if path == "/api/v1/database/download":
            return httpx.Response(302, headers={"Location": f"{STORAGE}/blob"})
        if path == "/batch":
            return httpx.Response(
                200, json={"results": {PUBLIC_IP: {"ip": PUBLIC_IP, "is_vpn": False}}, "errors": {}}
            )
        if path == "/api/v1/database/list":
            return httpx.Response(200, json={"databases": []})
        if path == "/api/v1/database/metadata":
            return httpx.Response(200, json=DATABASE)
        if path == "/api/v1/database/checksum":
            return httpx.Response(
                200, json={"id": "vpn_ip_v1", "format": "mmdb", "checksums": SUMS}
            )
        if path == "/api/v1/database/downloads":
            return httpx.Response(200, json={"downloads": []})
        if path.startswith(("/oauth/", "/.well-known/")):
            return httpx.Response(200, json=OAUTH_ANSWER)
        return httpx.Response(200, json={"ip": PUBLIC_IP, "is_vpn": False})


def poll(client: ClientAdapter) -> Any:
    client.oauth.use_clock(FakeClock(LoopBound()))
    return client.oauth.poll_device_token("vpndetection-cli", DEVICE)


# Each call and the requests it makes, in order. A download makes two, the API's and the
# object storage's, which is why the list is asserted and not only the header.
CALLS: dict[str, tuple[Callable[[ClientAdapter, Path], Any], list[str]]] = {
    "lookup": (lambda c, _p: c.lookup(PUBLIC_IP), ["api.example/8.8.8.8"]),
    "my_ip": (lambda c, _p: c.my_ip(), ["api.example/myip"]),
    "lookup_batch": (lambda c, _p: c.lookup_batch([PUBLIC_IP]), ["api.example/batch"]),
    "database.list": (lambda c, _p: c.database.list(), ["api.example/api/v1/database/list"]),
    "database.metadata": (
        lambda c, _p: c.database.metadata("vpn_ip_v1"),
        ["api.example/api/v1/database/metadata"],
    ),
    "database.checksums": (
        lambda c, _p: c.database.checksums("vpn_ip_v1", "mmdb"),
        ["api.example/api/v1/database/checksum"],
    ),
    "database.downloads": (
        lambda c, _p: c.database.downloads(),
        ["api.example/api/v1/database/downloads"],
    ),
    "database.download_url": (
        lambda c, _p: c.database.download_url("vpn_ip_v1", "mmdb"),
        ["api.example/api/v1/database/download"],
    ),
    "database.download_bytes": (
        lambda c, _p: c.database.download_bytes("vpn_ip_v1", "mmdb"),
        ["api.example/api/v1/database/download", "storage.example/blob"],
    ),
    "database.download": (
        lambda c, path: c.database.download("vpn_ip_v1", "mmdb", path),
        ["api.example/api/v1/database/download", "storage.example/blob"],
    ),
    "oauth.metadata": (
        lambda c, _p: c.oauth.metadata(),
        ["api.example/.well-known/oauth-authorization-server"],
    ),
    "oauth.device_authorization": (
        lambda c, _p: c.oauth.device_authorization("vpndetection-cli"),
        ["api.example/oauth/device_authorization"],
    ),
    "oauth.exchange_device_code": (
        lambda c, _p: c.oauth.exchange_device_code("vpndetection-cli", "mo_dc_x"),
        ["api.example/oauth/token"],
    ),
    "oauth.exchange_refresh_token": (
        lambda c, _p: c.oauth.exchange_refresh_token("vpndetection-cli", "mo_rt_x"),
        ["api.example/oauth/token"],
    ),
    "oauth.exchange_authorization_code": (
        lambda c, _p: c.oauth.exchange_authorization_code(
            "vpndetection-cli", "mo_ac_x", "v" * 43, "http://127.0.0.1/cb"
        ),
        ["api.example/oauth/token"],
    ),
    "oauth.poll_device_token": (lambda c, _p: poll(c), ["api.example/oauth/token"]),
    "oauth.revoke": (
        lambda c, _p: c.oauth.revoke("vpndetection-cli", "mo_rt_x"),
        ["api.example/oauth/revoke"],
    ),
    "oauth.register": (
        lambda c, _p: c.oauth.register(["http://127.0.0.1/cb"], client_name="Example CLI"),
        ["api.example/oauth/register"],
    ),
}


def client_for(make_client: ClientFactory, origin: Origin) -> ClientAdapter:
    return make_client(
        api_key="secret-key", base_url=API, transport=origin.transport, cache=False, retries=0
    )


@pytest.mark.parametrize("call", CALLS)
def test_every_request_names_this_library_in_its_user_agent(
    make_client: ClientFactory, tmp_path: Path, call: str
) -> None:
    origin = Origin()
    run, expected = CALLS[call]

    run(client_for(make_client, origin), tmp_path / "dataset")

    assert origin.sent() == expected
    assert origin.agents() == [[f"vpndetection-python/{vpndetection.__version__}"]] * len(expected)


def test_the_version_is_the_packages_own_never_a_second_literal(
    make_client: ClientFactory, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A version written into the header's source would go on saying 6.1.0 after a release
    moved `__version__`, which is what the registry and the tag are checked against."""
    assert vpndetection.__version__.count(".") == 2
    monkeypatch.setattr(vpndetection, "__version__", "9.8.7")
    origin = Origin()
    client = client_for(make_client, origin)

    client.lookup(PUBLIC_IP)
    client.database.download_bytes("vpn_ip_v1", "mmdb")
    client.oauth.metadata()

    assert origin.sent() == [
        "api.example/8.8.8.8",
        "api.example/api/v1/database/download",
        "storage.example/blob",
        "api.example/.well-known/oauth-authorization-server",
    ]
    assert origin.agents() == [["vpndetection-python/9.8.7"]] * 4


class Naming(httpx.BaseTransport, httpx.AsyncBaseTransport):
    """What a program wrapping this library passes: it reads the header the library set and
    puts its own name first."""

    def __init__(self, inner: httpx.MockTransport) -> None:
        self._inner = inner

    def handle_request(self, request: httpx.Request) -> httpx.Response:
        self._name(request)
        return self._inner.handle_request(request)

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        self._name(request)
        return await self._inner.handle_async_request(request)

    @staticmethod
    def _name(request: httpx.Request) -> None:
        request.headers["User-Agent"] = f"mycli/1.4 {request.headers['User-Agent']}"


def test_a_transport_passed_in_sees_the_header_set_and_may_put_its_name_first(
    make_client: ClientFactory,
) -> None:
    origin = Origin()
    client = make_client(
        api_key="secret-key",
        base_url=API,
        transport=Naming(origin.transport),
        cache=False,
        retries=0,
    )

    client.lookup(PUBLIC_IP)
    client.database.download_bytes("vpn_ip_v1", "mmdb")
    client.oauth.metadata()

    assert origin.sent() == [
        "api.example/8.8.8.8",
        "api.example/api/v1/database/download",
        "storage.example/blob",
        "api.example/.well-known/oauth-authorization-server",
    ]
    assert origin.agents() == [[f"mycli/1.4 vpndetection-python/{vpndetection.__version__}"]] * 4
