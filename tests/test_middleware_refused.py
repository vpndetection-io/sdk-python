"""A depth or a term the middleware cannot use is refused where it is configured."""

from __future__ import annotations

import datetime
import functools
import ipaddress
import types
from typing import Any

import httpx
import pytest

from vpndetection import VPNDetection, VPNDetectionError
from vpndetection.middleware import Core, Options, RequestView, bind_selectors, validate


def view(request: object) -> RequestView:
    return RequestView(lambda name: None, lambda: None)


@pytest.mark.parametrize(
    ("depth", "error"),
    [("1", TypeError), (1.5, TypeError), (None, TypeError), (True, TypeError), (-1, ValueError)],
)
def test_a_depth_that_is_no_count_is_refused_where_it_is_set(
    depth: Any, error: type[Exception]
) -> None:
    selectors = bind_selectors(view)

    with pytest.raises(error, match="xff_ip_selector"):
        selectors.xff(depth)


@pytest.mark.parametrize(
    "want",
    [
        {"CU": 1}.keys(),
        {"CU": 1}.values(),
        (c for c in ["CU"]),
        b"CU",
        object(),
        types.MappingProxyType({"code": "CU"}),
    ],
    ids=["keys", "values", "generator", "bytes", "object", "mappingproxy"],
)
def test_a_term_no_answer_can_be_compared_with_is_refused(want: Any) -> None:
    with pytest.raises(TypeError, match="location.country"):
        validate({"location": {"country": want}})


def test_a_date_is_still_a_term() -> None:
    validate({"vpn": {"last_seen": datetime.date(2026, 9, 1)}})


async def a_coroutine(*_: object) -> bool:
    return False


class AsyncCall:
    async def __call__(self, request: object) -> bool:
        return False


@pytest.mark.parametrize(
    "value",
    [a_coroutine, functools.partial(a_coroutine, 1), AsyncCall()],
    ids=["function", "partial", "object"],
)
@pytest.mark.parametrize("name", ["skip", "ip_selector"])
def test_an_async_option_the_core_would_never_await_is_refused(name: str, value: Any) -> None:
    selectors = bind_selectors(view)

    with pytest.raises(TypeError, match=f"{name} must not be async"):
        Core(Options(api_key="k_1", **{name: value}), selectors.default)


def test_printing_a_middleware_shows_neither_the_key_nor_a_password() -> None:
    options: Options[Any] = Options(api_key="k_secret", base_url="https://bob:hunter2@h.example")
    core = Core(options, bind_selectors(view).default)

    for printed in (repr(options), repr(core._options), repr(vars(core))):
        assert "k_secret" not in printed and "hunter2" not in printed


@pytest.mark.parametrize("address", ["9.9.9.9", "2606:4700:4700::1111"])
def test_a_selector_returning_an_interface_is_reported(address: str) -> None:
    sent: list[str] = []
    warnings: list[str] = []

    def serve(request: httpx.Request) -> httpx.Response:
        sent.append(request.url.path)
        return httpx.Response(200, json={"ip": address})

    interface = ipaddress.ip_interface(address)
    with VPNDetection("k_1", transport=httpx.MockTransport(serve)) as client:
        options: Options[None] = Options(client=client, fail_closed=True, on_warn=warnings.append)
        found = Core(options, lambda _: interface).evaluate(None)
    assert found is not None and found.blocked
    assert isinstance(found.error, VPNDetectionError) and found.error.kind == "bad_request"
    assert sent == []
    assert any("ip_selector" in line and type(interface).__name__ in line for line in warnings)
