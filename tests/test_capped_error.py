"""A capped answer raises `CappedAnswerError`, a `VPNDetectionError`.

From 6.1.0 the `quota_exceeded` an answer with `cap_reached` true raises is a subclass of
`VPNDetectionError`, so a catch can name it, and every `except VPNDetectionError` and every
check on `kind` still holds. Every other `quota_exceeded`, a 429's, stays the bare error.
`test_capped.py` pins what the error carries; these pin which type carries it.
"""

from __future__ import annotations

from typing import Any

import httpx
import pytest
from helpers import ClientFactory, Stub

import vpndetection
from vpndetection import Result, VPNDetectionError

IP = "146.70.116.130"
OTHER = "1.1.1.1"
MESSAGE = "the organization's lookups with every field are used; this answer has the basics"

CAPPED: dict[str, Any] = {
    "ip": IP,
    "is_relay": False,
    "is_tor": False,
    "asn": {
        "asn": 9009,
        "name": "M247 Europe SRL",
        "domain": "m247global.com",
        "prefix": "146.70.116.0/24",
        "country": "US",
        "rpki_status": "valid",
    },
    "cap_reached": True,
}
FULL: dict[str, Any] = {"ip": OTHER, "is_vpn": True, "cap_reached": False}


def _assert_capped(err: BaseException) -> None:
    """What every capped error is, however it was reached."""
    assert isinstance(err, VPNDetectionError)
    assert (err.kind, err.status, err.retryable) == ("quota_exceeded", 200, False)
    assert str(err) == MESSAGE and err.retry_after_seconds is None
    assert isinstance(err.result, Result) and err.result.cap_reached is True
    assert err.result.ip == IP and err.result.raw == CAPPED
    assert type(err) is vpndetection.CappedAnswerError
    assert isinstance(err, vpndetection.CappedAnswerError)
    assert repr(err).startswith("CappedAnswerError(kind='quota_exceeded', status=200")


def _lookup(client: Any, call: str) -> BaseException:
    """What `lookup` or `my_ip` raises, caught as the base error a caller catches today."""
    try:
        getattr(client, call)(*([IP] if call == "lookup" else []))
    except VPNDetectionError as err:
        return err
    raise AssertionError(f"{call} returned an answer")


def test_the_error_is_exported_from_the_package_root_as_a_vpndetection_error() -> None:
    assert "CappedAnswerError" in vpndetection.__all__
    assert issubclass(vpndetection.CappedAnswerError, VPNDetectionError)


@pytest.mark.parametrize("call", ["lookup", "my_ip"])
def test_a_capped_lookup_raises_the_capped_answer_error(
    make_client: ClientFactory, call: str
) -> None:
    def serve(_: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=CAPPED)

    client = make_client(transport=httpx.MockTransport(serve), cache=False, api_key="k")

    _assert_capped(_lookup(client, call))


def test_a_capped_entry_is_a_capped_answer_error_and_the_rest_of_the_batch_returns(
    make_client: ClientFactory,
) -> None:
    stub = Stub({IP: {"body": CAPPED}, OTHER: {"body": FULL}})
    client = make_client(transport=stub.transport, cache=False, api_key="k")

    got = client.lookup_batch([IP, OTHER])

    _assert_capped(got[IP])
    assert isinstance(got[OTHER], Result)


def test_a_cache_hit_raises_the_capped_answer_error_again(make_client: ClientFactory) -> None:
    stub = Stub({IP: {"body": CAPPED}})
    client = make_client(transport=stub.transport, api_key="k")

    first = _lookup(client, "lookup")
    second = _lookup(client, "lookup")

    _assert_capped(first)
    _assert_capped(second)
    assert len(stub.calls) == 1, "the second was the cache's"
    _assert_capped(client.lookup_batch([IP])[IP])
    assert len(stub.calls) == 1, "and so was the batch entry"


def test_a_batch_entry_the_cache_holds_is_a_capped_answer_error_for_a_later_lookup(
    make_client: ClientFactory,
) -> None:
    stub = Stub({IP: {"body": CAPPED}})
    client = make_client(transport=stub.transport, api_key="k")

    _assert_capped(client.lookup_batch([IP])[IP])
    _assert_capped(_lookup(client, "lookup"))
    assert len(stub.calls) == 1


def test_a_catch_of_the_capped_error_reads_the_basics_with_no_none_to_check(
    make_client: ClientFactory,
) -> None:
    stub = Stub({IP: {"body": CAPPED}})
    client = make_client(transport=stub.transport, api_key="k")

    with pytest.raises(vpndetection.CappedAnswerError) as caught:
        client.lookup(IP)

    assert caught.value.result.cap_reached is True, "typed as the answer, never None"


def test_a_429s_quota_exceeded_stays_the_bare_error(make_client: ClientFactory) -> None:
    stub = Stub({IP: {"status": 429, "body": {"error": "request allowance exceeded"}}})
    client = make_client(transport=stub.transport, retries=2, api_key="k")

    err = _lookup(client, "lookup")

    assert type(err) is VPNDetectionError
    assert isinstance(err, VPNDetectionError) and err.kind == "quota_exceeded"
    assert err.result is None and err.status == 429
    entry = client.lookup_batch([IP])[IP]
    assert type(entry) is VPNDetectionError and entry.kind == "quota_exceeded"
