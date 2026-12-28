"""Asserts the shared conformance corpus that every VPNDetection SDK asserts.

The corpus is generated into testdata/ and is identical across languages, so a behavior
that drifts here fails here rather than surfacing as two client libraries quietly
disagreeing about the same address.
"""

from __future__ import annotations

import dataclasses
from collections.abc import Callable
from typing import Any
from urllib.parse import quote

import httpx
import pytest
from helpers import TESTDATA, ClientFactory, Stub, as_wire

from vpndetection import DEFAULT_BASE_URL, Result, VPNDetectionError, is_bogon
from vpndetection._core import Cache
from vpndetection.middleware import missing_members

# Every member a lookup case's `expect` may compare whole. A key the runner reads nowhere
# fails the case rather than passing it unread.
DETAIL_OBJECTS = (
    "vpn",
    "hosting",
    "resproxy",
    "dcproxy",
    "mobproxy",
    "ispproxy",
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
# A condition naming each member a basics answer holds absent: the middleware core reports it
# by its path, a plan gap, and never matches it.
HELD_CONDITIONS: dict[str, dict[str, Any]] = {
    "is_vpn": {"is_vpn": True},
    "asn.type": {"asn": {"type": "hosting"}},
}
CAPPED_MESSAGE = "the organization's quota is used up; this answer has the basics"
EXPECT_KEYS = {
    "ip",
    "isBogon",
    "present",
    "absent",
    "emptyPresent",
    "raises",
    "heldAbsent",
    *DETAIL_OBJECTS,
}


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
        expect = case["expect"]
        name = case["name"]
        unread = set(expect) - EXPECT_KEYS
        assert unread == set(), f"{name}: the runner reads no {sorted(unread)}"

        result = answer_of(client, body["ip"], expect.get("raises"), name)
        path = quote(body["ip"], safe="")
        assert stub.calls == [f"GET {DEFAULT_BASE_URL}/{path}"], f"{name}: sent once"

        assert result.ip == expect["ip"], name
        assert result.is_bogon is expect["isBogon"], name
        assert result.raw == body, f"{name}: raw must be the wire object"

        for key, value in expect.get("present", {}).items():
            assert getattr(result, key) is value, f"{name}: {key} should be {value}"
        for key in expect.get("absent", []):
            assert getattr(result, key) is None, f"{name}: {key} must be ABSENT, not false"
            if key.startswith("is_"):
                assert result.flagged(key) is False, f"{name}: {key} must coalesce to false"
        for path in expect.get("heldAbsent", []):
            member = result
            for part in path.split("."):
                assert member is not None, f"{name}: {path}"
                member = getattr(member, part)
            assert member is None, f"{name}: {path} must read absent, never false or empty"
            condition = HELD_CONDITIONS[path]
            assert missing_members(condition, result) == [path], f"{name}: {path} is left out"
        for key in expect.get("emptyPresent", []):
            detail = getattr(result, key)
            assert detail is not None and as_wire(detail) == {}, (
                f"{name}: {key} must be present and empty"
            )
        for key in DETAIL_OBJECTS:
            if key in expect:
                got = served(getattr(result, key))
                assert got == expect[key], f"{name}: {key}"


def answer_of(client: Any, ip: str, raises: dict[str, Any] | None, name: str) -> Result:
    """What a lookup answers: the `Result`, or, for a case that `raises`, the answer its error
    carries as `result`, after the error is held to the case's kind, retryability and status."""
    if raises is None:
        answer: Result = client.lookup(ip)
        return answer
    with pytest.raises(VPNDetectionError) as caught:
        client.lookup(ip)
    err = caught.value
    assert err.kind == raises["kind"], f"{name}: kind"
    assert err.retryable is raises["retryable"], f"{name}: retryable"
    assert err.status == raises["status"], f"{name}: status"
    assert str(err) == CAPPED_MESSAGE, f"{name}: message"
    assert isinstance(err.result, Result), f"{name}: the error carries the answer as `result`"
    return err.result


def served(member: Any) -> Any:
    """A member of a `Result` in the shape the corpus writes it in: a detail object as its
    wire dict, `web`'s tuple as a list of them, and `hostname` as it is."""
    if isinstance(member, tuple):
        return [as_wire(row) for row in member]
    if member is None or isinstance(member, str):
        return member
    return as_wire(member)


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


# A per-entry failure carries no headers, so its 429 can only be a spent quota, and a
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


def test_a_capped_entry_is_that_entrys_error(make_client: ClientFactory) -> None:
    case = _batch("a-capped-entry-is-that-entrys-error")
    expect = case["expect"]
    stub = Stub({ip: {"body": body} for ip, body in case["served"].items()})
    client = make_client(transport=stub.transport)

    got = client.lookup_batch(case["input"])

    assert list(got) == expect["keys"]
    assert len(stub.calls) == expect["httpRequests"], "a capped entry is never retried"
    for key in expect["keys"]:
        entry = got[key]
        if key not in expect["errorKeys"]:
            assert isinstance(entry, Result) and entry.cap_reached is False, key
            continue
        assert isinstance(entry, VPNDetectionError), f"{key}: {entry!r}"
        assert entry.kind == expect["errorKinds"][key], key
        assert entry.retryable is expect["errorRetryable"][key], key
        assert entry.status == expect["errorStatus"][key], key
        assert str(entry) == CAPPED_MESSAGE, key
        assert isinstance(entry.result, Result), f"{key}: the entry's answer is its result"
        assert entry.result.ip == expect["errorResultIp"][key], key
        assert entry.result.cap_reached is True and entry.result.is_vpn is None, key


def test_a_capped_answer_raises_again_from_cache(make_client: ClientFactory) -> None:
    case = _batch("a-capped-answer-raises-again-from-cache")
    expect = case["expect"]
    assert expect["everyCallRaises"] is True
    (ip,) = case["input"]
    routes = {ip: {"body": case["served"][ip]} for ip in case["served"]}

    singles = Stub(routes)
    one_by_one = make_client(transport=singles.transport)
    for call in range(case["repeat"]):
        with pytest.raises(VPNDetectionError) as caught:
            one_by_one.lookup(ip)
        assert caught.value.kind == expect["errorKinds"][ip], f"lookup {call}"
        assert caught.value.result is not None and caught.value.result.ip == ip
    assert len(singles.calls) == expect["httpRequests"], "the second lookup was the cache's"

    batched = Stub(routes)
    in_batches = make_client(transport=batched.transport)
    for call in range(case["repeat"]):
        entry = in_batches.lookup_batch(case["input"])[ip]
        assert isinstance(entry, VPNDetectionError), f"batch {call}: {entry!r}"
        assert entry.kind == expect["errorKinds"][ip]
        assert entry.result is not None and entry.result.cap_reached is True
    assert len(batched.calls) == expect["httpRequests"], "the second batch was the cache's"


def test_a_capped_answer_is_cached_for_at_most_the_corpus_ttl(make_client: ClientFactory) -> None:
    case = _batch("a-capped-answer-raises-again-from-cache")
    (ip,) = case["input"]
    stub = Stub({ip: {"body": case["served"][ip]}})
    client = make_client(transport=stub.transport)
    now = [1000.0]
    cache = Cache(100, 3600.0, timer=lambda: now[0])
    client.client._cache = cache
    limit = case["expect"]["maxTtlSeconds"]

    with pytest.raises(VPNDetectionError):
        client.lookup(ip)
    now[0] += limit - 0.01
    assert cache.get((ip, None)) is not None
    now[0] += 0.02
    assert cache.get((ip, None)) is None, f"held past {limit} s"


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
    found: dict[str, Any] = next(case for case in TESTDATA["batch"] if case["name"] == name)
    return found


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
    if case["call"] == "lookup":
        target = case["target"]
        path = f"/{target}"
        call: Callable[[Any], Any] = lambda c: dataclasses.asdict(c.lookup(target))
    else:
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
