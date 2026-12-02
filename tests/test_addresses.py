"""What a lookup and a batch take as an address: a string, or an `ipaddress` address, and nothing
else.

6.2.1 took anything. `lookup_batch("8.8.8.8")` sent `ips: ["8", "."]` and answered for those two
strings, `lookup_batch([ip_address("8.8.8.8")])` raised a raw `TypeError` from the JSON encoder
while `lookup(ip_address("8.8.8.8"))` worked, `lookup(3232235777)` and `lookup(123)` answered a
local bogon with no request, and `lookup(None)` sent `GET /None` (measured 2026-12-02).
"""

from __future__ import annotations

import ipaddress
import json
from typing import Any

import httpx
import pytest
from helpers import ClientFactory, Stub

from vpndetection import Result, VPNDetectionError

PUBLIC = "8.8.8.8"
V6 = "2001:4860:4860::8888"

NOT_AN_ADDRESS: dict[str, Any] = {
    "None": None,
    "an int": 123,
    "an int that is an IPv4 address": 3232235777,
    "a float": 8.8,
    "bytes": b"8.8.8.8",
    "a list": ["8.8.8.8"],
    "an object": object(),
    "an interface, which is an address and a mask": ipaddress.ip_interface("8.8.8.8/24"),
}


class Recorder:
    """A transport answering every address as a clean one, keeping each request body."""

    def __init__(self) -> None:
        self.requests: list[httpx.Request] = []
        self.transport = httpx.MockTransport(self._handle)

    def _handle(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if request.url.path == "/batch":
            ips = json.loads(request.content)["ips"]
            results = {ip: {"ip": ip, "is_vpn": False} for ip in ips}
            return httpx.Response(200, json={"results": results, "errors": {}})
        return httpx.Response(200, json={"ip": request.url.path[1:], "is_vpn": False})

    @property
    def paths(self) -> list[str]:
        return [request.url.path for request in self.requests]

    def batched(self) -> list[dict[str, Any]]:
        return [json.loads(request.content) for request in self.requests]


def refused(call: Any) -> VPNDetectionError:
    with pytest.raises(VPNDetectionError) as caught:
        call()
    assert caught.value.kind == "bad_request"
    assert caught.value.retryable is False
    assert caught.value.status is None
    return caught.value


@pytest.mark.parametrize("given", list(NOT_AN_ADDRESS.values()), ids=list(NOT_AN_ADDRESS))
def test_a_lookup_refuses_what_is_not_an_address_and_sends_nothing(
    make_client: ClientFactory, given: Any
) -> None:
    sent = Recorder()
    client = make_client(transport=sent.transport)

    refused(lambda: client.lookup(given))

    assert sent.requests == []


@pytest.mark.parametrize("given", list(NOT_AN_ADDRESS.values()), ids=list(NOT_AN_ADDRESS))
def test_a_batch_refuses_an_entry_that_is_not_an_address_before_sending_any(
    make_client: ClientFactory, given: Any
) -> None:
    sent = Recorder()
    client = make_client(transport=sent.transport)

    refused(lambda: client.lookup_batch([PUBLIC, "1.1.1.1", given]))

    assert sent.requests == [], "the addresses that were fine are not sent either"


@pytest.mark.parametrize(
    "batch", ["8.8.8.8", b"8.8.8.8", bytearray(b"8.8.8.8"), None, 8], ids=lambda b: repr(b)
)
def test_a_batch_refuses_a_string_or_anything_that_is_not_a_list_of_addresses(
    make_client: ClientFactory, batch: Any
) -> None:
    sent = Recorder()
    client = make_client(transport=sent.transport)

    refused(lambda: client.lookup_batch(batch))

    assert sent.requests == []


def test_a_lookup_takes_an_ipaddress_address_as_its_text_and_shares_the_cache(
    make_client: ClientFactory,
) -> None:
    sent = Recorder()
    client = make_client(transport=sent.transport)

    by_object = client.lookup(ipaddress.ip_address(PUBLIC))
    by_text = client.lookup(PUBLIC)
    by_v6 = client.lookup(ipaddress.ip_address(V6))

    assert by_object.ip == by_text.ip == PUBLIC and by_v6.ip == V6
    assert sent.paths == [f"/{PUBLIC}", f"/{V6}"], "the text was answered from the cache"
    assert client.lookup(ipaddress.ip_address("10.0.0.1")).is_bogon is True
    assert client.lookup(ipaddress.ip_address("::ffff:10.0.0.1")).is_bogon is True
    assert len(sent.requests) == 2, "a bogon is answered locally, mapped or not"


def test_a_batch_takes_ipaddress_addresses_keyed_by_their_text(
    make_client: ClientFactory,
) -> None:
    sent = Recorder()
    client = make_client(transport=sent.transport)
    batch = [
        ipaddress.ip_address(PUBLIC),
        "1.1.1.1",
        ipaddress.ip_address(V6),
        PUBLIC,
        ipaddress.ip_address("10.0.0.1"),
        ipaddress.ip_address("::ffff:9.9.9.9"),
    ]

    answers = client.lookup_batch(batch)

    # Python's own spelling of the mapped address: 3.13 prints its IPv4 tail, 3.12.3 hex.
    mapped = str(ipaddress.ip_address("::ffff:9.9.9.9"))
    assert list(answers) == [PUBLIC, "1.1.1.1", V6, "10.0.0.1", mapped]
    assert all(isinstance(answer, Result) for answer in answers.values())
    assert answers["10.0.0.1"].is_bogon is True
    assert sent.batched() == [{"ips": [PUBLIC, "1.1.1.1", V6, "9.9.9.9"]}], (
        "once each, the bogon local, the mapped one as the IPv4 it carries"
    )


def test_a_batch_takes_its_user_agents_keyed_by_an_ipaddress_address_too(
    make_client: ClientFactory,
) -> None:
    sent = Recorder()
    client = make_client(transport=sent.transport)
    agent = "Googlebot/2.1"

    client.lookup_batch(
        [ipaddress.ip_address(PUBLIC), "1.1.1.1"], user_agents={ipaddress.ip_address(PUBLIC): agent}
    )

    assert sent.batched() == [{"ips": [PUBLIC, "1.1.1.1"], "user_agents": {PUBLIC: agent}}]


def test_a_batch_mixing_an_address_object_with_texts_answers_each_as_the_contract_says(
    make_client: ClientFactory,
) -> None:
    stub = Stub({PUBLIC: {"body": {"ip": PUBLIC, "is_vpn": True}}})
    client = make_client(transport=stub.transport)

    answers = client.lookup_batch(
        [ipaddress.ip_address(PUBLIC), "10.0.0.1", "not an address", PUBLIC, "1.1.1.1"]
    )

    assert list(answers) == [PUBLIC, "10.0.0.1", "not an address", "1.1.1.1"]
    assert isinstance(answers[PUBLIC], Result) and answers[PUBLIC].is_vpn is True
    assert isinstance(answers["10.0.0.1"], Result)
    for text in ("not an address", "1.1.1.1"):
        assert isinstance(answers[text], VPNDetectionError), "the API's verdict, per address"
        assert answers[text].kind == "bad_request"
    assert len(stub.calls) == 1
