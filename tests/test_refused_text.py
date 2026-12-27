"""Input no request can hold is refused as the library's own error."""

from __future__ import annotations

from typing import Any

import httpx
import pytest

from vpndetection import AsyncVPNDetection, VPNDetection, VPNDetectionError

LONE = "\udcff"
OTHER = "8.8.4.4"


def serve(request: httpx.Request) -> httpx.Response:
    if request.method == "POST":
        return httpx.Response(200, json={"results": {OTHER: {"ip": OTHER}}})
    return httpx.Response(200, json={"ip": "8.8.8.8", "vpn": {"provider": "mullvad"}})


def client(**options: Any) -> VPNDetection:
    return VPNDetection("k_1", transport=httpx.MockTransport(serve), retries=0, **options)


@pytest.mark.parametrize(
    ("ip", "agent"),
    [
        ("8.8.8.8", "x" + LONE),
        ("8.8.8.8", "a" * 102400),
        ("2606:4700:4700::1111%" + LONE, None),
        ("2606:4700:4700::1111%" + "a" * 102400, None),
    ],
    ids=["agent-no-utf8", "agent-long", "zone-no-utf8", "zone-long"],
)
def test_text_no_request_can_hold_is_a_bad_request(ip: str, agent: str | None) -> None:
    with pytest.raises(VPNDetectionError) as refused:
        client().lookup(ip, user_agent=agent)

    assert refused.value.kind == "bad_request"


async def test_it_is_one_from_the_async_client_too() -> None:
    async with AsyncVPNDetection("k_1", transport=httpx.MockTransport(serve), retries=0) as c:
        with pytest.raises(VPNDetectionError) as refused:
            await c.lookup("8.8.8.8", user_agent="x" + LONE)
        entries = await c.lookup_batch([OTHER, LONE])

    assert refused.value.kind == "bad_request"
    assert not isinstance(entries[OTHER], VPNDetectionError)
    assert isinstance(entries[LONE], VPNDetectionError)


def test_a_batch_entry_with_no_utf8_fails_alone() -> None:
    entries = client().lookup_batch([OTHER, LONE])

    assert not isinstance(entries[OTHER], VPNDetectionError), entries[OTHER]
    refused = entries[LONE]
    assert isinstance(refused, VPNDetectionError) and refused.kind == "bad_request"


@pytest.mark.parametrize("call", ["client", "call"])
def test_a_timeout_past_a_floats_range_is_a_value_error(call: str) -> None:
    with pytest.raises(ValueError, match="timeout"):
        if call == "client":
            client(timeout=10**400)
        else:
            client().lookup("8.8.8.8", timeout=10**400)
