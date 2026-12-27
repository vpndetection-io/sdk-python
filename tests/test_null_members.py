"""A null anywhere in a lookup answer is refused, an optional member's included.

The API leaves an optional member out; a null there is an intermediary or a server rewriting the
answer. Read as absent it answered with the evidence silently missing, so it is a retried
`server_error`, as the null of `is_vpn` and `asn.type` is (`test_answers.MALFORMED`).
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import httpx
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

# Each object and list of the answer itself, and a list inside each kind of detail.
NESTED: dict[str, dict[str, Any]] = {name: {**LOOKUP, name: None} for name in OBJECTS}
NESTED["pubproxy.protocols"] = {**LOOKUP, "pubproxy": {"protocols": None}}
NESTED["bot.agents"] = {**LOOKUP, "bot": {"agents": None}}
NESTED["bot.categories"] = {**LOOKUP, "bot": {"categories": None}}
NESTED["bittorrent.clients"] = {**LOOKUP, "bittorrent": {"clients": None}}
for _object, _days in DAYS.items():
    for _day in _days:
        NESTED[f"{_object}.{_day}"] = {**LOOKUP, _object: {**dict.fromkeys(_days, DAY), _day: None}}
for _member in ("city", "latitude", "longitude"):
    NESTED[f"location.{_member}"] = {**LOOKUP, "location": {**LOCATION, _member: None}}
NESTED["vpn.provider"] = {**LOOKUP, "vpn": {"provider": None}}
for _member in ("hostname", "is_tor", "is_hosting", "is_bot", "is_anycast", "cap_reached"):
    NESTED[_member] = {**LOOKUP, _member: None}


@pytest.mark.parametrize("member", list(NESTED))
def test_a_null_anywhere_in_an_answer_is_refused(make_client: ClientFactory, member: str) -> None:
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


@pytest.mark.parametrize("member", ["results", "errors"])
def test_a_batch_answer_whose_own_map_is_null_is_refused(
    make_client: ClientFactory, member: str
) -> None:
    body: dict[str, Any] = {"results": {IP: LOOKUP}, "errors": {}, member: None}
    client = make_client(
        transport=httpx.MockTransport(lambda _: httpx.Response(200, json=body)),
        cache=False,
        retries=0,
    )

    entry = client.lookup_batch([IP])[IP]

    assert isinstance(entry, VPNDetectionError), f"the batch answered {entry!r}"
    assert (entry.kind, entry.status) == ("server_error", 200)
