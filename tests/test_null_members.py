"""An optional text, number or day sent as null reads as absent, wherever the spec lets it be
left out; an object or a list sent as null is refused.

The API leaves an optional member out; an intermediary or a server rewriting the answer may send
it as null instead. A detail object or a list read as absent that way answered with the evidence
silently missing, so it is a retried `server_error`, as the null of `is_vpn` and `asn.type` is
(`test_answers.MALFORMED`).
"""

from __future__ import annotations

import dataclasses
from collections.abc import Callable
from typing import Any

import pytest
from helpers import ClientFactory, Stub

from vpndetection import Result, VPNDetectionError

IP = "45.83.91.1"
LOOKUP: dict[str, Any] = {"ip": IP, "is_vpn": False}
LOCATION: dict[str, Any] = {
    "continent": "EU",
    "continent_name": "Europe",
    "country": "AT",
    "country_name": "Austria",
    "timezone": "Europe/Vienna",
    "currency_code": "EUR",
    "currency_name": "Euro",
    "currency_symbol": "EUR",
    "flag_emoji": "AT",
    "flag_unicode": "U+1F1E6 U+1F1F9",
    "latitude": 48.2,
    "longitude": 16.37,
}

OBJECTS = [
    "vpn",
    "hosting",
    "relay",
    "tor",
    "cdn",
    "bot",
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
    "location",
    "asn",
    "company",
    "abuse",
    "user_agent",
]

# The 24 days a detail object may leave out, by the object that carries them.
DAYS: dict[str, tuple[str, ...]] = {
    "vpn": ("last_seen",),
    "hosting": ("last_seen",),
    "relay": ("last_seen",),
    "tor": ("last_seen",),
    "cdn": ("last_seen",),
    "resproxy": ("first_seen", "last_seen"),
    "dcproxy": ("first_seen", "last_seen"),
    "mobproxy": ("first_seen", "last_seen"),
    "ispproxy": ("first_seen", "last_seen"),
    "pubproxy": ("last_seen",),
    "bot": ("first_seen", "last_seen"),
    "ssh": ("first_seen", "last_seen"),
    "smtp": ("first_seen", "last_seen"),
    "dns_resolver": ("first_seen", "last_seen"),
    "bittorrent": ("first_seen", "last_seen"),
}
DAY = "2026-09-02"

# What is served with the member null, and with it left out.
MEMBERS: dict[str, tuple[dict[str, Any], dict[str, Any]]] = {}
for _object, _days in DAYS.items():
    for _day in _days:
        _present = {name: DAY for name in _days}
        MEMBERS[f"{_object}.{_day}"] = (
            {**LOOKUP, _object: {**_present, _day: None}},
            {**LOOKUP, _object: {name: DAY for name in _days if name != _day}},
        )
for _axis in ("latitude", "longitude"):
    MEMBERS[f"location.{_axis}"] = (
        {**LOOKUP, "location": {**LOCATION, _axis: None}},
        {**LOOKUP, "location": {k: v for k, v in LOCATION.items() if k != _axis}},
    )


def as_read(result: Result) -> Result:
    """`result` without its `raw`, which keeps the answer as served, null included."""
    return dataclasses.replace(result, raw={})


def served(body: dict[str, Any]) -> Stub:
    return Stub({IP: {"body": body}})


@pytest.mark.parametrize("member", list(MEMBERS))
def test_a_lookup_reads_an_optional_member_sent_as_null_as_absent(
    make_client: ClientFactory, member: str
) -> None:
    nulled, left_out = MEMBERS[member]
    sent = served(nulled)
    client = make_client(transport=sent.transport, cache=False, retries=0)

    result = client.lookup(IP)

    assert as_read(result) == as_read(make_client(transport=served(left_out).transport).lookup(IP))
    assert result.raw == nulled, "raw is the answer as served"
    assert len(sent.calls) == 1


# Each object and list of the answer itself, and a list inside each kind of detail.
NESTED: dict[str, dict[str, Any]] = {name: {**LOOKUP, name: None} for name in OBJECTS}
NESTED["pubproxy.protocols"] = {**LOOKUP, "pubproxy": {"protocols": None}}
NESTED["bot.agents"] = {**LOOKUP, "bot": {"agents": None}}
NESTED["bot.categories"] = {**LOOKUP, "bot": {"categories": None}}
NESTED["bittorrent.clients"] = {**LOOKUP, "bittorrent": {"clients": None}}


@pytest.mark.parametrize("member", list(NESTED))
def test_an_object_or_a_list_sent_as_null_is_refused(
    make_client: ClientFactory, member: str
) -> None:
    body = NESTED[member]
    other = "9.9.9.9"
    sent = Stub(
        {IP: {"body": body}, "myip": {"body": body}, other: {"body": {**body, "ip": other}}}
    )
    client = make_client(transport=sent.transport, cache=False, retries=0)

    calls: tuple[Callable[[], Result], ...] = (lambda: client.lookup(IP), client.my_ip)
    for call in calls:
        with pytest.raises(VPNDetectionError) as refused:
            call()
        assert (refused.value.kind, refused.value.status) == ("server_error", 200)
    entry = client.lookup_batch([other, "1.1.1.1"])[other]
    assert isinstance(entry, VPNDetectionError) and entry.kind == "server_error", entry


@pytest.mark.parametrize("member", ["vpn.last_seen", "ssh.first_seen", "location.latitude"])
def test_my_ip_and_a_batch_entry_read_it_as_absent_too(
    make_client: ClientFactory, member: str
) -> None:
    nulled, left_out = MEMBERS[member]
    other = "9.9.9.9"
    sent = Stub({"myip": {"body": nulled}, other: {"body": {**nulled, "ip": other}}})
    client = make_client(transport=sent.transport, cache=False, retries=0)

    entry = client.lookup_batch([other, "1.1.1.1"])[other]
    mine = client.my_ip()

    assert isinstance(entry, Result), f"the batch entry answered {entry!r}"
    assert as_read(mine) == as_read(
        make_client(transport=Stub({"myip": {"body": left_out}}).transport).my_ip()
    )
    assert as_read(entry) == as_read(
        make_client(transport=Stub({other: {"body": {**left_out, "ip": other}}}).transport).lookup(
            other
        )
    )
