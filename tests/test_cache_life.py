"""An answer with `cap_reached` true can change as soon as the organization's day, plan or cap
does, so it is cached for a minute at most rather than for the client's TTL. Each hit raises
`quota_exceeded` again."""

from __future__ import annotations

from typing import Any

import pytest
from helpers import ClientFactory, Stub

from vpndetection import VPNDetectionError
from vpndetection._core import Cache

FLAGS: dict[str, dict[str, Any]] = {
    "45.83.91.1": {},
    "45.83.91.2": {"cap_reached": False},
    "45.83.91.3": {"cap_reached": True},
}

CASES = [
    ("45.83.91.1", 3600.0, 3600.0),
    ("45.83.91.2", 3600.0, 3600.0),
    ("45.83.91.3", 3600.0, 60.0),
    ("45.83.91.3", 5.0, 5.0),
    ("45.83.91.1", 5.0, 5.0),
    ("45.83.91.2", 5.0, 5.0),
]


class FakeTimer:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


def stub() -> Stub:
    return Stub({ip: {"body": {"ip": ip, "is_vpn": False, **flags}} for ip, flags in FLAGS.items()})


@pytest.mark.parametrize("how", ["lookup", "lookup_batch"])
@pytest.mark.parametrize(("ip", "ttl", "want"), CASES)
def test_each_answer_is_cached_as_long_as_its_flags_allow(
    make_client: ClientFactory, how: str, ip: str, ttl: float, want: float
) -> None:
    client = make_client(transport=stub().transport)
    timer = FakeTimer()
    cache = Cache(100, ttl, timer=timer)
    client.client._cache = cache

    if how == "lookup" and FLAGS[ip].get("cap_reached") is True:
        with pytest.raises(VPNDetectionError):
            client.lookup(ip)
    elif how == "lookup":
        client.lookup(ip)
    else:
        client.lookup_batch([ip, "45.83.91.1"])

    timer.now += want - 0.01
    assert cache.get((ip, None)) is not None, f"{ip} under a {ttl} s TTL went stale early"
    timer.now += 0.02
    assert cache.get((ip, None)) is None, f"{ip} under a {ttl} s TTL outlived {want} s"


def test_a_capped_answer_is_still_cached_so_a_repeat_raises_again_and_sends_nothing(
    make_client: ClientFactory,
) -> None:
    s = stub()
    client = make_client(transport=s.transport)

    for _ in range(3):
        with pytest.raises(VPNDetectionError) as caught:
            client.lookup("45.83.91.3")
        assert caught.value.kind == "quota_exceeded"
        assert caught.value.result is not None and caught.value.result.cap_reached is True
    assert len(s.calls) == 1, "one request a minute, never one per call"
