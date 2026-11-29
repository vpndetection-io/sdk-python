"""Asserts the shared conformance corpus that every VPNDetection SDK asserts.

The corpus is generated into testdata/ and is identical across languages, so a behavior
that drifts here fails here rather than surfacing as two client libraries quietly
disagreeing about the same address.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import httpx
import pytest
from helpers import TESTDATA, ClientFactory, Stub, as_wire

from vpndetection import DEFAULT_BASE_URL, Result, VPNDetectionError, is_bogon
from vpndetection.middleware import missing_members

# Every member a lookup case's `expect` may compare whole. A key the runner reads nowhere
# fails the case rather than passing it unread.
DETAIL_OBJECTS = (
    "vpn",
    "hosting",
    "dcproxy",
    "pubproxy",
    "carrier",
    "satellite",
    "ssh",
    "smtp",
    "web",
    "dns_resolver",
    "bittorrent",
    "bot",
    "location",
    "asn",
    "company",
    "hostname",
    "abuse",
)
EXPECT_KEYS = {"ip", "isBogon", "present", "absent", "emptyPresent", *DETAIL_OBJECTS}

# The members of an answer whose public type has no absent value, so a corpus `absent` reads
# its empty value there, and the middleware core still knows the wire left it out.
HELD = {"is_vpn"}


def test_is_bogon_matches_the_canonical_ranges() -> None:
    for case in TESTDATA["isBogon"]:
        assert is_bogon(case["ip"]) is case["expect"], f"{case['ip']} ({case['why']})"


# A server listening on :: sees an IPv4 visitor as ::ffff:a.b.c.d, which read whole is
# inside ::ffff:0:0/96: through 5.5.0 each was answered as a bogon with no request made.
def test_an_ipv4_mapped_address_is_the_ipv4_address_it_carries(
    make_client: ClientFactory,
) -> None:
    for case in TESTDATA["ipv4Mapped"]:
        ip, carries, bogon = case["ip"], case["carries"], case["expect"]
        assert is_bogon(ip) is bogon, f"{ip} ({case['why']})"
        routes = {carries: {"body": {"ip": carries, "is_vpn": True}}}

        stub = Stub(routes)
        client = make_client(transport=stub.transport)
        result = client.lookup(ip)
        assert result.is_bogon is bogon, ip
        assert result.ip == carries, ip
        client.lookup(carries)
        assert len(stub.calls) == (0 if bogon else 1), f"{ip}: one request, cached as {carries}"

        # The stub knows only the carried address, so the mapped form alone answers only
        # if the carried one was sent.
        batch_stub = Stub(routes)
        uncached = make_client(transport=batch_stub.transport, cache=False)
        alone = uncached.lookup_batch([ip])
        assert list(alone) == [ip], ip
        answer = alone[ip]
        assert isinstance(answer, Result) and answer.ip == carries, f"{ip}: {answer!r}"
        asked = list(dict.fromkeys([ip, carries]))
        both = uncached.lookup_batch(asked)
        assert list(both) == asked, ip
        assert len(batch_stub.calls) == (0 if bogon else 2), ip


def test_a_bogon_is_answered_locally_in_the_full_max_shape(make_client: ClientFactory) -> None:
    stub = Stub({})
    client = make_client(transport=stub.transport)
    result = client.lookup("10.0.0.1")

    assert result.is_bogon is True
    assert result.ip == "10.0.0.1"
    for flag in TESTDATA["bogonResponse"]["flagsFalse"]:
        assert getattr(result, flag) is False, f"{flag} must be present and false"
    for name in TESTDATA["bogonResponse"]["emptyObjects"]:
        detail = getattr(result, name)
        assert detail is not None and as_wire(detail) == {}, f"{name} must be present and empty"
    for name in ("location", "asn", "company", "abuse", "web", "hostname"):
        expected = TESTDATA["bogonResponse"][name]
        assert served(getattr(result, name)) == expected, f"{name} must carry every key, empty"
    assert stub.calls == [], "a bogon must not reach the network"


def test_lookup_preserves_absent_versus_false_across_every_plan_shape(
    make_client: ClientFactory,
) -> None:
    for case in TESTDATA["lookup"]:
        body = case["body"]
        stub = Stub({body["ip"]: {"status": case["status"], "body": body}})
        client = make_client(transport=stub.transport)
        result = client.lookup(body["ip"])
        expect = case["expect"]
        name = case["name"]
        unread = set(expect) - EXPECT_KEYS
        assert unread == set(), f"{name}: the runner reads no {sorted(unread)}"

        assert result.ip == expect["ip"], name
        assert result.is_bogon is expect["isBogon"], name
        assert result.raw == body, f"{name}: raw must be the wire object"

        for key, value in expect.get("present", {}).items():
            assert getattr(result, key) is value, f"{name}: {key} should be {value}"
        for key in expect.get("absent", []):
            if key in HELD:
                # A plain bool: it reads false, and stays among the members the wire left out.
                assert getattr(result, key) is False, f"{name}: {key} must read false"
                assert key not in result.raw, f"{name}: {key} was on the wire"
                assert missing_members({key: True}, result) == [key], f"{name}: {key} left out"
            else:
                assert getattr(result, key) is None, f"{name}: {key} must be ABSENT, not false"
            if key.startswith("is_"):
                assert result.flagged(key) is False, f"{name}: {key} must coalesce to false"
        for key in expect.get("emptyPresent", []):
            detail = getattr(result, key)
            assert detail is not None and as_wire(detail) == {}, (
                f"{name}: {key} must be present and empty"
            )
        for key in DETAIL_OBJECTS:
            if key in expect:
                got = served(getattr(result, key), result.raw.get(key))
                assert got == expect[key], f"{name}: {key}"


def served(member: Any, wire: Any = None) -> Any:
    """A member of a `Result` in the shape the corpus writes it in: a detail object as its
    wire dict, `web`'s tuple as a list of them, and `hostname` as it is. `wire` is the member
    as the answer carried it, which says what a held member's empty value stands in for."""
    if isinstance(member, tuple):
        return [as_wire(row) for row in member]
    if member is None or isinstance(member, str):
        return member
    return as_wire(member, wire if isinstance(wire, dict) else None)


def test_a_429_is_classified_by_retry_after_not_by_its_status(make_client: ClientFactory) -> None:
    for case in TESTDATA["errors"]:
        stub = Stub(
            {
                "1.1.1.1": {
                    "status": case["status"],
                    "body": case["body"],
                    "headers": case["headers"],
                }
            }
        )
        # No retries, so a retryable error still surfaces rather than looping.
        client = make_client(transport=stub.transport, retries=0)
        name = case["name"]
        expect = case["expect"]

        with pytest.raises(VPNDetectionError) as caught:
            client.lookup("1.1.1.1")

        err = caught.value
        assert err.kind == expect["kind"], name
        assert err.retryable is expect["retryable"], f"{name}: retryable"
        assert err.status == case["status"], f"{name}: status"
        if "message" in expect:
            assert str(err) == expect["message"], f"{name}: message"
        if "retryAfterSeconds" in expect:
            assert err.retry_after_seconds == expect["retryAfterSeconds"], name


def test_batch_dedupes_short_circuits_bogons_and_keys_by_address(
    make_client: ClientFactory,
) -> None:
    case = _batch("dedup-bogon-and-order-free-keying")
    stub = Stub(
        {
            "1.1.1.1": {"body": {"ip": "1.1.1.1", "is_vpn": False}},
            "8.8.8.8": {"body": {"ip": "8.8.8.8", "is_vpn": False}},
        }
    )
    client = make_client(transport=stub.transport)
    got = client.lookup_batch(case["input"])

    assert list(got.keys()) == case["expect"]["keys"]
    assert len(stub.calls) == case["expect"]["httpRequests"]
    for key in case["expect"]["bogonKeys"]:
        assert got[key].is_bogon is True, f"{key} should be a local answer"


def test_one_bad_address_does_not_lose_the_rest_of_the_batch(make_client: ClientFactory) -> None:
    case = _batch("partial-failure-does-not-fail-the-batch")
    stub = Stub({"1.1.1.1": {"body": {"ip": "1.1.1.1", "is_vpn": False}}})
    client = make_client(transport=stub.transport, retries=0)
    got = client.lookup_batch(case["input"])

    assert list(got.keys()) == case["expect"]["keys"]
    for key in case["expect"]["errorKeys"]:
        assert isinstance(got[key], VPNDetectionError), f"{key} should carry its error"
        assert got[key].kind == case["expect"]["errorKinds"][key], key
    assert got["1.1.1.1"].is_vpn is False, "the good address still answered"


def test_a_cache_hit_issues_no_second_request(make_client: ClientFactory) -> None:
    case = _batch("cache-hit-issues-no-second-request")
    stub = Stub({"1.1.1.1": {"body": {"ip": "1.1.1.1", "is_vpn": False}}})
    client = make_client(transport=stub.transport)

    for _ in range(case["repeat"]):
        client.lookup_batch(case["input"])
    assert len(stub.calls) == case["expect"]["httpRequests"]


# The first pins the boundary, the second that nothing caps how many addresses a call takes.
@pytest.mark.parametrize("name", ["chunks-of-one-thousand", "uncapped-input-is-chunked"])
def test_a_large_batch_is_sent_in_chunks_of_a_thousand(
    make_client: ClientFactory, name: str
) -> None:
    case = _batch(name)
    stub = Stub({ip: {"body": {"ip": ip, "is_vpn": False}} for ip in case["input"]})
    client = make_client(transport=stub.transport, cache=False)
    got = client.lookup_batch(case["input"])

    assert len(got) == case["expect"]["keyCount"]
    assert list(got) == case["input"]
    assert stub.calls == [f"POST {DEFAULT_BASE_URL}/batch"] * case["expect"]["httpRequests"]
    for ip in case["input"]:
        answer = got[ip]
        assert isinstance(answer, Result) and answer.ip == ip, f"{ip} should be served for itself"


# A per-entry failure carries no headers, so its 429 can only be a spent allowance, and a
# 500 is the server's; neither is retried per entry, because retries belong to the call and
# the call succeeded.
def test_an_entry_error_is_classified_by_its_status(make_client: ClientFactory) -> None:
    case = _batch("an-entry-error-is-classified-by-its-status")
    stub = Stub(
        {
            "1.1.1.1": {"body": {"ip": "1.1.1.1", "is_vpn": False}},
            "8.8.8.8": {
                "status": 429,
                "body": {"error": "overage cap reached; raise or remove it in Billing"},
            },
            "9.9.9.9": {"status": 500, "body": {"error": "lookup failed"}},
        }
    )
    client = make_client(transport=stub.transport, retries=3)
    got = client.lookup_batch(case["input"])

    assert list(got.keys()) == case["expect"]["keys"]
    for ip, kind in case["expect"]["errorKinds"].items():
        assert isinstance(got[ip], VPNDetectionError), f"{ip} should carry its error"
        assert got[ip].kind == kind, ip
    assert len(stub.calls) == case["expect"]["httpRequests"]


def test_two_clients_never_share_a_cached_answer(make_client: ClientFactory) -> None:
    stub = Stub({"1.1.1.1": {"body": {"ip": "1.1.1.1", "is_vpn": False}}})
    a = make_client(transport=stub.transport, api_key="key-a")
    b = make_client(transport=stub.transport, api_key="key-b")

    a.lookup("1.1.1.1")
    b.lookup("1.1.1.1")
    # Two keys can be on different plans and so entitled to different fields; a shared
    # cache would serve one of them the other's shape.
    assert len(stub.calls) == 2


def test_caching_can_be_turned_off(make_client: ClientFactory) -> None:
    stub = Stub({"1.1.1.1": {"body": {"ip": "1.1.1.1", "is_vpn": False}}})
    client = make_client(transport=stub.transport, cache=False)
    client.lookup("1.1.1.1")
    client.lookup("1.1.1.1")
    assert len(stub.calls) == 2


def _batch(name: str) -> dict[str, Any]:
    return next(case for case in TESTDATA["batch"] if case["name"] == name)


# Each vocabulary case names the call its answer is for. The typed result is written back
# out through the models' own to_dict, so the comparison reads what a caller reads.
VOCABULARY_CALLS: dict[str, tuple[str, Callable[[Any], Any]]] = {
    "myEntitlement": ("/api/v1/entitlement", lambda c: c.my_entitlement().to_dict()),
    "listDatabases": (
        "/api/v1/database/list",
        lambda c: {"databases": [d.to_dict() for d in c.database.list()]},
    ),
    "listDownloads": (
        "/api/v1/database/downloads",
        lambda c: {"downloads": [d.to_dict() for d in c.database.downloads()]},
    ),
}


def _at(value: Any, path: str) -> Any:
    for segment in path.split("."):
        value = value[int(segment)] if isinstance(value, list) else value[segment]
    return value


@pytest.mark.parametrize("case", TESTDATA["vocabulary"]["cases"], ids=lambda c: c["name"])
def test_a_vocabulary_value_no_published_list_holds_comes_back_as_served(
    make_client: ClientFactory, case: dict[str, Any]
) -> None:
    path, call = VOCABULARY_CALLS[case["call"]]
    seen: list[str] = []

    def handle(request: httpx.Request) -> httpx.Response:
        seen.append(request.url.path)
        return httpx.Response(200, json=case["answer"])

    client = make_client(transport=httpx.MockTransport(handle), cache=False, retries=0)
    read = call(client)

    assert seen == [path]
    for member, want in case["expect"].items():
        assert _at(read, member) == want, f"{case['name']}: {member}"


@pytest.mark.parametrize("format", ["parquet", "MMDB", "", 7])
def test_a_request_naming_a_format_outside_the_pinned_list_is_refused_before_the_network(
    make_client: ClientFactory, format: Any
) -> None:
    seen: list[str] = []

    def handle(request: httpx.Request) -> httpx.Response:
        seen.append(request.url.path)
        return httpx.Response(500)

    client = make_client(transport=httpx.MockTransport(handle), retries=0)
    for call in (
        lambda: client.database.checksums("vpn_ip_v1", format),
        lambda: client.database.download_url("vpn_ip_v1", format),
        lambda: client.database.download_bytes("vpn_ip_v1", format),
    ):
        with pytest.raises(ValueError, match="is not a valid DatabaseFormat"):
            call()
    assert seen == []
