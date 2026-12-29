"""The middleware half of the shared conformance corpus, plus the Python-specific
parts of it.

The corpus is language-neutral JSON and this SDK's `Result` already uses the wire's
own names, so a condition needs no translation here at all - which is itself worth
knowing when a sibling SDK's test file is full of renaming.
"""

from __future__ import annotations

import asyncio
import dataclasses
import decimal
import fractions
import http.server
import json
import logging
import math
import pathlib
import re
import threading
import time
from collections.abc import Callable
from typing import Any, Self

import httpx
import pytest
from helpers import Stall, Stub

from vpndetection import AsyncVPNDetection, VPNDetection, VPNDetectionError
from vpndetection.middleware import (
    AsyncCore,
    Core,
    Guard,
    Lookup,
    Options,
    RequestView,
    Selectors,
    bind_selectors,
    matches,
    missing_members,
)
from vpndetection.models import Result, to_result

CORPUS = json.loads((pathlib.Path(__file__).parent.parent / "testdata/testdata.json").read_text())
MIDDLEWARE = CORPUS["middleware"]
PUBLIC_IP = "45.83.91.1"


def _result_for(case: dict[str, Any]) -> Result:
    if "bogon" in case:
        # Answered locally, so this needs no transport and pins the synthesized shape
        # rather than a fixture's idea of it.
        return VPNDetection().lookup(case["bogon"])
    return to_result(case["body"])


@pytest.mark.parametrize("case", MIDDLEWARE["conditions"], ids=lambda c: c["name"])
def test_corpus_conditions(case: dict[str, Any]) -> None:
    result = _result_for(case)
    assert matches(case["condition"], result) is case["expect"]["blocked"], case["why"]
    assert sorted(missing_members(case["condition"], result)) == sorted(
        case["expect"]["missing"]
    ), case["why"]


@pytest.mark.parametrize("case", MIDDLEWARE["invalidConditions"], ids=lambda c: c["name"])
def test_corpus_refuses_a_condition_that_constrains_nothing(case: dict[str, Any]) -> None:
    with pytest.raises(ValueError, match="constrains nothing"):
        Core(Options(block_condition=case["condition"]), lambda _: PUBLIC_IP)


@pytest.mark.parametrize("condition", [[], ()], ids=["a list", "a tuple"])
def test_an_empty_list_of_conditions_is_refused_where_the_middleware_is_built(
    condition: Any,
) -> None:
    """`[]` built and blocked nothing, while `[[]]`, `{}` and `[{}]` were refused; `()` was
    refused for blocking every request, which it does not. `None`, no condition, stays valid."""
    builds: list[Callable[[], object]] = [
        lambda: Core(Options(block_condition=condition), lambda _: PUBLIC_IP),
        lambda: AsyncCore(Options(block_condition=condition), lambda _: PUBLIC_IP),
        lambda: Guard(condition),
    ]
    for build in builds:
        with pytest.raises(ValueError, match="blocks nothing") as caught:
            build()
        assert "block_condition" in str(caught.value) and "None" in str(caught.value)
        assert "block every request" not in str(caught.value)

    assert Core(Options(block_condition=None), lambda _: PUBLIC_IP).blocking is False


def test_a_tuple_of_conditions_reads_as_any_of_like_a_list() -> None:
    """A tuple built and then raised AttributeError on every request it judged."""
    for served, blocked in ((True, True), (False, False)):
        core = _core(
            client=_serving({"ip": PUBLIC_IP, "is_vpn": served}),
            block_condition=({"is_tor": True}, {"is_vpn": True}),
        )
        lookup = core.evaluate(Req())
        assert lookup is not None and lookup.blocked is blocked, served
        assert lookup.result is not None and lookup.result.is_vpn is served


@pytest.mark.parametrize(
    "condition",
    ["is_vpn", ["is_vpn"], [{"is_vpn": True}, "is_tor"], ({"is_vpn": True}, 1), 7],
    ids=["a str", "a list of str", "a list with a str", "a tuple with an int", "an int"],
)
def test_a_condition_that_is_no_mapping_is_refused_where_the_middleware_is_built(
    condition: Any,
) -> None:
    """Each built and then raised AttributeError on every request it judged."""
    builds: list[Callable[[], object]] = [
        lambda: Core(Options(block_condition=condition), lambda _: PUBLIC_IP),
        lambda: AsyncCore(Options(block_condition=condition), lambda _: PUBLIC_IP),
        lambda: Guard(condition),
    ]
    for build in builds:
        with pytest.raises(TypeError, match="mapping of members"):
            build()


def _bounded(limit: Any, side: str = "gte") -> dict[str, Any]:
    return {"asn": {"asn": {side: limit}}}


# A condition, and what its refusal says.
UNUSABLE_TERMS: dict[str, tuple[Any, str]] = {
    **{
        f"{side} NaN": (_bounded(math.nan, side), f"asn.asn.{side} must be a number, not NaN")
        for side in ("gte", "gt", "lte", "lt")
    },
    "a Decimal NaN limit": (_bounded(decimal.Decimal("NaN")), "gte must be a number, not NaN"),
    "a NaN beside a number": (
        {"asn": {"asn": {"gte": 1, "lt": math.nan}}},
        "asn.asn.lt must be a number, not NaN",
    ),
    "a numeral limit": (_bounded("5"), "asn.asn.gte must be a number, not str"),
    "a list limit": (_bounded([1], "lte"), "asn.asn.lte must be a number, not list"),
    "a dict limit": (_bounded({}), "asn.asn.gte must be a number, not dict"),
    "a bool limit": (_bounded(True, "gt"), "asn.asn.gt must be a number, not bool"),
    "an object limit": (_bounded(object(), "lt"), "asn.asn.lt must be a number, not object"),
    "a bound with no limit": (_bounded(None), "asn.asn is a bound with no limit"),
    "only unset limits, beside a term": (
        {"is_resproxy": True, "resproxy": {"hits": {"gte": None, "lt": None}}},
        "resproxy.hits is a bound with no limit",
    ),
    "a NaN limit among any-of bounds": (
        {"asn": {"asn": [{"lt": 5}, {"gte": math.nan}]}},
        "asn.asn.gte must be a number, not NaN",
    ),
    "a NaN limit in the second of a list of conditions": (
        [{"is_vpn": True}, _bounded(math.nan)],
        "asn.asn.gte must be a number, not NaN",
    ),
    "a NaN term": ({"asn": {"asn": math.nan}}, "asn.asn is NaN"),
    "a NaN term among any-of": ({"asn": {"asn": [3, math.nan]}}, "asn.asn is NaN"),
}


@pytest.mark.parametrize("condition,refusal", UNUSABLE_TERMS.values(), ids=list(UNUSABLE_TERMS))
def test_a_term_no_answer_can_be_compared_with_is_refused_where_the_middleware_is_built(
    condition: Any, refusal: str
) -> None:
    builds: list[Callable[[], object]] = [
        lambda: Core(Options(block_condition=condition), lambda _: PUBLIC_IP),
        lambda: AsyncCore(Options(block_condition=condition), lambda _: PUBLIC_IP),
        lambda: Guard(condition),
    ]
    for build in builds:
        with pytest.raises(ValueError, match=re.escape(refusal)):
            build()


def test_a_bound_with_real_limits_still_builds_and_blocks_by_the_answer() -> None:
    asn = {"asn": 9009, "name": "M247", "domain": "m247global.com", "prefix": "146.70.116.0/24"}
    body = {"ip": PUBLIC_IP, "asn": {**asn, "country": "US", "rpki_status": "valid"}}

    def blocked(want: Any) -> bool:
        core = _core(client=_serving(body), block_condition={"asn": {"asn": want}})
        lookup = core.evaluate(Req())
        assert lookup is not None and lookup.result is not None
        return lookup.blocked

    for held in (
        {"gte": 9009},
        {"gte": 1.5, "lt": 10000},
        {"gte": None, "lte": 9009},
        {"lt": math.inf},
        {"gte": decimal.Decimal(9009)},
        {"gte": fractions.Fraction(9009)},
    ):
        assert blocked(held) is True, held
    for failed in (
        {"gt": 9009},
        {"gte": None, "lt": 9009},
        {"gte": math.inf},
        [{"gte": 9010}, {"gt": None, "lt": 9009}],
    ):
        assert blocked(failed) is False, failed
    # Asked outright, with no middleware to refuse it, a bound with no limit matches nothing.
    assert matches({"asn": {"asn": {"gte": None}}}, to_result(body)) is False


class Req:
    """The least a framework can offer, so the core is exercised without one."""

    def __init__(self, headers: dict[str, str] | None = None, ip: str = PUBLIC_IP) -> None:
        self.headers = {name.lower(): value for name, value in (headers or {}).items()}
        self.ip = ip


SELECTORS: Selectors[Req] = bind_selectors(
    lambda request: RequestView(
        header=lambda name: request.headers.get(name.lower()),
        framework_ip=lambda: request.ip,
    )
)


def _core(**options: Any) -> Core[Req]:
    return Core(Options(**options), SELECTORS.default)


def _serving(body: dict[str, Any], *, status: int = 200) -> VPNDetection:
    stub = Stub({body.get("ip", PUBLIC_IP): {"body": body, "status": status}})
    return VPNDetection(cache=False, retries=0, transport=stub.transport)


def test_enriches_without_blocking_when_no_condition_is_configured() -> None:
    core = _core(client=_serving({"ip": PUBLIC_IP, "is_vpn": True}))
    lookup = core.evaluate(Req())
    assert lookup is not None
    assert lookup.blocked is False
    assert lookup.result is not None and lookup.result.is_vpn is True
    assert lookup.ip == PUBLIC_IP


BOT = {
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
}


@pytest.mark.parametrize("condition", [{"is_bot": True}, {"bot": {"verified": True}}])
def test_a_condition_on_a_bot_blocks_a_served_bot_and_passes_the_rest(
    condition: dict[str, Any],
) -> None:
    for is_bot, bot in ((True, BOT), (False, {})):
        body = {"ip": PUBLIC_IP, "is_vpn": False, "is_bot": is_bot, "bot": bot}
        lookup = _core(client=_serving(body), block_condition=condition).evaluate(Req())
        assert lookup is not None and lookup.error is None, lookup
        assert lookup.result is not None and lookup.result.is_bot is is_bot
        assert lookup.blocked is is_bot, f"{condition} against is_bot {is_bot}"


def test_a_condition_inside_a_member_held_as_a_list_matches_any_element() -> None:
    body = {"ip": PUBLIC_IP, "is_vpn": False, "is_bot": True, "bot": BOT}
    for condition, blocked in (
        ({"bot": {"agents": "googlebot"}}, True),
        ({"bot": {"agents": ["Bingbot", "Googlebot"]}}, True),
        ({"bot": {"categories": "search_engine"}}, True),
        ({"bot": {"agents": "Bingbot"}}, False),
        ({"bot": {"agents": ["Bingbot", "DuckDuckBot"]}}, False),
    ):
        lookup = _core(client=_serving(body), block_condition=condition).evaluate(Req())
        assert lookup is not None and lookup.result is not None
        assert lookup.blocked is blocked, condition


def test_skip_claims_the_request() -> None:
    core = _core(client=_serving({"ip": PUBLIC_IP, "is_vpn": True}), skip=lambda _: True)
    assert core.evaluate(Req()) is None


def test_fails_open_on_a_lookup_error_and_closed_only_when_asked() -> None:
    failing = _serving({"ip": PUBLIC_IP, "error": "boom"}, status=500)
    opened = _core(client=failing, block_condition={"is_vpn": True})
    lookup = opened.evaluate(Req())
    assert lookup is not None
    assert lookup.blocked is False
    assert isinstance(lookup.error, VPNDetectionError)
    assert lookup.result is None

    closed = _core(client=failing, block_condition={"is_vpn": True}, fail_closed=True)
    shut = closed.evaluate(Req())
    assert shut is not None and shut.blocked is True


def test_a_private_client_address_warns_once_and_never_reaches_the_network() -> None:
    warnings: list[str] = []
    core = _core(
        client=_serving({"ip": "10.0.0.7", "is_vpn": True}),
        block_condition={"is_vpn": True},
        on_warn=warnings.append,
    )
    for _ in range(2):
        lookup = core.evaluate(Req(ip="10.0.0.7"))
        assert lookup is not None
        assert lookup.blocked is False
        assert lookup.result is not None and lookup.result.is_bogon is True
    assert len(warnings) == 1, "a per-request warning is an outage of its own"
    assert "not a public address" in warnings[0]


def test_non_public_client_addresses_are_warned_of_once_however_many_there_are() -> None:
    case = MIDDLEWARE["bogonWarning"]
    stub = Stub({PUBLIC_IP: {"body": {"ip": PUBLIC_IP, "is_vpn": True}}})
    warnings: list[str] = []
    core: Core[Req] = Core(
        Options(
            client=VPNDetection(transport=stub.transport),
            block_condition={"is_hosting": True},
            on_warn=warnings.append,
        ),
        SELECTORS.header("X-Client-IP"),
    )

    for ip in case["ips"]:
        lookup = core.evaluate(Req({"X-Client-IP": ip}))
        assert lookup is not None and lookup.result is not None, ip
        assert (lookup.ip, lookup.result.is_bogon) == (ip, True)
    assert len(warnings) == case["warnings"], warnings
    assert case["ips"][0] in warnings[0] and "not a public address" in warnings[0]
    assert stub.calls == []

    # A warning of another kind is not the one already said.
    assert core.evaluate(Req({"X-Client-IP": PUBLIC_IP})) is not None
    assert len(warnings) == case["warnings"] + 1
    assert "is_hosting" in warnings[-1]


# A zone is any text at all after the %, so a visitor writing the header the selector reads could
# put their own words, escape codes included, in a log line.
def test_the_non_public_warning_names_the_address_without_its_zone(
    caplog: pytest.LogCaptureFixture,
) -> None:
    zoned = "fe80::1%\x1b[2J forged log text"
    core: Core[Req] = Core(
        Options(client=VPNDetection(transport=Stub({}).transport)),
        SELECTORS.header("X-Client-IP"),
    )

    with caplog.at_level(logging.WARNING, logger="vpndetection"):
        lookup = core.evaluate(Req({"X-Client-IP": zoned}))

    assert lookup is not None and lookup.result is not None and lookup.result.is_bogon
    assert lookup.ip == zoned and lookup.result.ip == zoned, "the request keeps the text"
    [line] = [record.getMessage() for record in caplog.records]
    assert "as fe80::1, which is not a public address" in line
    assert "%" not in line and "\x1b" not in line and "forged" not in line


def test_the_spent_quota_log_names_a_zoned_address_without_its_zone(
    caplog: pytest.LogCaptureFixture,
) -> None:
    zoned = "2606:4700:4700::1111%\x1b[2J forged log text"
    spent = httpx.MockTransport(lambda _: httpx.Response(429, json={"error": "spent"}))
    core: Core[Req] = Core(
        Options(client=VPNDetection(transport=spent)), SELECTORS.header("X-Client-IP")
    )

    with caplog.at_level(logging.ERROR, logger="vpndetection"):
        lookup = core.evaluate(Req({"X-Client-IP": zoned}))

    assert lookup is not None and isinstance(lookup.error, VPNDetectionError)
    assert lookup.error.kind == "quota_exceeded" and lookup.ip == zoned
    [line] = [record.getMessage() for record in caplog.records]
    assert "the lookup for 2606:4700:4700::1111 failed" in line
    assert "%" not in line and "\x1b" not in line and "forged" not in line


# The text a selector named is sent only when it is an address, so a visitor's words reach
# neither the API nor the log.
@pytest.mark.parametrize(
    "written", ["myip", "\x1b[2J forged log text", "45.83.91.1%\x1b[2J forged log text"]
)
def test_text_that_is_no_address_is_neither_sent_nor_logged(
    written: str, caplog: pytest.LogCaptureFixture
) -> None:
    sent: list[str] = []

    def serve(request: httpx.Request) -> httpx.Response:
        sent.append(request.url.path)
        return httpx.Response(429, json={"error": "spent"})

    client = VPNDetection(transport=httpx.MockTransport(serve))
    core: Core[Req] = Core(Options(client=client), lambda r: r.ip)

    with caplog.at_level(logging.DEBUG, logger="vpndetection"):
        lookup = core.evaluate(Req(ip=written))

    assert lookup is not None and lookup.ip == written, "the request keeps the text"
    assert isinstance(lookup.error, VPNDetectionError) and lookup.error.kind == "bad_request"
    assert not lookup.blocked, "it fails open"
    assert sent == [] and caplog.records == []


def test_a_missing_member_warns_once_or_raises_on_request() -> None:
    free = _serving({"ip": PUBLIC_IP, "is_vpn": True})
    warnings: list[str] = []
    warned = _core(client=free, block_condition={"is_hosting": True}, on_warn=warnings.append)
    assert warned.evaluate(Req()) is not None
    warned.evaluate(Req())
    assert len(warnings) == 1
    assert "is_hosting" in warnings[0]

    strict = _core(client=free, block_condition={"is_hosting": True}, on_missing_field="raise")
    with pytest.raises(ValueError, match="does not include"):
        strict.evaluate(Req())

    def fail(_: str) -> None:
        raise AssertionError("ignore must not warn")

    quiet = _core(
        client=free,
        block_condition={"is_hosting": True},
        on_missing_field="ignore",
        on_warn=fail,
    )
    assert quiet.evaluate(Req()) is not None


# A basics answer carries the AS without its `type`, which the type reads as `None`. A condition
# on it never matches and is reported by its path, and the empty string is never taken for a
# value.
ASN_ANSWER = {
    "asn": 9009,
    "name": "M247 Europe SRL",
    "domain": "m247global.com",
    "prefix": "146.70.116.0/24",
    "country": "US",
    "rpki_status": "valid",
}
FREE_BODY = {"ip": PUBLIC_IP, "is_vpn": True, "asn": ASN_ANSWER}
PAID_BODY = {"ip": PUBLIC_IP, "is_vpn": True, "asn": {**ASN_ANSWER, "type": "hosting"}}


@pytest.mark.parametrize(
    "condition",
    [
        {"asn": {"type": "hosting"}},
        {"asn": {"type": ["hosting", ""]}},
        {"asn": {"type": ""}},
        [{"is_hosting": True}, {"asn": {"type": "hosting"}}],
    ],
    ids=["a value", "any-of with the empty one", "the empty one", "one of two"],
)
def test_a_condition_on_the_asn_type_never_matches_an_answer_that_lacks_it(
    condition: Any,
) -> None:
    warnings: list[str] = []
    core = _core(client=_serving(FREE_BODY), block_condition=condition, on_warn=warnings.append)

    lookup = core.evaluate(Req())

    assert lookup is not None and lookup.error is None
    assert lookup.result is not None and lookup.result.asn is not None
    assert lookup.result.asn.name == "M247 Europe SRL", "the answer is attached, read"
    assert lookup.blocked is False
    assert len(warnings) == 1
    named = warnings[0].removeprefix("block_condition names ").split(" which ")[0]
    assert named.rstrip(", ").split(", ")[-1] == "asn.type", "reported by its path, not as `asn`"
    assert "asn" not in named.replace("asn.type", "").split(", ")


def test_the_same_condition_blocks_an_answer_that_carries_the_type() -> None:
    warnings: list[str] = []
    for condition, blocked in (
        ({"asn": {"type": "hosting"}}, True),
        ({"asn": {"type": ["isp", "hosting"]}}, True),
        ({"asn": {"type": "isp"}}, False),
    ):
        core = _core(client=_serving(PAID_BODY), block_condition=condition, on_warn=warnings.append)
        lookup = core.evaluate(Req())
        assert lookup is not None and lookup.result is not None
        assert lookup.result.asn is not None and lookup.result.asn.type == "hosting"
        assert lookup.blocked is blocked, condition
    assert warnings == [], "a served type is no plan gap"


def test_a_condition_on_the_asn_type_raises_on_request_and_can_be_silenced() -> None:
    strict = _core(
        client=_serving(FREE_BODY),
        block_condition={"asn": {"type": "hosting"}},
        on_missing_field="raise",
    )
    with pytest.raises(ValueError, match="asn.type"):
        strict.evaluate(Req())

    def fail(_: str) -> None:
        raise AssertionError("ignore must not warn")

    quiet = _core(
        client=_serving(FREE_BODY),
        block_condition={"asn": {"type": "hosting"}},
        on_missing_field="ignore",
        on_warn=fail,
    )
    lookup = quiet.evaluate(Req())
    assert lookup is not None and lookup.blocked is False


def test_a_cached_answer_still_knows_the_asn_type_was_left_out() -> None:
    stub = Stub({PUBLIC_IP: {"body": FREE_BODY}})
    client = VPNDetection(retries=0, transport=stub.transport)
    warnings: list[str] = []
    core = _core(client=client, block_condition={"asn": {"type": ""}}, on_warn=warnings.append)

    first = core.evaluate(Req())
    second = core.evaluate(Req())

    assert len(stub.calls) == 1, "the second lookup was the cache's"
    for lookup in (first, second):
        assert lookup is not None and lookup.blocked is False
    assert len(warnings) == 1, "warned once, as for any member the plan lacks"
    assert "asn.type" in warnings[0]


def test_the_async_core_reads_the_asn_type_as_left_out_too() -> None:
    async def evaluate() -> tuple[Lookup | None, list[str]]:
        warnings: list[str] = []
        stub = Stub({PUBLIC_IP: {"body": FREE_BODY}})
        async with AsyncVPNDetection(cache=False, retries=0, transport=stub.transport) as client:
            core: AsyncCore[Req] = AsyncCore(
                Options(
                    client=client,
                    block_condition={"asn": {"type": ""}},
                    on_warn=warnings.append,
                ),
                SELECTORS.default,
            )
            return await core.evaluate(Req()), warnings

    lookup, warnings = asyncio.run(evaluate())

    assert lookup is not None and lookup.blocked is False
    assert lookup.result is not None and lookup.result.asn is not None
    assert len(warnings) == 1 and warnings[0].startswith("block_condition names asn.type,")


def test_a_type_built_by_hand_is_a_value_whatever_the_answer_it_replaces_carried() -> None:
    """A type is a value when it is one, and absent only as `None`, the answer's or a hand's."""
    result = to_result(FREE_BODY)
    assert result.asn is not None
    assert missing_members({"asn": {"type": "hosting"}}, result) == ["asn.type"]
    assert matches({"asn": {"type": "hosting"}}, result) is False

    built = dataclasses.replace(result, asn=dataclasses.replace(result.asn, type="hosting"))
    assert missing_members({"asn": {"type": "hosting"}}, built) == []
    assert matches({"asn": {"type": "hosting"}}, built) is True

    bare = Result(ip=PUBLIC_IP, is_vpn=True, asn=result.asn)
    assert missing_members({"asn": {"type": "hosting"}}, bare) == ["asn.type"], "None is absence"

    served_empty = dataclasses.replace(result, asn=dataclasses.replace(result.asn, type=""))
    assert missing_members({"asn": {"type": "hosting"}}, served_empty) == [], "a served empty one"


# The basics have no `is_vpn`, which the type reads as `None`. A condition on it never matches
# and is a plan gap, never a false, and a cached answer says so too. (An answer with
# `cap_reached` true raises, and never reaches a condition.)
BASICS_BODY = {"ip": PUBLIC_IP, "is_relay": False, "is_tor": False}


@pytest.mark.parametrize(
    "condition",
    [
        {"is_vpn": True},
        [{"is_hosting": True}, {"is_vpn": True}],
        {"is_vpn": True, "is_tor": False},
    ],
    ids=["the verdict", "one of two", "with a term the answer carries"],
)
def test_a_condition_on_is_vpn_never_matches_an_answer_that_lacks_it(condition: Any) -> None:
    warnings: list[str] = []
    core = _core(client=_serving(BASICS_BODY), block_condition=condition, on_warn=warnings.append)

    lookup = core.evaluate(Req())

    assert lookup is not None and lookup.error is None
    assert lookup.result is not None and lookup.result.is_relay is False, "the answer is read"
    assert lookup.result.is_vpn is None
    assert lookup.blocked is False
    assert len(warnings) == 1 and "is_vpn" in warnings[0], warnings


def test_a_condition_on_is_vpn_blocks_an_answer_that_carries_it() -> None:
    warnings: list[str] = []
    for served, blocked in ((True, True), (False, False)):
        core = _core(
            client=_serving({"ip": PUBLIC_IP, "is_vpn": served}),
            block_condition={"is_vpn": True},
            on_warn=warnings.append,
        )
        lookup = core.evaluate(Req())
        assert lookup is not None and lookup.blocked is blocked, served
    assert warnings == [], "a served is_vpn is no plan gap"


def test_a_condition_on_is_vpn_raises_on_request_and_can_be_silenced() -> None:
    strict = _core(
        client=_serving(BASICS_BODY), block_condition={"is_vpn": True}, on_missing_field="raise"
    )
    with pytest.raises(ValueError, match="is_vpn"):
        strict.evaluate(Req())

    def fail(_: str) -> None:
        raise AssertionError("ignore must not warn")

    quiet = _core(
        client=_serving(BASICS_BODY),
        block_condition={"is_vpn": True},
        on_missing_field="ignore",
        on_warn=fail,
    )
    lookup = quiet.evaluate(Req())
    assert lookup is not None and lookup.blocked is False


def test_a_cached_answer_still_knows_is_vpn_was_left_out() -> None:
    stub = Stub({PUBLIC_IP: {"body": BASICS_BODY}})
    client = VPNDetection(retries=0, transport=stub.transport)
    warnings: list[str] = []
    core = _core(client=client, block_condition={"is_vpn": True}, on_warn=warnings.append)

    first = core.evaluate(Req())
    second = core.evaluate(Req())

    assert len(stub.calls) == 1, "the second lookup was the cache's"
    for lookup in (first, second):
        assert lookup is not None and lookup.blocked is False
    assert len(warnings) == 1, "warned once, as for any member the plan lacks"
    assert "is_vpn" in warnings[0]


def test_the_async_core_reads_is_vpn_as_left_out_too() -> None:
    async def evaluate() -> tuple[Lookup | None, list[str]]:
        warnings: list[str] = []
        stub = Stub({PUBLIC_IP: {"body": BASICS_BODY}})
        async with AsyncVPNDetection(cache=False, retries=0, transport=stub.transport) as client:
            core: AsyncCore[Req] = AsyncCore(
                Options(
                    client=client,
                    block_condition={"is_vpn": True},
                    on_warn=warnings.append,
                ),
                SELECTORS.default,
            )
            return await core.evaluate(Req()), warnings

    lookup, warnings = asyncio.run(evaluate())

    assert lookup is not None and lookup.blocked is False
    assert lookup.result is not None and lookup.result.is_vpn is None
    assert len(warnings) == 1 and warnings[0].startswith("block_condition names is_vpn")


def test_an_is_vpn_built_by_hand_is_a_value_whatever_the_answer_it_replaces_carried() -> None:
    result = to_result(BASICS_BODY)
    assert missing_members({"is_vpn": True}, result) == ["is_vpn"]
    assert matches({"is_vpn": True}, result) is False

    built = dataclasses.replace(result, is_vpn=True)
    assert missing_members({"is_vpn": True}, built) == []
    assert matches({"is_vpn": True}, built) is True

    bare = Result(ip=PUBLIC_IP, is_vpn=False)
    assert missing_members({"is_vpn": True}, bare) == []


def test_selectors_read_what_they_say_they_read() -> None:
    request = Req({"X-Forwarded-For": "203.0.113.9, 70.41.3.18, 150.172.238.178"}, ip="10.0.0.1")
    assert SELECTORS.default(request) == "10.0.0.1"
    assert SELECTORS.xff()(request) == "203.0.113.9"
    assert SELECTORS.xff(1)(request) == "150.172.238.178"
    assert SELECTORS.xff(2)(request) == "70.41.3.18"
    assert SELECTORS.header("CF-Connecting-IP")(request) == "10.0.0.1"

    cloudflared = Req({"CF-Connecting-IP": "198.51.100.4"}, ip="10.0.0.1")
    assert SELECTORS.header("CF-Connecting-IP")(cloudflared) == "198.51.100.4"
    assert SELECTORS.xff()(Req({}, ip="10.0.0.1")) == "10.0.0.1"


def test_an_unresolvable_address_warns_and_does_not_block() -> None:
    warnings: list[str] = []
    core: Core[Req] = Core(
        Options(api_key="k_1", block_condition={"is_vpn": True}, on_warn=warnings.append),
        lambda _: None,
    )
    lookup = core.evaluate(Req())
    assert lookup is not None
    assert lookup.blocked is False
    assert isinstance(lookup.error, VPNDetectionError)
    assert "could not resolve a client address" in warnings[0]


def test_an_injected_client_is_used_rather_than_a_second_one_built() -> None:
    shared = VPNDetection(
        transport=Stub({PUBLIC_IP: {"body": {"ip": PUBLIC_IP, "is_vpn": True}}}).transport
    )
    core = _core(client=shared)
    assert core.evaluate(Req()) is not None
    # The second call must come from the shared cache, which is only observable
    # because it is the SAME client the caller still holds.
    assert shared.lookup(PUBLIC_IP).is_vpn is True


class _KeyServer:
    """A local API that answers every lookup and records the Authorization each one carried."""

    def __init__(self) -> None:
        self.authorizations: list[str | None] = []
        recorded = self.authorizations

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                recorded.append(self.headers.get("Authorization"))
                body = json.dumps({"ip": PUBLIC_IP, "is_vpn": True}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *_: Any) -> None:
                pass

        self._server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self._server.server_address[1]}"

    def __enter__(self) -> Self:
        threading.Thread(target=self._server.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *_: object) -> None:
        self._server.shutdown()
        self._server.server_close()


@pytest.mark.parametrize("flavor", ["sync", "async"])
def test_a_core_built_from_a_key_sends_that_key(flavor: str) -> None:
    """Every other middleware test hands the core a client, so a core that built its own
    without the key it was given passed them all."""
    with _KeyServer() as server:
        options: Options[Req] = Options(api_key="k_middleware", base_url=server.url)
        if flavor == "sync":
            lookup = Core(options, SELECTORS.default).evaluate(Req())
        else:

            async def evaluate() -> Lookup | None:
                return await AsyncCore(options, SELECTORS.default).evaluate(Req())

            lookup = asyncio.run(evaluate())

    assert lookup is not None and lookup.error is None, lookup
    assert lookup.result is not None and lookup.result.is_vpn is True
    assert server.authorizations == ["Bearer k_middleware"]


def test_the_timeout_bounds_a_lookup_through_a_client_passed_in() -> None:
    with Stall() as stall, VPNDetection(base_url=stall.url, timeout=5.0, retries=0) as client:
        core = _core(client=client, timeout=0.2)
        started = time.monotonic()
        lookup = core.evaluate(Req())
        elapsed = time.monotonic() - started

    assert lookup is not None and lookup.blocked is False
    assert isinstance(lookup.error, VPNDetectionError) and lookup.error.kind == "network"
    assert elapsed < 2.5, f"the lookup held the request for {elapsed:.2f}s"


def test_the_timeout_bounds_a_lookup_through_an_async_client_passed_in() -> None:
    async def evaluate(url: str) -> Lookup | None:
        async with AsyncVPNDetection(base_url=url, timeout=5.0, retries=0) as client:
            core: AsyncCore[Req] = AsyncCore(Options(client=client, timeout=0.2), SELECTORS.default)
            return await core.evaluate(Req())

    with Stall() as stall:
        started = time.monotonic()
        lookup = asyncio.run(evaluate(stall.url))
        elapsed = time.monotonic() - started

    assert lookup is not None and lookup.blocked is False
    assert isinstance(lookup.error, VPNDetectionError) and lookup.error.kind == "network"
    assert elapsed < 2.5, f"the lookup held the request for {elapsed:.2f}s"


def _through_a_client(flavor: str, client: dict[str, Any], **options: Any) -> Lookup:
    """One request through a middleware handed a client built from `client`."""

    async def evaluate() -> Lookup | None:
        async with AsyncVPNDetection(**client) as built:
            core: AsyncCore[Req] = AsyncCore(Options(client=built, **options), SELECTORS.default)
            return await core.evaluate(Req())

    if flavor == "sync":
        with VPNDetection(**client) as built:
            lookup = _core(client=built, **options).evaluate(Req())
    else:
        lookup = asyncio.run(evaluate())
    assert lookup is not None
    return lookup


# None is unset, so it is the middleware's default. Handed to the lookup it was the client's own.
@pytest.mark.parametrize("flavor", ["sync", "async"])
def test_a_timeout_of_none_is_the_middlewares_never_the_clients(flavor: str) -> None:
    with Stall() as stall:
        client = {"base_url": stall.url, "timeout": 4.0, "retries": 0}
        lookup = _through_a_client(flavor, client, timeout=None)

    assert isinstance(lookup.error, VPNDetectionError) and lookup.error.kind == "network"
    assert "within 2.5 seconds" in str(lookup.error)


@pytest.mark.parametrize("flavor", ["sync", "async"])
def test_retries_of_none_are_the_middlewares_never_the_clients(flavor: str) -> None:
    sent: list[httpx.Request] = []

    def down(request: httpx.Request) -> httpx.Response:
        sent.append(request)
        return httpx.Response(503, json={"error": "down"})

    client = {"transport": httpx.MockTransport(down), "retries": 2}
    lookup = _through_a_client(flavor, client, retries=None)

    assert isinstance(lookup.error, VPNDetectionError) and lookup.error.kind == "server_error"
    assert len(sent) == 1


def test_an_async_client_is_refused_by_the_sync_core() -> None:
    with pytest.raises(TypeError, match="use AsyncCore"):
        Core(Options(client=AsyncVPNDetection()), SELECTORS.default)


@pytest.mark.parametrize("timeout", [0, -1, float("nan"), float("inf"), "30", True])
def test_a_timeout_no_lookup_can_meet_is_refused_when_the_middleware_is_built(
    timeout: Any,
) -> None:
    """Otherwise every lookup fails, and the middleware fails open on every request."""
    with pytest.raises(ValueError, match="timeout"):
        Core(Options(timeout=timeout), SELECTORS.default)
    with pytest.raises(ValueError, match="timeout"):
        AsyncCore(Options(timeout=timeout), SELECTORS.default)


@pytest.mark.parametrize("retries", [-1, 1.5, float("nan"), float("-inf"), "2", True])
def test_a_retry_count_no_lookup_can_use_is_refused_when_the_middleware_is_built(
    retries: Any,
) -> None:
    """Otherwise every lookup raises it, and the middleware fails open on every request, or
    refuses every visitor under `fail_closed`."""
    with pytest.raises(ValueError, match="retries"):
        Core(Options(retries=retries), SELECTORS.default)
    with pytest.raises(ValueError, match="retries"):
        AsyncCore(Options(retries=retries), SELECTORS.default)
    with pytest.raises(ValueError, match="retries"):
        Core(Options(client=VPNDetection(), retries=retries, fail_closed=True), SELECTORS.default)
    with pytest.raises(ValueError, match="retries"):
        AsyncCore(Options(client=AsyncVPNDetection(), retries=retries), SELECTORS.default)


@pytest.mark.parametrize("retries", [0, 2, 2.0, math.inf])
def test_a_whole_retry_count_or_infinity_builds_the_middleware(retries: float) -> None:
    Core(Options(retries=retries), SELECTORS.default)
    AsyncCore(Options(retries=retries), SELECTORS.default)


# A per-view check judges the answer the middleware attached, so it must reach the
# same verdict and the same plan-gap warning as the middleware's own condition, without
# a request of its own.
@pytest.mark.parametrize("case", MIDDLEWARE["conditions"], ids=lambda c: c["name"])
def test_corpus_conditions_through_a_guard(case: dict[str, Any]) -> None:
    warnings: list[str] = []
    guard = Guard(case["condition"], on_warn=warnings.append)
    found = Lookup(blocked=False, ip=PUBLIC_IP, result=_result_for(case))
    assert guard.blocks(found) is case["expect"]["blocked"], case["why"]
    assert len(warnings) == (1 if case["expect"]["missing"] else 0), case["why"]
    for member in case["expect"]["missing"]:
        assert member in warnings[0], case["why"]


@pytest.mark.parametrize("case", MIDDLEWARE["invalidConditions"], ids=lambda c: c["name"])
def test_a_guard_refuses_a_condition_that_constrains_nothing(case: dict[str, Any]) -> None:
    with pytest.raises(ValueError, match="constrains nothing"):
        Guard(case["condition"])


def test_a_guard_needs_a_condition() -> None:
    with pytest.raises(ValueError, match="needs a condition"):
        Guard(None)  # type: ignore[arg-type]


def test_a_guard_passes_a_failed_lookup_unless_it_fails_closed() -> None:
    failed = Lookup(blocked=False, ip=PUBLIC_IP, error=VPNDetectionError("network", "down"))
    assert Guard({"is_vpn": True}).blocks(failed) is False
    assert Guard({"is_vpn": True}, fail_closed=True).blocks(failed) is True


def test_a_guard_warns_once_by_its_name_or_raises() -> None:
    found = Lookup(blocked=False, ip=PUBLIC_IP, result=to_result({"ip": PUBLIC_IP, "is_vpn": True}))
    warnings: list[str] = []
    guard = Guard({"is_hosting": True}, on_warn=warnings.append, name="block_if on checkout")
    assert guard.blocks(found) is False
    assert guard.blocks(found) is False
    assert len(warnings) == 1
    assert warnings[0].startswith("block_if on checkout names is_hosting")

    with pytest.raises(ValueError, match="does not include"):
        Guard({"is_hosting": True}, on_missing_field="raise").blocks(found)

    def fail(_: str) -> None:
        raise AssertionError("ignore must not warn")

    quiet = Guard({"is_hosting": True}, on_missing_field="ignore", on_warn=fail)
    assert quiet.blocks(found) is False


def test_a_guard_warns_through_the_logger_by_default(caplog: pytest.LogCaptureFixture) -> None:
    found = Lookup(blocked=False, ip=PUBLIC_IP, result=to_result({"ip": PUBLIC_IP, "is_vpn": True}))
    with caplog.at_level("WARNING", logger="vpndetection"):
        Guard({"is_hosting": True}).blocks(found)
    assert ["block condition names is_hosting" in r.message for r in caplog.records] == [True]


# A capped lookup is a failed one (corpus `middleware.capped`): nothing attached, no condition
# evaluated, the request passes unless `fail_closed` refuses it, and each such failure is logged
# at error level, naming `quota_exceeded`, at most once a minute per middleware instance.
CAPPED = MIDDLEWARE["capped"]


class _Minute:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


def _capped_body() -> dict[str, Any]:
    return {**CAPPED["body"], "ip": PUBLIC_IP}


def _capped_core(timer: _Minute | None = None, **options: Any) -> Core[Req]:
    client = _serving(_capped_body())
    options.setdefault("block_condition", CAPPED["condition"])
    core = Core(Options(client=client, **options), SELECTORS.default)
    core._timer = timer or _Minute()
    return core


def test_a_capped_lookup_fails_open_with_nothing_attached_and_no_condition_evaluated() -> None:
    warnings: list[str] = []
    core = _capped_core(on_warn=warnings.append)

    lookup = core.evaluate(Req())

    assert lookup is not None
    assert lookup.blocked is (not CAPPED["expect"]["failOpen"]["passes"])
    assert CAPPED["expect"]["failOpen"]["attached"] is False
    assert lookup.result is None, "nothing attached"
    assert isinstance(lookup.error, VPNDetectionError)
    assert lookup.error.kind == "quota_exceeded" and lookup.error.status == 200
    assert lookup.error.result is not None and lookup.error.result.cap_reached is True
    assert warnings == [], "a condition on is_vpn is not evaluated, so no plan gap is reported"


def test_a_capped_lookup_is_refused_under_fail_closed_as_any_failed_lookup_is() -> None:
    assert CAPPED["expect"]["failClosed"]["passes"] is False
    lookup = _capped_core(fail_closed=True).evaluate(Req())
    assert lookup is not None and lookup.blocked is True
    assert lookup.result is None


def test_a_capped_lookup_logs_at_error_level_naming_quota_exceeded_once_a_minute(
    caplog: pytest.LogCaptureFixture,
) -> None:
    expect = CAPPED["expect"]["log"]
    timer = _Minute()
    core = _capped_core(timer)

    with caplog.at_level("DEBUG", logger="vpndetection"):
        for _ in range(5):
            core.evaluate(Req())
        timer.now += expect["atMostPerSeconds"] - 1
        core.evaluate(Req())
        assert len(caplog.records) == 1, "five requests in a minute log once"
        timer.now += 1
        core.evaluate(Req())

    assert [record.levelname.lower() for record in caplog.records] == [expect["level"]] * 2
    assert all(expect["names"] in record.getMessage() for record in caplog.records)


def test_a_capped_lookup_logs_once_a_minute_per_middleware_not_per_process(
    caplog: pytest.LogCaptureFixture,
) -> None:
    first, second = _capped_core(), _capped_core()
    with caplog.at_level("DEBUG", logger="vpndetection"):
        first.evaluate(Req())
        second.evaluate(Req())
        first.evaluate(Req())
    assert [record.levelname for record in caplog.records] == ["ERROR", "ERROR"]
    assert all("quota_exceeded" in record.getMessage() for record in caplog.records)


def test_a_lookup_that_is_not_capped_logs_nothing(caplog: pytest.LogCaptureFixture) -> None:
    core = _core(
        client=_serving({"ip": PUBLIC_IP, "is_vpn": True}), block_condition={"is_vpn": True}
    )
    unauthorized = _core(client=_failing(), block_condition={"is_vpn": True})
    with caplog.at_level("DEBUG", logger="vpndetection"):
        lookup = core.evaluate(Req())
        assert caplog.records == []
        failed = unauthorized.evaluate(Req())
    assert lookup is not None and lookup.blocked is True
    assert failed is not None and isinstance(failed.error, VPNDetectionError)
    # A refused key has a line of its own, never the quota's.
    [line] = [record.getMessage() for record in caplog.records]
    assert "quota_exceeded" not in line


ISPPROXY = {
    "provider": "brightdata",
    "provider_name": "Bright Data",
    "first_seen": "2026-12-03",
    "last_seen": "2026-12-03",
    "confidence": "high",
}


@pytest.mark.parametrize(
    "condition",
    [{"is_ispproxy": True}, {"ispproxy": {"confidence": ["high", "medium"]}}],
    ids=["the flag", "a member of its detail"],
)
def test_a_condition_on_isp_proxy_ip_matches_from_a_public_peer_and_is_a_plan_gap_without_it(
    condition: dict[str, Any],
) -> None:
    flagged = {"ip": PUBLIC_IP, "is_vpn": False, "is_ispproxy": True, "ispproxy": ISPPROXY}
    lookup = _core(client=_serving(flagged), block_condition=condition).evaluate(Req())
    assert lookup is not None and lookup.blocked is True
    assert lookup.result is not None and lookup.result.ispproxy is not None
    assert lookup.result.ispproxy.confidence == "high"

    clean = {"ip": PUBLIC_IP, "is_vpn": False, "is_ispproxy": False, "ispproxy": {}}
    lookup = _core(client=_serving(clean), block_condition=condition).evaluate(Req())
    assert lookup is not None and lookup.blocked is False

    warnings: list[str] = []
    free = {"ip": PUBLIC_IP, "is_vpn": False}
    core = _core(client=_serving(free), block_condition=condition, on_warn=warnings.append)
    lookup = core.evaluate(Req())
    assert lookup is not None and lookup.blocked is False
    assert len(warnings) == 1 and "ispproxy" in warnings[0]


# A key past its quota is refused with a 429 `quota_exceeded` and no answer (corpus
# `middleware.quotaSpent`), and the middleware treats it as the capped lookup above: nothing
# attached, fail open unless `fail_closed` refuses it, and the same once-a-minute error line
# from the same limiter.
QUOTA_SPENT = MIDDLEWARE["quotaSpent"]


def _spent() -> VPNDetection:
    stub = Stub(
        {
            PUBLIC_IP: {
                "body": QUOTA_SPENT["body"],
                "status": QUOTA_SPENT["status"],
                "headers": QUOTA_SPENT["headers"],
            }
        }
    )
    return VPNDetection(cache=False, retries=0, transport=stub.transport)


def _spent_core(timer: _Minute | None = None, **options: Any) -> Core[Req]:
    options.setdefault("block_condition", QUOTA_SPENT["condition"])
    core = Core(Options(client=_spent(), **options), SELECTORS.default)
    core._timer = timer or _Minute()
    return core


def test_a_spent_quota_fails_open_with_nothing_attached_and_no_condition_evaluated() -> None:
    warnings: list[str] = []
    lookup = _spent_core(on_warn=warnings.append).evaluate(Req())

    assert lookup is not None
    assert lookup.blocked is (not QUOTA_SPENT["expect"]["failOpen"]["passes"])
    assert QUOTA_SPENT["expect"]["failOpen"]["attached"] is False
    assert lookup.result is None, "nothing attached"
    assert isinstance(lookup.error, VPNDetectionError)
    assert (lookup.error.kind, lookup.error.status) == ("quota_exceeded", 429)
    assert lookup.error.result is None and lookup.error.retry_after_seconds is None
    assert warnings == [], "a condition on is_vpn is not evaluated, so no plan gap is reported"


def test_a_spent_quota_is_refused_under_fail_closed() -> None:
    assert QUOTA_SPENT["expect"]["failClosed"]["passes"] is False
    lookup = _spent_core(fail_closed=True).evaluate(Req())
    assert lookup is not None and lookup.blocked is True
    assert lookup.result is None


def test_a_spent_quota_logs_at_error_level_naming_quota_exceeded_once_a_minute(
    caplog: pytest.LogCaptureFixture,
) -> None:
    expect = QUOTA_SPENT["expect"]["log"]
    timer = _Minute()
    core = _spent_core(timer)

    with caplog.at_level("DEBUG", logger="vpndetection"):
        for _ in range(5):
            core.evaluate(Req())
        timer.now += expect["atMostPerSeconds"] - 1
        core.evaluate(Req())
        assert len(caplog.records) == 1, "five requests in a minute log once"
        timer.now += 1
        core.evaluate(Req())

    assert [record.levelname.lower() for record in caplog.records] == [expect["level"]] * 2
    assert all(expect["names"] in record.getMessage() for record in caplog.records)


def test_a_spent_quota_and_a_capped_answer_share_the_one_line_a_minute(
    caplog: pytest.LogCaptureFixture,
) -> None:
    other = "45.83.91.2"
    stub = Stub(
        {
            PUBLIC_IP: {"body": _capped_body()},
            other: {
                "body": QUOTA_SPENT["body"],
                "status": QUOTA_SPENT["status"],
                "headers": QUOTA_SPENT["headers"],
            },
        }
    )
    client = VPNDetection(cache=False, retries=0, transport=stub.transport)
    core: Core[Req] = Core(
        Options(client=client, block_condition={"is_vpn": True}), SELECTORS.default
    )
    timer = _Minute()
    core._timer = timer

    with caplog.at_level("DEBUG", logger="vpndetection"):
        capped = core.evaluate(Req())
        spent = core.evaluate(Req(ip=other))
        assert len(caplog.records) == 1, "one middleware, one line, whichever way it failed"
        timer.now += QUOTA_SPENT["expect"]["log"]["atMostPerSeconds"]
        core.evaluate(Req(ip=other))

    assert capped is not None and isinstance(capped.error, VPNDetectionError)
    assert capped.error.result is not None, "the capped answer"
    assert spent is not None and spent.error is not None
    assert len(caplog.records) == 2


def test_the_async_core_fails_a_spent_quota_the_same_way(
    caplog: pytest.LogCaptureFixture,
) -> None:
    async def run(fail_closed: bool) -> list[Lookup | None]:
        route = {
            "body": QUOTA_SPENT["body"],
            "status": QUOTA_SPENT["status"],
            "headers": QUOTA_SPENT["headers"],
        }
        stub = Stub({PUBLIC_IP: route})
        async with AsyncVPNDetection(cache=False, retries=0, transport=stub.transport) as client:
            core: AsyncCore[Req] = AsyncCore(
                Options(
                    client=client,
                    block_condition=QUOTA_SPENT["condition"],
                    fail_closed=fail_closed,
                ),
                SELECTORS.default,
            )
            core._timer = _Minute()
            return [await core.evaluate(Req()) for _ in range(3)]

    with caplog.at_level("DEBUG", logger="vpndetection"):
        open_ = asyncio.run(run(False))
    assert [r.levelname for r in caplog.records] == ["ERROR"], "three requests, one line"
    assert "quota_exceeded" in caplog.records[0].getMessage()
    for lookup in open_:
        assert lookup is not None and lookup.blocked is False and lookup.result is None
        assert isinstance(lookup.error, VPNDetectionError) and lookup.error.kind == "quota_exceeded"

    closed = asyncio.run(run(True))
    assert all(lookup is not None and lookup.blocked is True for lookup in closed)


FAILED = MIDDLEWARE["failedLookups"]
FAILED_EXPECT: dict[str, Any] = FAILED["expect"]


def _failing_client(case: dict[str, Any], *, asynchronous: bool = False) -> Any:
    stub = Stub(
        {PUBLIC_IP: {"body": case["body"], "status": case["status"], "headers": case["headers"]}}
    )
    kind = AsyncVPNDetection if asynchronous else VPNDetection
    return kind(cache=False, retries=0, transport=stub.transport)


def _evaluate_many(
    flavor: str, case: dict[str, Any], clock: _Minute, warnings: list[str], fail_closed: bool
) -> Callable[[int], list[Lookup | None]]:
    """Requests through one middleware of `flavor`, however many at a time."""
    options: Options[Req] = Options(
        block_condition=FAILED["condition"], fail_closed=fail_closed, on_warn=warnings.append
    )
    options.client = _failing_client(case, asynchronous=flavor == "async")
    if flavor == "sync":
        core = Core(options, SELECTORS.default)
        core._timer = clock
        return lambda count: [core.evaluate(Req()) for _ in range(count)]

    runner = asyncio.Runner()
    awaited = AsyncCore(options, SELECTORS.default)
    awaited._timer = clock

    async def evaluate(count: int) -> list[Lookup | None]:
        return [await awaited.evaluate(Req()) for _ in range(count)]

    return lambda count: runner.run(evaluate(count))


@pytest.mark.parametrize("flavor", ["sync", "async"])
@pytest.mark.parametrize("fail_closed", [False, True], ids=["fail-open", "fail-closed"])
@pytest.mark.parametrize("case", FAILED["cases"], ids=lambda c: c["name"])
def test_corpus_a_failed_lookup_is_said_at_most_once_a_minute(
    caplog: pytest.LogCaptureFixture, case: dict[str, Any], fail_closed: bool, flavor: str
) -> None:
    clock, warnings = _Minute(), list[str]()
    evaluate = _evaluate_many(flavor, case, clock, warnings, fail_closed)
    log = case["log"]

    def said() -> list[str]:
        if log is not None and log["level"] == "warn":
            assert caplog.records == [], "a warning goes to on_warn alone"
            return warnings
        assert warnings == [], "nothing for on_warn"
        assert all(record.levelno == logging.ERROR for record in caplog.records)
        return [record.getMessage() for record in caplog.records]

    with caplog.at_level(logging.DEBUG, logger="vpndetection"):
        found = evaluate(25)
        expect = FAILED_EXPECT["failClosed" if fail_closed else "failOpen"]
        assert all(
            lookup is not None
            and lookup.blocked is (not expect["passes"])
            and lookup.result is None
            and isinstance(lookup.error, VPNDetectionError)
            for lookup in found
        )
        if log is None:
            assert said() == [] and warnings == []
            return
        [line] = said()
        assert log["names"] in line
        assert ("refused" if fail_closed else "let through") in line
        assert PUBLIC_IP not in line
        assert all(text not in line for text in case["body"].values())

        clock.now += log["atMostPerSeconds"] - 0.01
        evaluate(1)
        assert len(said()) == 1, "still inside the minute"
        clock.now += 0.02
        evaluate(2)
        assert len(said()) == 2, "a minute on, once more"


@pytest.mark.parametrize("flavor", ["sync", "async"])
def test_a_404_says_to_check_the_base_url_and_never_holds_it(
    caplog: pytest.LogCaptureFixture, flavor: str
) -> None:
    def serve(request: httpx.Request) -> httpx.Response:
        return httpx.Response(404, json={"error": "no route here"})

    kind: Any = VPNDetection if flavor == "sync" else AsyncVPNDetection
    options: Options[Req] = Options(block_condition={"is_vpn": True})
    options.client = kind(
        base_url="https://someone:hunter2@wrong.example/base",
        transport=httpx.MockTransport(serve),
        retries=0,
    )
    with caplog.at_level(logging.DEBUG, logger="vpndetection"):
        if flavor == "sync":
            Core(options, SELECTORS.default).evaluate(Req())
        else:
            asyncio.run(AsyncCore(options, SELECTORS.default).evaluate(Req()))

    [record] = caplog.records
    assert record.levelno == logging.ERROR
    assert record.getMessage() == (
        "vpndetection: a lookup raised bad_request: it was answered with a 404, which the API "
        "never sends for an address, so requests are not being checked. This one was let "
        "through, with nothing attached. Check the base URL (logged at most once a minute)."
    )


@pytest.mark.parametrize("flavor", ["sync", "async"])
def test_a_404_to_a_zoned_address_logs_nothing(
    caplog: pytest.LogCaptureFixture, flavor: str
) -> None:
    def serve(request: httpx.Request) -> httpx.Response:
        return httpx.Response(404, json={"error": "no route here"})

    kind: Any = VPNDetection if flavor == "sync" else AsyncVPNDetection
    address = ["2606:4700:4700::1111%x/y"]
    options: Options[Req] = Options(ip_selector=lambda _: address[0])
    options.client = kind(transport=httpx.MockTransport(serve), retries=0)
    core: Any = (Core if flavor == "sync" else AsyncCore)(options, SELECTORS.default)

    def evaluate() -> Any:
        found = core.evaluate(Req())
        return found if flavor == "sync" else asyncio.run(found)

    with caplog.at_level(logging.DEBUG, logger="vpndetection"):
        zoned = evaluate()
        assert caplog.records == []
        address[0] = "2606:4700:4700::1111"
        evaluate()

    assert zoned.blocked is False and zoned.error.status == 404
    [record] = caplog.records
    assert record.levelno == logging.ERROR and "404" in record.getMessage()


@pytest.mark.parametrize("status", [400, 402, 405, 414, 422])
def test_no_other_bad_request_is_logged(caplog: pytest.LogCaptureFixture, status: int) -> None:
    warnings: list[str] = []
    failing = _serving({"error": "no"}, status=status)
    with caplog.at_level(logging.DEBUG, logger="vpndetection"):
        lookup = _core(client=failing, on_warn=warnings.append).evaluate(Req())

    assert lookup is not None and lookup.blocked is False
    assert caplog.records == [] and warnings == []


def test_a_lookup_that_never_reaches_the_api_is_warned_of() -> None:
    def down(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused", request=request)

    warnings: list[str] = []
    client = VPNDetection(cache=False, retries=0, transport=httpx.MockTransport(down))
    lookup = _core(client=client, on_warn=warnings.append).evaluate(Req())

    assert lookup is not None and lookup.blocked is False
    [line] = warnings
    assert line.startswith("a lookup raised network,")


def test_each_kind_of_failure_has_a_clock_of_its_own(caplog: pytest.LogCaptureFixture) -> None:
    statuses = {"45.83.91.1": 429, "45.83.91.2": 401, "45.83.91.3": 503}
    stub = Stub(
        {ip: {"body": {"error": "no"}, "status": status} for ip, status in statuses.items()}
    )
    client = VPNDetection(cache=False, retries=0, transport=stub.transport)
    warnings: list[str] = []
    core = _core(client=client, on_warn=warnings.append)

    with caplog.at_level(logging.DEBUG, logger="vpndetection"):
        for ip in [*statuses, *statuses]:
            core.evaluate(Req(ip=ip))

    assert len(caplog.records) == 2 and len(warnings) == 1
    assert "quota_exceeded" in caplog.records[0].getMessage()
    assert "unauthorized" in caplog.records[1].getMessage()


def test_an_on_warn_that_raises_never_fails_a_failed_lookup(
    caplog: pytest.LogCaptureFixture,
) -> None:
    def broken(_: str) -> None:
        raise RuntimeError("sink down")

    failing = _serving({"ip": PUBLIC_IP, "error": "boom"}, status=503)
    with caplog.at_level(logging.DEBUG, logger="vpndetection"):
        lookup = _core(client=failing, on_warn=broken).evaluate(Req())

    assert lookup is not None and lookup.blocked is False
    assert "a lookup raised server_error" in caplog.records[0].getMessage()


NO_KEY = MIDDLEWARE["noKey"]


@pytest.mark.parametrize("kind", [Core, AsyncCore])
@pytest.mark.parametrize("key", NO_KEY["keys"], ids=["none", "empty", "blank"])
def test_corpus_a_middleware_built_with_no_key_warns_once(kind: Any, key: str | None) -> None:
    warnings: list[str] = []
    core = kind(Options(api_key=key, on_warn=warnings.append), SELECTORS.default)
    assert len(warnings) == NO_KEY["warnings"]
    for words in (NO_KEY["names"], "api_key", "https://app.vpndetection.io", "never match"):
        assert words in warnings[0], words
    assert core.blocking is False


def test_a_key_or_a_client_of_the_callers_warns_of_nothing(
    caplog: pytest.LogCaptureFixture,
) -> None:
    warnings: list[str] = []
    with caplog.at_level(logging.DEBUG, logger="vpndetection"):
        Core(Options(api_key="k_1", on_warn=warnings.append), SELECTORS.default)
        Core(Options(client=VPNDetection(), on_warn=warnings.append), SELECTORS.default)
        AsyncCore(Options(client=AsyncVPNDetection(), on_warn=warnings.append), SELECTORS.default)
    assert warnings == [] and caplog.records == []


LONG_AGENT = MIDDLEWARE["longAgent"]


@pytest.mark.parametrize("flavor", ["sync", "async"])
@pytest.mark.parametrize("agent", LONG_AGENT["agents"], ids=["ascii", "multibyte"])
def test_corpus_a_long_agent_is_cut_and_still_refused(agent: dict[str, Any], flavor: str) -> None:
    sent: list[str] = []
    body = {"ip": LONG_AGENT["ip"], "is_vpn": True}

    def serve(request: httpx.Request) -> httpx.Response:
        sent.append(request.url.params["user_agent"])
        return httpx.Response(200, json=body)

    header = agent["prefix"] + agent["repeat"] * agent["times"]
    request = Req({"user-agent": header}, ip=LONG_AGENT["ip"])
    options: Options[Req] = Options(block_condition=LONG_AGENT["condition"], allow_bots=True)
    transport = httpx.MockTransport(serve)

    def agent_of(seen: Req) -> str | None:
        return seen.headers.get("user-agent")

    if flavor == "sync":
        options.client = VPNDetection(transport=transport)
        lookup = Core(options, SELECTORS.default, agent_of).evaluate(request)
    else:
        options.client = AsyncVPNDetection(transport=transport)
        lookup = asyncio.run(AsyncCore(options, SELECTORS.default, agent_of).evaluate(request))

    assert lookup is not None and lookup.blocked is LONG_AGENT["expect"]["blocked"]
    assert len(sent) == LONG_AGENT["expect"]["requests"]
    assert sent[0].encode() == header.encode()[: agent["sentBytes"]]


def test_corpus_the_non_public_warning_holds_no_part_of_a_zone(
    caplog: pytest.LogCaptureFixture,
) -> None:
    zoned = MIDDLEWARE["bogonWarning"]["zoned"]
    warnings: list[str] = []
    core = _core(client=VPNDetection(transport=Stub({}).transport), on_warn=warnings.append)
    core.evaluate(Req(ip=zoned["ip"]))
    [line] = warnings
    assert zoned["names"] in line
    assert "%" not in line and "forged" not in line and "\x1b" not in line


@pytest.mark.parametrize(
    "unset", [{"asn": {"gte": None}}, {"type": None}, None], ids=["a bound", "a member", "None"]
)
def test_an_any_of_entry_with_no_term_matches_nothing(unset: Any) -> None:
    other: Any = {"type": "isp"} if isinstance(unset, dict) else "isp"
    want = [unset, other]
    condition = {"asn": want} if isinstance(unset, dict) else {"asn": {"type": want}}
    result = to_result(PAID_BODY)
    assert result.asn is not None and result.asn.type == "hosting"
    assert matches(condition, result) is False


def _failing() -> VPNDetection:
    stub = Stub({PUBLIC_IP: {"body": {"error": "bad key"}, "status": 401}})
    return VPNDetection(cache=False, retries=0, transport=stub.transport)


def test_the_async_core_fails_a_capped_lookup_the_same_way(
    caplog: pytest.LogCaptureFixture,
) -> None:
    async def run(fail_closed: bool) -> list[Lookup | None]:
        stub = Stub({PUBLIC_IP: {"body": _capped_body()}})
        async with AsyncVPNDetection(cache=False, retries=0, transport=stub.transport) as client:
            core: AsyncCore[Req] = AsyncCore(
                Options(
                    client=client,
                    block_condition=CAPPED["condition"],
                    fail_closed=fail_closed,
                ),
                SELECTORS.default,
            )
            core._timer = _Minute()
            return [await core.evaluate(Req()) for _ in range(3)]

    with caplog.at_level("DEBUG", logger="vpndetection"):
        open_ = asyncio.run(run(False))
    assert [r.levelname for r in caplog.records] == ["ERROR"], "three requests, one line"
    assert "quota_exceeded" in caplog.records[0].getMessage()
    for lookup in open_:
        assert lookup is not None and lookup.blocked is False and lookup.result is None
        assert isinstance(lookup.error, VPNDetectionError) and lookup.error.kind == "quota_exceeded"

    closed = asyncio.run(run(True))
    assert all(lookup is not None and lookup.blocked is True for lookup in closed)


FORWARDED = MIDDLEWARE["forwardedPort"]


def _forwarded(
    flavor: str, address: str, stub: Stub, warned: list[str] | None = None
) -> Lookup | None:
    """One request whose selector reads `address`, as a proxy wrote it."""
    options: dict[str, Any] = {"block_condition": FORWARDED["condition"]}
    if warned is not None:
        options["on_warn"] = warned.append
    if flavor == "sync":
        client = VPNDetection(api_key="k_1", transport=stub.transport)
        return Core(Options[Req](client=client, **options), lambda _: address).evaluate(Req())

    async def main() -> Lookup | None:
        async with AsyncVPNDetection(api_key="k_1", transport=stub.transport) as client:
            core = AsyncCore(Options[Req](client=client, **options), lambda _: address)
            return await core.evaluate(Req())

    return asyncio.run(main())


@pytest.mark.parametrize("flavor", ["sync", "async"])
@pytest.mark.parametrize("case", FORWARDED["cases"], ids=lambda c: c["name"])
def test_an_address_written_with_its_port_is_looked_up_without_it(
    case: dict[str, str], flavor: str
) -> None:
    stub = Stub({case["asked"]: {"body": {"ip": case["asked"], "is_vpn": True}}})

    lookup = _forwarded(flavor, case["address"], stub)

    assert lookup is not None and lookup.blocked is FORWARDED["expect"]["blocked"]
    assert lookup.ip == case["asked"]
    assert len(stub.calls) == FORWARDED["expect"]["requests"]


@pytest.mark.parametrize("flavor", ["sync", "async"])
def test_a_private_address_written_with_its_port_is_skipped_and_named(flavor: str) -> None:
    private = FORWARDED["private"]
    stub = Stub({})
    warned: list[str] = []

    lookup = _forwarded(flavor, private["address"], stub, warned)

    assert lookup is not None and lookup.ip == private["names"]
    assert len(stub.calls) == private["requests"]
    assert len(warned) == private["warnings"]
    assert private["names"] in warned[0] and private["address"] not in warned[0]


@pytest.mark.parametrize(
    "text",
    [
        "45.83.91.1:",
        "45.83.91.1:abc",
        "[45.83.91.1]:443",
        "[2001:4860:4860::8888]443",
        "example.test:443",
        "45.83.91.1:51234, 9.9.9.9",
        "[" + "1" * 10_000,
    ],
    ids=lambda text: text[:30],
)
def test_text_that_is_no_address_with_a_port_is_left_as_it_stands(text: str) -> None:
    stub = Stub({})

    lookup = _forwarded("sync", text, stub)

    assert lookup is not None and lookup.ip == text
