"""Input no request can hold is refused as the library's own error."""

from __future__ import annotations

import asyncio
import json
from typing import Any

import httpx
import pytest
from helpers import ClientFactory

from vpndetection import AsyncVPNDetection, VPNDetection, VPNDetectionError
from vpndetection.middleware import AsyncCore, Core, Options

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
        ("8.8.8.8", "a" * 102400),
        ("2606:4700:4700::1111%" + LONE, None),
        ("2606:4700:4700::1111%" + "a" * 102400, None),
    ],
    ids=["agent-long", "zone-no-utf8", "zone-long"],
)
def test_text_no_request_can_hold_is_a_bad_request(ip: str, agent: str | None) -> None:
    with pytest.raises(VPNDetectionError) as refused:
        client().lookup(ip, user_agent=agent)

    assert refused.value.kind == "bad_request"


async def test_it_is_one_from_the_async_client_too() -> None:
    async with AsyncVPNDetection("k_1", transport=httpx.MockTransport(serve), retries=0) as c:
        with pytest.raises(VPNDetectionError) as refused:
            await c.lookup("8.8.8.8", user_agent="a" * 102400)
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


AGENT = "Googlebot \ud800\udfff \ud83d\ude00 \udcff"
SENT = "Googlebot \ufffd\ufffd \ufffd\ufffd \ufffd"


def recording(sent: list[str]) -> httpx.MockTransport:
    def record(request: httpx.Request) -> httpx.Response:
        if request.method == "POST":
            sent.extend(json.loads(request.content)["user_agents"].values())
        else:
            sent.append(request.url.params["user_agent"])
        return serve(request)

    return httpx.MockTransport(record)


@pytest.mark.parametrize("call", ["lookup", "my_ip", "lookup_batch"])
def test_a_lone_surrogate_in_a_user_agent_is_sent_as_u_fffd(
    make_client: ClientFactory, call: str
) -> None:
    sent: list[str] = []
    client = make_client(transport=recording(sent), retries=0)

    if call == "lookup":
        client.lookup("8.8.8.8", user_agent=AGENT)
    elif call == "my_ip":
        client.my_ip(user_agent=AGENT)
    else:
        entry = client.lookup_batch([OTHER], user_agents={OTHER: AGENT})[OTHER]
        assert not isinstance(entry, VPNDetectionError), entry

    assert sent == [SENT]


@pytest.mark.parametrize("flavor", ["sync", "async"])
def test_the_middleware_looks_up_an_agent_with_a_lone_surrogate(flavor: str) -> None:
    sent: list[str] = []
    kind = VPNDetection if flavor == "sync" else AsyncVPNDetection
    client: Any = kind("k_1", transport=recording(sent), retries=0)
    options: Options[None] = Options(client=client, allow_bots=True)
    built: Any = (Core if flavor == "sync" else AsyncCore)(
        options, lambda _: "8.8.8.8", lambda _: AGENT
    )

    found = built.evaluate(None) if flavor == "sync" else asyncio.run(built.evaluate(None))

    assert found is not None and found.error is None
    assert sent == [SENT]
