"""What each call makes of an answer it cannot read, and of a 4xx whose body is not the API's.

A 2xx no call can read is the server's failure: a retried `server_error` carrying the status,
never a raw error and never a hole handed back as the answer. A 4xx is classified by its
status alone, whatever its body, and sent once. 5.7.1 sent a `null` 200 once and raised a raw
`TypeError`, carried no status on the rest, and decoded a proxy's HTML 401, an empty 403 or
an HTML 429 into a retried `server_error`, sent three times (measured 2026-10-15).
"""

from __future__ import annotations

import dataclasses
import datetime
import functools
import json
import typing
from collections.abc import Callable
from typing import Any

import httpx
import pytest
from helpers import TESTDATA, ClientFactory

from vpndetection import Asn, Result, VpnDetail, VPNDetectionError, _core
from vpndetection.middleware import missing_members

LOOKUP = {"ip": "8.8.8.8", "is_vpn": False}

DATABASE: dict[str, Any] = {
    "base": "vpn_ip",
    "name": "VPN IP",
    "summary": "Addresses VPN providers exit from.",
    "license_type": None,
    "starts": None,
    "expires": None,
    "renews_at": None,
    "notice_due_at": None,
    "in_term": False,
    "standing": "unlicensed",
    "open": False,
    "versions": [],
}

DOWNLOAD: dict[str, Any] = {
    "dataset_id": "vpn_ip_v1",
    "format": "mmdb",
    "outcome": "ok",
    "sample": False,
    "open": False,
    "bytes": None,
    "http_status": None,
    "apikey_id": None,
    "client_ip": None,
    "user_agent": None,
    "created": "2026-10-15T06:00:00Z",
}

VERSION: dict[str, Any] = {
    "id": "vpn_ip_v1",
    "version": 1,
    "summary": "The first release.",
    "formats": [{"format": "mmdb", "bytes": 760}],
}
METADATA: dict[str, Any] = {
    "id": "vpn_ip_v1",
    "updated": "2026-10-20",
    "entries": 5,
    "schema": {"csv": [{"name": "ip", "type": "string"}]},
    "size": {"mmdb": 760},
    "update_freq": "daily",
}
ENTITLEMENT: dict[str, Any] = {
    "org_id": "85bb51e4-2eb6-4a31-8e4d-02ba8b98fe61",
    "apikey": {"id": "0ab424cc-7619-4dad-b027-afacdc2cedb0", "expires": None, "allowed_cidrs": []},
    "plan": {"key": "max", "name": "Max", "tier": "max"},
    "usage": {
        "requests": 580,
        "quota": 5000000,
        "hard_limit": None,
        "window_start": "2026-09-04T07:00:00Z",
        "window_end": "2026-10-04T07:00:00Z",
    },
}
DETAILS: dict[str, dict[str, Any]] = {
    "vpn": {
        "provider": "nordvpn",
        "provider_name": "NordVPN",
        "confidence": "high",
        "last_seen": "2026-10-01",
    },
    "dcproxy": {
        "provider": "p",
        "provider_name": "P",
        "hits": 3,
        "hits_days_pct": 50,
        "providers_num": 1,
    },
    "resproxy": {"match": "address", "provider": "p", "provider_name": "P", "hits": 3},
    "mobproxy": {"match": "block", "provider": "p", "provider_name": "P", "hits": 3},
    "ispproxy": {
        "provider": "brightdata",
        "provider_name": "Bright Data",
        "first_seen": "2026-12-03",
        "last_seen": "2026-12-03",
        "confidence": "high",
    },
    "pubproxy": {
        "entry": True,
        "exit": True,
        "protocols": ["http"],
        "num_ports": 2,
        "num_proxies": 3,
    },
    "bot": {
        "provider": "google",
        "provider_name": "Google",
        "agents": ["GoogleOther", "Googlebot"],
        "categories": ["other", "search_engine"],
        "verified": True,
        "identity": "verified",
        "verified_by": "list",
        "confidence": "high",
        "first_seen": "2026-11-21",
        "last_seen": "2026-11-21",
    },
}
ASN: dict[str, Any] = {
    "asn": 15169,
    "name": "Google LLC",
    "domain": "google.com",
    "type": "hosting",
    "prefix": "66.249.64.0/20",
    "country": "US",
    "rpki_status": "valid",
}


def _database(version: dict[str, Any]) -> dict[str, Any]:
    return {"databases": [{**DATABASE, "versions": [{**VERSION, **version}]}]}


def _detailed(detail: str, **members: Any) -> dict[str, Any]:
    return {**LOOKUP, f"is_{detail}": True, detail: {**DETAILS[detail], **members}}


def _asn_without(member: str) -> dict[str, Any]:
    return {**LOOKUP, "asn": {name: value for name, value in ASN.items() if name != member}}


CALLS: dict[str, tuple[str, Callable[[Any], Any]]] = {
    "lookup": ("/8.8.8.8", lambda c: c.lookup("8.8.8.8")),
    "my_ip": ("/myip", lambda c: c.my_ip()),
    "my_entitlement": ("/api/v1/entitlement", lambda c: c.my_entitlement()),
    "list": ("/api/v1/database/list", lambda c: c.database.list()),
    "metadata": ("/api/v1/database/metadata", lambda c: c.database.metadata("vpn_ip_v1")),
    "checksums": (
        "/api/v1/database/checksum",
        lambda c: c.database.checksums("vpn_ip_v1", "mmdb"),
    ),
    "downloads": ("/api/v1/database/downloads", lambda c: c.database.downloads()),
    "download_url": (
        "/api/v1/database/download",
        lambda c: c.database.download_url("vpn_ip_v1", "mmdb"),
    ),
}

UNREADABLE = {
    "HTML": "<html><body>502 Bad Gateway</body></html>",
    "empty": "",
    "null": "null",
    "a list": "[]",
    "an empty object": "{}",
    "cut off": '{"ip": "8.8.8.8", "is_',
}

NOT_THE_APIS = {
    "HTML 400": (400, "<html>400</html>", "bad_request"),
    "HTML 401": (401, "<html>401</html>", "unauthorized"),
    "empty 403": (403, "", "forbidden"),
    "HTML 404": (404, "<html>404</html>", "bad_request"),
    "HTML 429": (429, "<html>429</html>", "quota_exceeded"),
}


class Raw:
    """Answers every request with one status and body, and counts what reached it."""

    def __init__(self, status: int, body: str, content_type: str = "text/html") -> None:
        self.paths: list[str] = []
        self.transport = httpx.MockTransport(self._handle)
        self._status = status
        self._body = body
        self._content_type = content_type

    def _handle(self, request: httpx.Request) -> httpx.Response:
        self.paths.append(request.url.path)
        return httpx.Response(
            self._status,
            content=self._body.encode(),
            headers={"content-type": self._content_type},
        )


def outcome_of(call: Callable[[], Any]) -> Any:
    try:
        return call()
    except VPNDetectionError as err:
        return err


@pytest.fixture(autouse=True)
def no_backoff(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(_core, "_BACKOFF_BASE", 0.0)


@pytest.mark.parametrize("body", list(UNREADABLE.values()), ids=list(UNREADABLE))
@pytest.mark.parametrize("name", list(CALLS))
def test_an_unreadable_2xx_is_a_retried_server_error_carrying_its_status(
    make_client: ClientFactory, name: str, body: str
) -> None:
    path, call = CALLS[name]
    origin = Raw(200, body)
    client = make_client(transport=origin.transport, cache=False, retries=2)

    outcome = outcome_of(lambda: call(client))

    assert isinstance(outcome, VPNDetectionError), f"{name} answered {outcome!r}"
    assert (outcome.kind, outcome.status) == ("server_error", 200), repr(outcome)
    assert origin.paths == [path] * 3


@pytest.mark.parametrize("reply", list(NOT_THE_APIS.values()), ids=list(NOT_THE_APIS))
@pytest.mark.parametrize("name", list(CALLS))
def test_a_4xx_whose_body_is_not_the_apis_is_classified_by_its_status_and_sent_once(
    make_client: ClientFactory, name: str, reply: tuple[int, str, str]
) -> None:
    status, body, kind = reply
    path, call = CALLS[name]
    origin = Raw(status, body)
    client = make_client(transport=origin.transport, cache=False, retries=2)

    outcome = outcome_of(lambda: call(client))

    assert isinstance(outcome, VPNDetectionError), f"{name} answered {outcome!r}"
    assert (outcome.kind, outcome.status) == (kind, status), repr(outcome)
    assert origin.paths == [path]


MALFORMED = {
    "a lookup's ip null": ("lookup", {**LOOKUP, "ip": None}),
    "a lookup's is_vpn a string": ("lookup", {**LOOKUP, "is_vpn": "yes"}),
    "a lookup's is_vpn null": ("lookup", {**LOOKUP, "is_vpn": None}),
    "a lookup's is_vpn a number": ("lookup", {**LOOKUP, "is_vpn": 1}),
    "my_ip's is_vpn a string": ("my_ip", {**LOOKUP, "is_vpn": "yes"}),
    "my_ip's is_vpn null": ("my_ip", {**LOOKUP, "is_vpn": None}),
    "a lookup's is_hosting a number": ("lookup", {**LOOKUP, "is_hosting": 1}),
    "my_ip's ip null": ("my_ip", {**LOOKUP, "ip": None}),
    "databases null": ("list", {"databases": None}),
    "a database null": ("list", {"databases": [None]}),
    "a database's base null": ("list", {"databases": [{**DATABASE, "base": None}]}),
    "a database's versions null": ("list", {"databases": [{**DATABASE, "versions": None}]}),
    "downloads null": ("downloads", {"downloads": None}),
    "a download's dataset_id null": (
        "downloads",
        {"downloads": [{**DOWNLOAD, "dataset_id": None}]},
    ),
    "checksums null": ("checksums", {"id": "vpn_ip_v1", "format": "mmdb", "checksums": None}),
    # Through 5.11.0 a scalar of another type was handed back as it came.
    "a version's version a numeric string": ("list", _database(version={"version": "3"})),
    "a version's version not a number": ("list", _database(version={"version": "x"})),
    "a format's bytes a numeric string": (
        "list",
        _database(version={"formats": [{"format": "mmdb", "bytes": "760"}]}),
    ),
    "a database's open a string": ("list", {"databases": [{**DATABASE, "open": "yes"}]}),
    "a database's name a number": ("list", {"databases": [{**DATABASE, "name": 1}]}),
    "databases an empty object": ("list", {"databases": {}}),
    "metadata's entries a numeric string": ("metadata", {**METADATA, "entries": "5"}),
    "a metadata size a numeric string": ("metadata", {**METADATA, "size": {"mmdb": "760"}}),
    "a metadata size a list": ("metadata", {**METADATA, "size": {"mmdb": [760]}}),
    "a checksum a number": (
        "checksums",
        {"id": "vpn_ip_v1", "format": "mmdb", "checksums": {"mmdb": 1}},
    ),
    "a download's bytes a numeric string": (
        "downloads",
        {"downloads": [{**DOWNLOAD, "bytes": "760"}]},
    ),
    "a download's sample a string": ("downloads", {"downloads": [{**DOWNLOAD, "sample": "no"}]}),
    "a download's http_status a numeric string": (
        "downloads",
        {"downloads": [{**DOWNLOAD, "http_status": "302"}]},
    ),
    "downloads an empty object": ("downloads", {"downloads": {}}),
    "a lookup's dcproxy hits a numeric string": ("lookup", _detailed("dcproxy", hits="3")),
    "a lookup's vpn an empty list": ("lookup", {**LOOKUP, "vpn": []}),
    "a lookup's vpn an empty string": ("lookup", {**LOOKUP, "vpn": ""}),
    "a lookup's vpn a list of pairs": ("lookup", {**LOOKUP, "vpn": [["provider", "x"]]}),
    "my_ip's asn an empty string": ("my_ip", {**LOOKUP, "asn": ""}),
    "a metadata's schema a list": ("metadata", {**METADATA, "schema": []}),
    "a metadata's schema a string": ("metadata", {**METADATA, "schema": ""}),
    "a metadata's size a list of pairs": ("metadata", {**METADATA, "size": [["mmdb", 1]]}),
    "a metadata's sample row a list": ("metadata", {**METADATA, "sample": {"csv": [[]]}}),
    "a metadata's sample row a string": ("metadata", {**METADATA, "sample": {"csv": [""]}}),
    "a metadata's sample rows a string": ("metadata", {**METADATA, "sample": {"csv": "ab"}}),
    "a version's sample_formats a string": ("list", _database({"sample_formats": "mmdb"})),
    "a version's sample_formats an object": (
        "list",
        _database({"sample_formats": {"mmdb": 1}}),
    ),
    "checksums a list of pairs": ("checksums", {"checksums": [["md5", "x"]]}),
    "a lookup's resproxy match a number": ("lookup", _detailed("resproxy", match=1)),
    "a lookup's mobproxy match null": ("lookup", _detailed("mobproxy", match=None)),
    "a lookup's ispproxy provider a number": ("lookup", _detailed("ispproxy", provider=1)),
    "a lookup's ispproxy confidence a number": ("lookup", _detailed("ispproxy", confidence=1)),
    "a lookup's is_ispproxy a string": ("lookup", {**LOOKUP, "is_ispproxy": "yes"}),
    "a lookup's pubproxy num_ports a numeric string": (
        "lookup",
        _detailed("pubproxy", num_ports="2"),
    ),
    "a lookup's pubproxy entry a string": ("lookup", _detailed("pubproxy", entry="yes")),
    "a lookup's pubproxy protocols of numbers": ("lookup", _detailed("pubproxy", protocols=[1])),
    "a lookup's vpn provider a list": ("lookup", _detailed("vpn", provider=["x"])),
    "a lookup's vpn provider_name a number": ("lookup", _detailed("vpn", provider_name=1)),
    "a lookup's is_bogon a string": ("lookup", {**LOOKUP, "is_bogon": "no"}),
    "a lookup's asn country missing": ("lookup", _asn_without("country")),
    "a lookup's asn rpki_status missing": ("lookup", _asn_without("rpki_status")),
    "a lookup's asn country null": ("lookup", {**LOOKUP, "asn": {**ASN, "country": None}}),
    "a lookup's asn rpki_status null": (
        "lookup",
        {**LOOKUP, "asn": {**ASN, "rpki_status": None}},
    ),
    "a lookup's asn type null": ("lookup", {**LOOKUP, "asn": {**ASN, "type": None}}),
    "a lookup's asn type a number": ("lookup", {**LOOKUP, "asn": {**ASN, "type": 1}}),
    "a lookup's asn type a list": ("lookup", {**LOOKUP, "asn": {**ASN, "type": ["isp"]}}),
    "my_ip's asn type null": ("my_ip", {**LOOKUP, "asn": {**ASN, "type": None}}),
    "my_ip's asn country missing": ("my_ip", _asn_without("country")),
    "my_ip's asn rpki_status null": ("my_ip", {**LOOKUP, "asn": {**ASN, "rpki_status": None}}),
    "a lookup's is_bot a string": ("lookup", {**LOOKUP, "is_bot": "yes"}),
    "a lookup's bot agents of numbers": ("lookup", _detailed("bot", agents=[1])),
    "a lookup's bot categories a string": ("lookup", _detailed("bot", categories="seo")),
    "a lookup's bot verified a string": ("lookup", _detailed("bot", verified="yes")),
    "my_ip's dcproxy hits a numeric string": ("my_ip", _detailed("dcproxy", hits="3")),
    "the entitlement's quota a numeric string": (
        "my_entitlement",
        {**ENTITLEMENT, "usage": {**ENTITLEMENT["usage"], "quota": "5000000"}},
    ),
    "the entitlement's tier a number": (
        "my_entitlement",
        {**ENTITLEMENT, "plan": {"key": "max", "name": "Max", "tier": 1}},
    ),
    "the entitlement's plan name a number": (
        "my_entitlement",
        {**ENTITLEMENT, "plan": {"key": "max", "name": 7, "tier": "max"}},
    ),
    "the entitlement's plan name null": (
        "my_entitlement",
        {**ENTITLEMENT, "plan": {"key": "max", "name": None, "tier": "max"}},
    ),
    "the entitlement's plan name missing": (
        "my_entitlement",
        {**ENTITLEMENT, "plan": {"key": "max", "tier": "max"}},
    ),
    "a database's standing a number": ("list", {"databases": [{**DATABASE, "standing": 7}]}),
    "a download's outcome a number": (
        "downloads",
        {"downloads": [{**DOWNLOAD, "outcome": 1}]},
    ),
}


@pytest.mark.parametrize("case", list(MALFORMED.values()), ids=list(MALFORMED))
def test_a_member_the_api_always_sends_sent_as_null_or_the_wrong_type_is_its_failure(
    make_client: ClientFactory, case: tuple[str, dict[str, Any]]
) -> None:
    name, body = case
    path, call = CALLS[name]
    origin = Raw(200, json.dumps(body))
    client = make_client(transport=origin.transport, cache=False, retries=2)

    outcome = outcome_of(lambda: call(client))

    assert isinstance(outcome, VPNDetectionError), f"{name} answered {outcome!r}"
    assert (outcome.kind, outcome.status) == ("server_error", 200), repr(outcome)
    assert origin.paths == [path] * 3


def test_a_served_is_bogon_reaches_the_result(make_client: ClientFactory) -> None:
    for served in (True, False):
        origin = Raw(200, json.dumps({**LOOKUP, "is_bogon": served}))
        client = make_client(transport=origin.transport, cache=False)

        result = client.lookup("8.8.8.8")

        assert result.is_bogon is served
        assert origin.paths == ["/8.8.8.8"]


def test_the_fixtures_above_read_as_answers(make_client: ClientFactory) -> None:
    # Each malformed case is one member away from these, so they must read as they are.
    for name, body in [
        ("list", {"databases": [DATABASE]}),
        ("list", _database(version={})),
        ("downloads", {"downloads": [DOWNLOAD]}),
        ("downloads", {"downloads": [{**DOWNLOAD, "bytes": 760, "http_status": 302}]}),
    ]:
        path, call = CALLS[name]
        origin = Raw(200, json.dumps(body))
        client = make_client(transport=origin.transport, cache=False, retries=2)

        assert len(call(client)) == 1
        assert origin.paths == [path]
    for name, body in [
        ("metadata", METADATA),
        ("my_entitlement", ENTITLEMENT),
        ("lookup", _detailed("vpn")),
        ("lookup", _detailed("dcproxy")),
        ("lookup", _detailed("ispproxy")),
        ("lookup", _detailed("ispproxy", confidence="very_high")),
        ("lookup", _detailed("pubproxy")),
        ("lookup", _detailed("bot")),
        ("lookup", {**LOOKUP, "asn": ASN}),
        ("my_ip", _detailed("dcproxy")),
        ("my_ip", {**LOOKUP, "asn": ASN}),
    ]:
        path, call = CALLS[name]
        origin = Raw(200, json.dumps(body))
        client = make_client(transport=origin.transport, cache=False, retries=2)

        assert not isinstance(outcome_of(functools.partial(call, client)), VPNDetectionError), name
        assert origin.paths == [path]


# The free plan's answer carries the AS without its `type`, a paid plan's member (spec 2026.11.26).
# Each answer is read, so a keyless lookup does not fail the moment the API stops sending it.
FREE_ASN: dict[str, Any] = {name: value for name, value in ASN.items() if name != "type"}


@pytest.mark.parametrize("call", ["lookup", "my_ip"])
def test_an_answer_whose_asn_lacks_the_type_is_read_with_the_type_absent(
    make_client: ClientFactory, call: str
) -> None:
    path, run = CALLS[call]
    origin = Raw(200, json.dumps({**LOOKUP, "asn": FREE_ASN}))
    client = make_client(transport=origin.transport, cache=False, retries=2)

    result = run(client)

    assert isinstance(result, Result), f"{call} answered {result!r}"
    assert result.asn == Asn(
        asn=15169,
        name="Google LLC",
        domain="google.com",
        type=None,
        prefix="66.249.64.0/20",
        country="US",
        rpki_status="valid",
    )
    assert result.asn.type is None, "never the empty string a served type may also be"
    assert "type" not in result.raw["asn"], "raw is the answer as served"
    assert origin.paths == [path], "a readable answer is never retried"


def test_a_batch_entry_whose_asn_lacks_the_type_is_read_too(make_client: ClientFactory) -> None:
    body = {"results": {"8.8.8.8": {**LOOKUP, "asn": FREE_ASN}}}
    origin = Raw(200, json.dumps(body))
    client = make_client(transport=origin.transport, cache=False, retries=2)

    answer = client.lookup_batch(["8.8.8.8"])["8.8.8.8"]

    assert isinstance(answer, Result), repr(answer)
    assert answer.asn is not None and answer.asn.type is None
    assert "type" not in answer.raw["asn"]
    assert origin.paths == ["/batch"]


@pytest.mark.parametrize("served", ["hosting", "isp", ""])
def test_an_asn_type_the_answer_carries_is_read_as_served(
    make_client: ClientFactory, served: str
) -> None:
    origin = Raw(200, json.dumps({**LOOKUP, "asn": {**ASN, "type": served}}))
    client = make_client(transport=origin.transport, cache=False)

    result = client.lookup("8.8.8.8")

    assert result.asn is not None and result.asn.type == served
    assert result.raw["asn"]["type"] == served


def test_the_asn_type_is_optional_at_the_place_it_had() -> None:
    """`type` is `str | None` at its place in the constructor, so an `Asn` built by hand, by
    position or by name, still builds, and an absent type is never the empty string."""
    members = dataclasses.fields(Asn)
    assert [member.name for member in members] == [
        "asn",
        "name",
        "domain",
        "type",
        "prefix",
        "country",
        "rpki_status",
    ]
    assert typing.get_type_hints(Asn)["type"] == (str | None)
    assert Asn().type is None
    assert Asn(15169, "Google LLC", "google.com", "hosting").type == "hosting"
    assert Asn(type="").type == "", "a served empty type stays an empty string"


# The basics: no `is_vpn` and no AS `type`. An answer carrying `cap_reached` true raises, so
# this one, which does not, is the shape a held member's absence reads from: `is_vpn` is
# `None`, never `False`, and a condition on it is a plan gap.
BASICS: dict[str, Any] = {
    "ip": "8.8.8.8",
    "is_relay": False,
    "is_tor": False,
    "asn": FREE_ASN,
}


@pytest.mark.parametrize("call", ["lookup", "my_ip"])
def test_an_answer_without_is_vpn_is_read_with_it_absent_and_left_out(
    make_client: ClientFactory, call: str
) -> None:
    path, run = CALLS[call]
    origin = Raw(200, json.dumps(BASICS), "application/json")
    client = make_client(transport=origin.transport, cache=False, retries=2)

    result = run(client)

    assert isinstance(result, Result), f"{call} answered {result!r}"
    assert result.is_vpn is None, "never False: it was not checked"
    assert "is_vpn" not in result.raw, "raw is the answer as served"
    assert result.flagged("is_vpn") is False
    assert missing_members({"is_vpn": True}, result) == ["is_vpn"], "the core sees it left out"
    assert origin.paths == [path], "a readable answer is never retried"


def test_a_batch_entry_without_is_vpn_is_read_too(make_client: ClientFactory) -> None:
    body = {"results": {"8.8.8.8": BASICS, "1.1.1.1": {"ip": "1.1.1.1", "is_vpn": True}}}
    origin = Raw(200, json.dumps(body), "application/json")
    client = make_client(transport=origin.transport, cache=False, retries=2)

    answers = client.lookup_batch(["8.8.8.8", "1.1.1.1"])

    basics, full = answers["8.8.8.8"], answers["1.1.1.1"]
    assert isinstance(basics, Result) and isinstance(full, Result), repr(answers)
    assert basics.is_vpn is None and "is_vpn" not in basics.raw
    assert missing_members({"is_vpn": True}, basics) == ["is_vpn"]
    assert full.is_vpn is True and missing_members({"is_vpn": True}, full) == []
    assert origin.paths == ["/batch"]


def test_a_batch_entry_whose_is_vpn_is_null_is_that_addresss_failure(
    make_client: ClientFactory,
) -> None:
    body = {"results": {"8.8.8.8": {**LOOKUP, "is_vpn": None}, "1.1.1.1": BASICS}}
    origin = Raw(200, json.dumps(body), "application/json")
    client = make_client(transport=origin.transport, cache=False, retries=0)

    answers = client.lookup_batch(["8.8.8.8", "1.1.1.1"])

    assert isinstance(answers["8.8.8.8"], VPNDetectionError)
    assert answers["8.8.8.8"].kind == "server_error"
    assert isinstance(answers["1.1.1.1"], Result)


@pytest.mark.parametrize("served", [True, False])
def test_an_is_vpn_the_answer_carries_is_read_as_served(
    make_client: ClientFactory, served: bool
) -> None:
    origin = Raw(200, json.dumps({**LOOKUP, "is_vpn": served}), "application/json")
    client = make_client(transport=origin.transport, cache=False)

    result = client.lookup("8.8.8.8")

    assert result.is_vpn is served and result.raw["is_vpn"] is served
    assert missing_members({"is_vpn": True}, result) == []


def test_a_cached_answer_keeps_is_vpn_among_what_the_wire_left_out(
    make_client: ClientFactory,
) -> None:
    origin = Raw(200, json.dumps(BASICS), "application/json")
    client = make_client(transport=origin.transport)

    first, second = client.lookup("8.8.8.8"), client.lookup("8.8.8.8")

    assert origin.paths == ["/8.8.8.8"], "the second lookup was the cache's"
    assert second == first and second is not first, "each call its own copy"
    assert missing_members({"is_vpn": True}, second) == ["is_vpn"]


def test_the_result_is_vpn_is_optional_at_the_place_it_had() -> None:
    """`is_vpn` is `bool | None` second in the constructor, so a `Result` built by hand, by
    position or by name, still builds, and one with none reads absent rather than false."""
    names = [member.name for member in dataclasses.fields(Result)]
    assert names[:3] == ["ip", "is_vpn", "is_bogon"]
    assert typing.get_type_hints(Result)["is_vpn"] == (bool | None)
    assert Result("1.1.1.1", True).is_vpn is True
    assert Result(ip="1.1.1.1", is_vpn=False).is_vpn is False
    assert Result(ip="1.1.1.1").is_vpn is None


def test_a_result_has_no_trial_expired_and_a_vpn_detail_no_method() -> None:
    """Both went with the capped answer's major: the API sends neither."""
    assert "trial_expired" not in {member.name for member in dataclasses.fields(Result)}
    assert "method" not in {member.name for member in dataclasses.fields(VpnDetail)}


# A 429 with no Retry-After is a spent quota, a caller with no key's past its address's: never
# retried, and its message reaches the caller.
SPENT = (
    "this address's quota without an API key is used until it resets; "
    "a free key answers on: https://x.example"
)


@pytest.mark.parametrize("call", ["lookup", "my_ip"])
def test_a_429_without_retry_after_is_sent_once_and_keeps_the_apis_message(
    make_client: ClientFactory, call: str
) -> None:
    path, run = CALLS[call]
    origin = Raw(429, json.dumps({"error": SPENT}), "application/json")
    client = make_client(transport=origin.transport, cache=False, retries=2)

    outcome = outcome_of(lambda: run(client))

    assert isinstance(outcome, VPNDetectionError), f"{call} answered {outcome!r}"
    assert (outcome.kind, outcome.status, outcome.retryable) == ("quota_exceeded", 429, False)
    assert str(outcome) == SPENT
    assert origin.paths == [path]


def test_a_batch_429_without_retry_after_is_sent_once_and_keeps_the_apis_message(
    make_client: ClientFactory,
) -> None:
    origin = Raw(429, json.dumps({"error": SPENT}), "application/json")
    client = make_client(transport=origin.transport, cache=False, retries=2)

    answers = client.lookup_batch(["8.8.8.8", "1.1.1.1"])

    assert list(answers) == ["8.8.8.8", "1.1.1.1"]
    for address, outcome in answers.items():
        assert isinstance(outcome, VPNDetectionError), f"{address} answered {outcome!r}"
        assert (outcome.kind, outcome.status, outcome.retryable) == ("quota_exceeded", 429, False)
        assert str(outcome) == SPENT
    assert origin.paths == ["/batch"], "the whole call is sent once"


# A date-time and a date are RFC 3339's and nothing else. 5.12.0 read them with
# `fromisoformat`, so a date-time with no offset came back naive, a date alone as midnight,
# and `+0500`, `+05`, `+05:60`, a space for the `T`, no seconds, a comma for the point,
# week dates and the basic format as dates (measured 2026-10-25). RFC 3339's lowercase `t`
# and `z` are read, which 5.12.2 refused (measured 2026-10-28).
DATED: dict[str, tuple[str, Callable[[Any], Any], Callable[[Any], Any], bool]] = {
    "a database's starts": (
        "list",
        lambda v: {"databases": [{**DATABASE, "starts": v}]},
        lambda answer: answer[0].starts,
        True,
    ),
    "a download's created": (
        "downloads",
        lambda v: {"downloads": [{**DOWNLOAD, "created": v}]},
        lambda answer: answer[0].created,
        True,
    ),
    "the entitlement's window_start": (
        "my_entitlement",
        lambda v: {**ENTITLEMENT, "usage": {**ENTITLEMENT["usage"], "window_start": v}},
        lambda answer: answer.usage.window_start,
        True,
    ),
    "the key's expires": (
        "my_entitlement",
        lambda v: {**ENTITLEMENT, "apikey": {**ENTITLEMENT["apikey"], "expires": v}},
        lambda answer: answer.apikey.expires,
        True,
    ),
    "metadata's updated": (
        "metadata",
        lambda v: {**METADATA, "updated": v},
        lambda answer: answer.updated,
        False,
    ),
    "a lookup's vpn last_seen": (
        "lookup",
        lambda v: _detailed("vpn", last_seen=v),
        lambda answer: answer.vpn.last_seen,
        False,
    ),
    "a lookup's dcproxy first_seen": (
        "lookup",
        lambda v: _detailed("dcproxy", first_seen=v),
        lambda answer: answer.dcproxy.first_seen,
        False,
    ),
    "a lookup's ispproxy first_seen": (
        "lookup",
        lambda v: _detailed("ispproxy", first_seen=v),
        lambda answer: answer.ispproxy.first_seen,
        False,
    ),
    "a lookup's ispproxy last_seen": (
        "lookup",
        lambda v: _detailed("ispproxy", last_seen=v),
        lambda answer: answer.ispproxy.last_seen,
        False,
    ),
    "my_ip's vpn last_seen": (
        "my_ip",
        lambda v: _detailed("vpn", last_seen=v),
        lambda answer: answer.vpn.last_seen,
        False,
    ),
}

NOT_DATE_TIMES = [
    "x",
    "tomorrow",
    "monday",
    "2026-02-30T10:00:00Z",
    "2026-10-05T24:00:00Z",
    "2026-10-05T10:00:60Z",
    "2026-10-05T10:00:00",
    "2026-10-05",
    "2026-10-05 10:00:00Z",
    "2026-10-05T10:00Z",
    "2026-10-05T10:00:00+0500",
    "2026-10-05T10:00:00+05",
    "2026-10-05T10:00:00+05:60",
    "2026-10-05T10:00:00+24:00",
    "2026-10-05T10:00:00+05:00:30",
    "20261005T100000Z",
    "2026-W41-1T10:00:00Z",
    "2026-10-1T10:00:00Z",
    "2026-10-05T10:00:00,5Z",
    " 2026-10-05T10:00:00Z",
    "2026-10-05x10:00:00Z",
    "2026-10-05T10:00:00y",
]

NOT_DATES = [
    "x",
    "tomorrow",
    "monday",
    "2026-02-30",
    "2026-10-05T10:00:00Z",
    "20261005",
    "2026-W41-1",
    "2026-W41",
    "2026-10-1",
    " 2026-10-05",
]


@pytest.mark.parametrize(
    ("member", "value"),
    [
        (member, value)
        for member, (_, _, _, timed) in DATED.items()
        for value in (NOT_DATE_TIMES if timed else NOT_DATES)
    ],
)
def test_a_date_in_a_form_its_format_does_not_name_is_a_retried_server_error(
    make_client: ClientFactory, member: str, value: str
) -> None:
    name, body, _, _ = DATED[member]
    path, call = CALLS[name]
    origin = Raw(200, json.dumps(body(value)))
    client = make_client(transport=origin.transport, cache=False, retries=2)

    outcome = outcome_of(lambda: call(client))

    assert isinstance(outcome, VPNDetectionError), f"{member} {value!r} answered {outcome!r}"
    assert (outcome.kind, outcome.status) == ("server_error", 200), repr(outcome)
    assert origin.paths == [path] * 3


UTC = datetime.UTC
SPELLINGS = {
    "2026-10-05T10:00:00Z": datetime.datetime(2026, 10, 5, 10, tzinfo=UTC),
    "2026-10-05t10:00:00Z": datetime.datetime(2026, 10, 5, 10, tzinfo=UTC),
    "2026-10-05T10:00:00z": datetime.datetime(2026, 10, 5, 10, tzinfo=UTC),
    "2026-10-05t10:00:00.5z": datetime.datetime(2026, 10, 5, 10, 0, 0, 500000, UTC),
    "2026-10-05T10:00:00.123456789-00:00": datetime.datetime(2026, 10, 5, 10, 0, 0, 123456, UTC),
    "2026-10-05T10:00:00.5+05:30": datetime.datetime(
        2026, 10, 5, 10, 0, 0, 500000, datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    ),
    "2026-10-05T10:00:00-23:59": datetime.datetime(
        2026, 10, 5, 10, tzinfo=datetime.timezone(-datetime.timedelta(hours=23, minutes=59))
    ),
}


@pytest.mark.parametrize("value", list(SPELLINGS))
@pytest.mark.parametrize("member", [m for m, (_, _, _, timed) in DATED.items() if timed])
def test_every_rfc_3339_spelling_of_a_date_time_is_read(
    make_client: ClientFactory, member: str, value: str
) -> None:
    name, body, read, _ = DATED[member]
    path, call = CALLS[name]
    served = body(value)
    origin = Raw(200, json.dumps(served))
    client = make_client(transport=origin.transport, cache=False, retries=2)

    answer = call(client)

    assert read(answer) == SPELLINGS[value]
    assert read(answer).utcoffset() == SPELLINGS[value].utcoffset()
    assert origin.paths == [path]


@pytest.mark.parametrize("member", [m for m, (_, _, _, timed) in DATED.items() if not timed])
def test_a_full_date_is_read(make_client: ClientFactory, member: str) -> None:
    name, body, read, _ = DATED[member]
    _, call = CALLS[name]
    origin = Raw(200, json.dumps(body("2026-10-05")))
    client = make_client(transport=origin.transport, cache=False, retries=2)

    assert read(call(client)) == datetime.date(2026, 10, 5)


# The days the ssh, smtp, web, dns_resolver, bittorrent and bot details carry took
# `format: date` in spec 2026.11.23. They stay the wire's text, and 5.21.0 handed any text
# on: `x` or `2026-02-30` came back as a bot's first_seen.
WEB_ROW: dict[str, Any] = {
    "port": 443,
    "tls_ok": True,
    "session_ok": True,
    "status_code": 200,
    "server": "cloudflare",
    "location": "",
    "title": "",
    "cert_subject_cn": "cloudflare-dns.com",
    "cert_subject_o": "Cloudflare, Inc.",
    "cert_issuer_dn": "CN=WE2,O=Google Trust Services,C=US",
    "cert_browser_trusted": True,
    "tls_version": "TLS 1.3",
    "first_seen": "2026-08-04",
    "last_seen": "2026-11-21",
}
SEEN_DETAILS: dict[str, dict[str, Any]] = {
    "ssh": {"port": 22, "first_seen": "2026-08-04", "last_seen": "2026-11-21"},
    "smtp": {"port": 25, "first_seen": "2026-08-04", "last_seen": "2026-11-21"},
    "dns_resolver": {"port": 53, "first_seen": "2026-08-04", "last_seen": "2026-11-21"},
    "bittorrent": {
        "verified": True,
        "first_seen": "2026-08-04",
        "last_seen": "2026-11-21",
        "last_reachable": "",
    },
    "bot": {**DETAILS["bot"], "first_seen": "2026-08-04", "last_seen": "2026-11-21"},
}


def _seen(detail: str, member: str, value: str) -> dict[str, Any]:
    if detail == "web":
        return {**LOOKUP, "is_web": True, "web": [{**WEB_ROW, member: value}]}
    return {**LOOKUP, f"is_{detail}": True, detail: {**SEEN_DETAILS[detail], member: value}}


def _read_seen(answer: Result, detail: str, member: str) -> Any:
    held = answer.web[0] if detail == "web" and answer.web else getattr(answer, detail)
    return getattr(held, member)


DAYS = [
    (detail, member)
    for detail in ("ssh", "smtp", "web", "dns_resolver", "bittorrent", "bot")
    for member in ("first_seen", "last_seen")
]

NOT_DAYS = [
    "x",
    "tomorrow",
    "monday",
    "2026-02-30",
    "2026-11-21T24:00",
    "2026-11-21T10:00:00Z",
    "2026-11-21+05",
    "2026-11-21\n",
    "2026-11-2\u0661",
    "20261121",
    "2026-W47-6",
]


@pytest.mark.parametrize("value", NOT_DAYS)
def test_a_bot_detail_first_seen_that_is_no_day_is_a_retried_server_error(
    make_client: ClientFactory, value: str
) -> None:
    served = Raw(200, json.dumps(_seen("bot", "first_seen", "2026-11-21")))
    read = make_client(transport=served.transport, cache=False, retries=2).lookup("8.8.8.8")
    assert read.bot is not None
    assert read.bot.first_seen == "2026-11-21"

    origin = Raw(200, json.dumps(_seen("bot", "first_seen", value)))
    client = make_client(transport=origin.transport, cache=False, retries=2)

    outcome = outcome_of(lambda: client.lookup("8.8.8.8"))

    assert isinstance(outcome, VPNDetectionError), f"{value!r} answered {outcome!r}"
    assert (outcome.kind, outcome.status) == ("server_error", 200), repr(outcome)
    assert origin.paths == ["/8.8.8.8"] * 3


@pytest.mark.parametrize(("detail", "member"), DAYS)
def test_each_detail_day_is_read_as_its_text_and_refused_when_it_is_no_day(
    make_client: ClientFactory, detail: str, member: str
) -> None:
    served = Raw(200, json.dumps(_seen(detail, member, "2026-10-05")))
    answer = make_client(transport=served.transport, cache=False, retries=2).lookup("8.8.8.8")
    assert _read_seen(answer, detail, member) == "2026-10-05"
    assert answer.raw[detail] == _seen(detail, member, "2026-10-05")[detail]

    origin = Raw(200, json.dumps(_seen(detail, member, "x")))
    client = make_client(transport=origin.transport, cache=False, retries=2)

    outcome = outcome_of(lambda: client.lookup("8.8.8.8"))

    assert isinstance(outcome, VPNDetectionError), f"{detail}.{member} answered {outcome!r}"
    assert (outcome.kind, outcome.status) == ("server_error", 200), repr(outcome)
    assert origin.paths == ["/8.8.8.8"] * 3


ENTRIES: dict[str, Any] = {
    "null": None,
    "a list": [],
    "an empty object": {},
    "ip null": {**LOOKUP, "ip": None},
    "is_vpn a string": {**LOOKUP, "is_vpn": "yes"},
    "asn type null": {**LOOKUP, "asn": {**ASN, "type": None}},
    "asn type a number": {**LOOKUP, "asn": {**ASN, "type": 1}},
}


@pytest.mark.parametrize("entry", list(ENTRIES.values()), ids=list(ENTRIES))
def test_a_batch_entry_it_cannot_read_is_that_addresss_error_alone(
    make_client: ClientFactory, entry: Any
) -> None:
    body = {"results": {"8.8.8.8": entry, "1.1.1.1": {**LOOKUP, "ip": "1.1.1.1"}}}
    origin = Raw(200, json.dumps(body))
    client = make_client(transport=origin.transport, cache=False, retries=2)

    answers = client.lookup_batch(["8.8.8.8", "1.1.1.1"])

    failed = answers["8.8.8.8"]
    assert isinstance(failed, VPNDetectionError), repr(failed)
    assert (failed.kind, failed.status) == ("server_error", 200)
    assert isinstance(answers["1.1.1.1"], Result)
    assert origin.paths == ["/batch"]


@pytest.mark.parametrize(
    "body",
    ["<html>502</html>", "", "null", "[]", "{}", '{"results": null}', '{"results": []}'],
    ids=["HTML", "empty", "null", "a list", "neither map", "results null", "results a list"],
)
def test_a_batch_answer_holding_neither_map_fails_its_chunk_retried(
    make_client: ClientFactory, body: str
) -> None:
    origin = Raw(200, body)
    client = make_client(transport=origin.transport, cache=False, retries=2)

    answers = client.lookup_batch(["8.8.8.8", "1.1.1.1"])

    for ip in ("8.8.8.8", "1.1.1.1"):
        failed = answers[ip]
        assert isinstance(failed, VPNDetectionError), f"{ip}: {failed!r}"
        assert (failed.kind, failed.status) == ("server_error", 200), repr(failed)
    assert origin.paths == ["/batch"] * 3


class Keys:
    """Answers a lookup, and keeps the Authorization header of each request."""

    def __init__(self) -> None:
        self.authorization: list[str | None] = []
        self.transport = httpx.MockTransport(self._handle)

    def _handle(self, request: httpx.Request) -> httpx.Response:
        self.authorization.append(request.headers.get("authorization"))
        return httpx.Response(200, json=LOOKUP)


@pytest.mark.parametrize("api_key", [None, "", "   ", "\t", "\r\n"])
def test_a_key_of_blanks_alone_is_no_key(make_client: ClientFactory, api_key: str | None) -> None:
    """5.7.1 sent a key of blanks as one, which httpx refuses, so every call failed as a
    retried network error with nothing sent."""
    origin = Keys()
    client = make_client(transport=origin.transport, cache=False, api_key=api_key)

    client.lookup("8.8.8.8")

    assert origin.authorization == [None]


def test_the_api_key_is_trimmed(make_client: ClientFactory) -> None:
    """A key pasted with a line ending around it went out padded, which httpx refuses, so
    every call failed as a retried network error with nothing sent (5.7.1)."""
    origin = Keys()
    client = make_client(transport=origin.transport, cache=False, api_key=" key\r\n")

    client.lookup("8.8.8.8")

    assert origin.authorization == ["Bearer key"]


@pytest.mark.parametrize(
    "api_key", ["key\r\nX-Injected: 1", "ke\ty", "key\x00", "key\x7f", "k\ney", "k\x85ey", "kéy"]
)
def test_a_control_character_or_one_outside_ascii_is_refused_where_the_key_is_set(
    make_client: ClientFactory, api_key: str
) -> None:
    """Accepted, a CR, LF or NUL failed every call as a retried network error with nothing
    sent, a character outside ASCII as a server_error, and a tab or DEL went out on the wire
    inside the header (5.7.1)."""
    with pytest.raises(ValueError, match="control character"):
        make_client(api_key=api_key)


class Paths:
    """Answers each call with what it needs, and keeps every path that reached it."""

    def __init__(self) -> None:
        self.paths: list[str] = []
        self.transport = httpx.MockTransport(self._handle)

    def _handle(self, request: httpx.Request) -> httpx.Response:
        self.paths.append(request.url.path)
        if request.url.path.endswith("/batch"):
            return httpx.Response(200, json={"results": {"8.8.8.8": LOOKUP}, "errors": {}})
        if request.url.path.endswith("/list"):
            return httpx.Response(200, json={"databases": []})
        if request.url.path.endswith("oauth-authorization-server"):
            return httpx.Response(
                200,
                json={
                    "issuer": "https://api.example.test",
                    "authorization_endpoint": "https://api.example.test/oauth/authorize",
                    "token_endpoint": "https://api.example.test/oauth/token",
                },
            )
        return httpx.Response(200, json=LOOKUP)


@pytest.mark.parametrize("slashes", [1, 2, 3])
def test_every_trailing_slash_on_the_base_url_is_dropped(
    make_client: ClientFactory, slashes: int
) -> None:
    """httpx dropped one when it joined a path on, and a second reached the API as
    `//8.8.8.8` (5.7.1)."""
    origin = Paths()
    client = make_client(
        transport=origin.transport, cache=False, base_url="https://api.example.test" + "/" * slashes
    )

    client.lookup("8.8.8.8")
    client.my_ip()
    client.lookup_batch(["8.8.8.8"])
    client.database.list()
    client.oauth.metadata()

    assert origin.paths == [
        "/8.8.8.8",
        "/myip",
        "/batch",
        "/api/v1/database/list",
        "/.well-known/oauth-authorization-server",
    ]


DEEP = "[" * 200_000 + "]" * 200_000


@pytest.mark.parametrize("name", ["lookup", "my_ip", "list"])
@pytest.mark.parametrize(
    "body",
    [DEEP, '{"ip": "8.8.8.8", "extra": ' + DEEP + "}", '{"databases": ' + DEEP + "}"],
    ids=["alone", "an extra member", "a catalog"],
)
def test_json_nested_past_pythons_limit_is_its_failure(
    make_client: ClientFactory, name: str, body: str
) -> None:
    path, call = CALLS[name]
    origin = Raw(200, body)
    client = make_client(transport=origin.transport, cache=False, retries=2)

    outcome = outcome_of(lambda: call(client))

    assert isinstance(outcome, VPNDetectionError), f"{name} answered {outcome!r}"
    assert (outcome.kind, outcome.status) == ("server_error", 200), repr(outcome)
    assert origin.paths == [path] * 3


def test_a_latitude_past_a_floats_range_is_its_failure_and_one_entrys_in_a_batch(
    make_client: ClientFactory,
) -> None:
    place = next(c for c in TESTDATA["lookup"] if c["name"] == "free-location-asn")["body"]
    huge = {**place, "ip": "8.8.8.8", "location": {**place["location"], "latitude": 10**400}}
    origin = Raw(200, json.dumps(huge))
    client = make_client(transport=origin.transport, cache=False, retries=0)
    outcome = outcome_of(lambda: client.lookup("8.8.8.8"))
    assert isinstance(outcome, VPNDetectionError) and outcome.kind == "server_error", repr(outcome)

    good = {**place, "ip": "9.9.9.9"}
    batch = Raw(200, json.dumps({"results": {"8.8.8.8": huge, "9.9.9.9": good}}))
    client = make_client(transport=batch.transport, cache=False, retries=0)
    entries = client.lookup_batch(["8.8.8.8", "9.9.9.9"])
    assert isinstance(entries["8.8.8.8"], VPNDetectionError)
    assert entries["9.9.9.9"].ip == "9.9.9.9"


@pytest.mark.parametrize(
    "entry",
    [
        {"status": "403", "error": "refused"},
        {"status": False, "error": "refused"},
        {"status": 401.5, "error": "refused"},
        {"status": 403, "error": None},
        {"status": 403, "error": 1},
        {"status": 403},
    ],
    ids=["text", "boolean", "fraction", "null-message", "numeric-message", "no-message"],
)
def test_a_malformed_batch_error_fails_only_its_address(
    make_client: ClientFactory, entry: dict[str, Any]
) -> None:
    body = {
        "results": {"1.1.1.1": {**LOOKUP, "ip": "1.1.1.1"}},
        "errors": {"8.8.8.8": entry, "9.9.9.9": {"status": 403, "error": "refused"}},
    }
    origin = Raw(200, json.dumps(body))
    client = make_client(transport=origin.transport, cache=False, retries=2)

    answers = client.lookup_batch(["8.8.8.8", "1.1.1.1", "9.9.9.9"])

    assert isinstance(answers["1.1.1.1"], Result)
    refusal = answers["9.9.9.9"]
    assert isinstance(refusal, VPNDetectionError)
    assert (refusal.kind, refusal.status) == ("forbidden", 403)
    failed = answers["8.8.8.8"]
    assert isinstance(failed, VPNDetectionError)
    assert (failed.kind, failed.status) == ("server_error", 200)
    assert origin.paths == ["/batch"]


@pytest.mark.parametrize("member", ["id", "format", "md5", "sha1", "sha256", "sha512"])
@pytest.mark.parametrize("bad", ["missing", "null", "number"])
def test_checksum_fields_are_checked_on_other_success_statuses(
    make_client: ClientFactory, member: str, bad: str
) -> None:
    path, call = CALLS["checksums"]
    checksums: dict[str, Any] = {"md5": "a", "sha1": "b", "sha256": "c", "sha512": "d"}
    body: dict[str, Any] = {"id": "vpn_ip_v1", "format": "mmdb", "checksums": checksums}
    good = Raw(201, json.dumps(body), "application/json")
    assert call(make_client(transport=good.transport)) == checksums
    assert good.paths == [path]

    fields = body if member in body else checksums
    if bad == "missing":
        del fields[member]
    else:
        fields[member] = None if bad == "null" else 42
    broken = Raw(201, json.dumps(body), "application/json")
    client = make_client(transport=broken.transport, retries=1)
    with pytest.raises(VPNDetectionError) as refused:
        call(client)
    assert (refused.value.kind, refused.value.status) == ("server_error", 201)
    assert broken.paths == [path, path]
