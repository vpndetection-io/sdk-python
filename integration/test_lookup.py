"""The published package looking addresses up against the staging API.

Nothing here pins a field COUNT. The tiers are asserted as a RELATION, each one serving a
superset of the tier below it, so a pricing change stays a pricing change instead of
arriving as a red SDK build. What a served answer must satisfy on every tier: `ip` always, and
`is_vpn` unless it is the basics a key past its organization's lookups with every field is
answered (`cap_reached` true, which raises `quota_exceeded` carrying them as `result`); a present
flag is a real boolean; a field a higher tier serves is ABSENT on a lower one rather than false; a
populated detail object carries its documented keys; an empty one means its flag is false.
"""

from __future__ import annotations

import dataclasses

import httpx
import pytest
import staging
import tiers
from staging import PROBE, STAGING, answer_for, assert_served_by_tier, modelled

from vpndetection import VPNDetection, VPNDetectionError, is_bogon


def test_a_lookup_without_a_key_answers_ip_and_is_vpn_at_the_least() -> None:
    answer = answer_for(tiers.UNAUTH)

    assert answer.raw["ip"] == PROBE
    assert isinstance(answer.raw["is_vpn"], bool)
    assert_served_by_tier(answer)
    print(f"==> testing against {STAGING}")


@pytest.mark.parametrize(
    "rung", [rung for rung in tiers.RUNGS if rung.secret], ids=lambda r: r.tier
)
def test_a_key_reaches_the_wire_and_its_answer_keeps_its_shape(rung: tiers.Rung) -> None:
    reason = rung.skip_reason()
    if reason:
        pytest.skip(reason)

    assert_served_by_tier(answer_for(rung))


def test_each_tier_serves_a_superset_of_the_tier_below() -> None:
    reason = tiers.ladder_skip()
    if reason:
        pytest.skip(reason)

    below = None
    for rung in tiers.observable():
        answer = answer_for(rung)
        fields = _tier_fields(answer.raw)
        print(f"==> {rung.tier}: {len(fields)} fields")
        if below is None:
            below = answer
            continue
        lower = _tier_fields(below.raw)
        if rung.tier == "free" and answer.capped:
            # The basics leave out `is_vpn`, which a lookup without a key carries.
            lower = lower - {"is_vpn"}
        for field in lower:
            assert field in fields, f"{rung.tier} drops {field}, which {below.rung.tier} serves"
        # Without this a run in which every key resolved to the same plan would pass:
        # identical sets satisfy containment in both directions.
        if rung.widens:
            assert len(fields) > len(lower), (
                f"{rung.tier} answers {len(fields)} field(s) and {below.rung.tier} "
                f"answers {len(lower)}, so it is no wider"
            )
        if rung.tier != "free":
            below = answer


def _tier_fields(raw: dict[str, object]) -> set[str]:
    """The fields a tier serves: `cap_reached` is on every answer to a key, so a rung with
    a key is compared on it too, and the keyless one has none to lose."""
    return set(raw)


def test_a_free_plan_keys_answer_has_every_field_or_raises_quota_exceeded_with_the_basics() -> None:
    reason = tiers.FREE.skip_reason()
    if reason:
        pytest.skip(reason)
    answer = answer_for(tiers.FREE)
    raw = answer.raw

    # Every field while the organization's lookups of the UTC day answer in full, and a
    # raised `quota_exceeded` carrying the basics after: which half a run sees depends on the
    # day's count, and on whether staging's free key is past it.
    assert isinstance(raw.get("cap_reached"), bool), "a key's answer carries cap_reached"
    if answer.capped:
        assert raw["cap_reached"] is True
        assert "is_vpn" not in raw and "is_hosting" not in raw
        assert answer.result.cap_reached is True and answer.result.is_vpn is None
    else:
        assert raw["cap_reached"] is False
        assert "is_hosting" in raw and isinstance(raw.get("is_vpn"), bool)


def test_a_free_plan_keys_batch_of_two_is_refused_as_a_bad_request_once() -> None:
    reason = tiers.FREE.skip_reason()
    if reason:
        pytest.skip(reason)
    client, recorder = staging.client_for(tiers.FREE)
    try:
        got = client.lookup_batch([PROBE, "8.8.8.8"])
    finally:
        client.close()

    for ip in (PROBE, "8.8.8.8"):
        refused = got[ip]
        assert isinstance(refused, VPNDetectionError), (
            f"{ip}: a free-plan key's batch of two answered"
        )
        assert (refused.kind, refused.status, refused.retryable) == ("bad_request", 402, False)
    assert [fact.path for fact in recorder.facts] == ["/batch"], "one request, never retried"


def test_a_free_plan_keys_batch_of_one_is_answered() -> None:
    reason = tiers.FREE.skip_reason()
    if reason:
        pytest.skip(reason)
    client, _ = staging.client_for(tiers.FREE)
    try:
        got = client.lookup_batch([PROBE])
    finally:
        client.close()

    answer = got[PROBE]
    if isinstance(answer, VPNDetectionError):
        # The organization's lookups with every field are used: that entry's error.
        staging.assert_capped(answer)
        return
    assert isinstance(answer.raw.get("cap_reached"), bool)
    assert answer.raw["cap_reached"] is False, "a capped entry is an error, never an answer"


def test_a_field_a_higher_tier_serves_is_absent_on_a_lower_one_never_false() -> None:
    reason = tiers.ladder_skip()
    if reason:
        pytest.skip(reason)

    answers = [answer_for(rung) for rung in tiers.observable()]

    # The positive half: a field the wire carried must have reached the result, which is
    # what makes a served `false` survive.
    for answer in answers:
        for field in sorted(answer.raw):
            value, models_it = modelled(answer.result, field)
            if models_it:
                assert value is not None, (
                    f"{answer.rung.tier} serves {field} and the client dropped it"
                )

    for index, lower in enumerate(answers):
        higher = {field for above in answers[index + 1 :] for field in above.raw}
        for field in sorted(higher - set(lower.raw)):
            if field == "is_vpn":
                # The basics leave it out, and it reads None there, as any absent member does.
                assert lower.capped, (
                    f"{lower.rung.tier} answers without is_vpn, and is no capped key's basics"
                )
            value, models_it = modelled(lower.result, field)
            if not models_it:
                continue
            assert value is None, (
                f"{field} is not in the {lower.rung.tier} plan, so the result must not "
                f"read as {value!r}"
            )


def test_a_bogon_is_answered_without_touching_the_network() -> None:
    with VPNDetection(base_url=STAGING, transport=Refusing()) as client:
        result = client.lookup("10.0.0.1")

    assert result.is_bogon is True, "a private address must be answered locally"
    assert result.is_vpn is False, "a private address cannot be VPN infrastructure"
    assert is_bogon("10.0.0.1"), "the standalone function must agree with the client"
    # Computed rather than served, so it carries every field whatever the plan.
    for name, spec in staging.MEMBERS.items():
        if not staging.installed_since(spec.since):
            continue
        assert getattr(result, f"is_{name}") is False, f"is_{name} must be present and false"
        detail = getattr(result, name)
        assert detail is not None, f"{name} must be present and empty on a bogon"
        assert all(value is None for value in dataclasses.asdict(detail).values()), (
            f"{name} must be present and EMPTY on a bogon, got {detail}"
        )
    if staging.installed_since(staging.WEB_SINCE):
        assert result.is_web is False, "is_web must be present and false"
        assert result.web == (), "web must be present and empty on a bogon"


def test_a_batch_without_a_key_is_refused_once_and_its_bogon_still_answered() -> None:
    client, recorder = staging.client_for(tiers.UNAUTH)
    try:
        # Two addresses on the wire: a keyless batch of one is answered as its lookup.
        got = client.lookup_batch([PROBE, "8.8.8.8", "10.0.0.1"])
    finally:
        client.close()

    bogon = got["10.0.0.1"]
    assert not isinstance(bogon, Exception) and bogon.is_bogon, "10.0.0.1 reached the network"
    refused = got[PROBE]
    assert isinstance(refused, VPNDetectionError), f"a batch without a key answered {refused}"
    assert (refused.kind, refused.status, refused.retryable) == ("unauthorized", 401, False)
    assert [fact.path for fact in recorder.facts] == ["/batch"], "one request, never retried"


def test_a_batch_collapses_duplicates_and_keeps_bogons_off_the_wire() -> None:
    # A batch needs a paid plan, and starter is the cheapest.
    reason = tiers.PAID.skip_reason()
    if reason:
        pytest.skip(reason)
    client, recorder = staging.client_for(tiers.PAID)
    try:
        got = client.lookup_batch([PROBE, "8.8.8.8", PROBE, "10.0.0.1", "8.8.8.8"])
    finally:
        client.close()

    assert sorted(got) == sorted([PROBE, "8.8.8.8", "10.0.0.1"])
    assert {fact.path for fact in recorder.facts} == {"/batch"}
    assert all(fact.carried_key for fact in recorder.facts), "the paid key never reached the wire"
    # Per request rather than a call count, so a retry against a wobbling staging cannot
    # read as a failure to deduplicate.
    for fact in recorder.facts:
        assert sorted(fact.addresses) == sorted([PROBE, "8.8.8.8"]), (
            f"a duplicate or a bogon reached the wire: {fact.addresses}"
        )
    bogon = got["10.0.0.1"]
    assert not isinstance(bogon, Exception) and bogon.is_bogon, "10.0.0.1 reached the network"
    for ip in (PROBE, "8.8.8.8"):
        assert not isinstance(got[ip], Exception), f"{ip} failed: {got[ip]}"


class Refusing(httpx.BaseTransport):
    def handle_request(self, request: httpx.Request) -> httpx.Response:
        raise AssertionError(f"the bogon path reached the network at {request.url}")
