"""Text that is no IP address is refused before anything is sent: the address is a path of its
own on the API, so `lookup("myip")` answered for the caller's own address through 6.4.0.
"""

from __future__ import annotations

from typing import Any

import httpx
import pytest
from helpers import TESTDATA, ClientFactory

from vpndetection import VPNDetectionError

NOT_ADDRESSES: dict[str, Any] = TESTDATA["notAddresses"]


@pytest.mark.parametrize("text", NOT_ADDRESSES["texts"], ids=repr)
def test_corpus_text_that_is_no_address_is_refused_with_nothing_sent(
    make_client: ClientFactory, text: str
) -> None:
    sent: list[str] = []

    def serve(request: httpx.Request) -> httpx.Response:
        sent.append(request.url.path)
        return httpx.Response(200, json={"ip": "45.83.91.1", "is_vpn": True})

    client = make_client(transport=httpx.MockTransport(serve))
    expect = NOT_ADDRESSES["expect"]

    with pytest.raises(VPNDetectionError) as refused:
        client.lookup(text)

    err = refused.value
    assert (err.kind, err.retryable, err.status) == (expect["kind"], expect["retryable"], None)
    # The whole message, so it can hold none of the text, which a visitor may have written.
    assert str(err) == expect["message"]
    assert len(sent) == expect["requests"]


def test_a_zoned_public_ipv6_address_is_still_sent_as_passed(make_client: ClientFactory) -> None:
    zoned = "2606:4700:4700::1111%eth0"
    sent: list[str] = []

    def serve(request: httpx.Request) -> httpx.Response:
        sent.append(request.url.path)
        return httpx.Response(200, json={"ip": zoned, "is_vpn": False})

    assert make_client(transport=httpx.MockTransport(serve)).lookup(zoned).ip == zoned
    assert sent == [f"/{zoned}"]
