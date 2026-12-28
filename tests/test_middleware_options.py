"""What the middleware does with an option it cannot use.

Through 6.3.0 a `skip` or an `ip_selector` that was no function (a string, a number, a list)
built the middleware and then raised `TypeError` out of every request it saw, in Django, Flask and
FastAPI alike (measured 2026-12-13). A request must never fail because the middleware could not
judge it: what cannot be called is refused where the middleware is built.
"""

from __future__ import annotations

import asyncio
import ipaddress
import logging
from typing import Any

import pytest

from vpndetection import AsyncVPNDetection, VPNDetection, VPNDetectionError
from vpndetection.middleware import AsyncCore, Core, Lookup, Options

NOT_CALLABLE: dict[str, Any] = {
    "a string": "x-forwarded-for",
    "an int": 5,
    "True": True,
    "False": False,
    "zero": 0,
    "an empty string": "",
    "a list": [],
    "a dict": {"skip": True},
}


class Req:
    """The least a framework can offer, so the core is exercised without one."""

    def __init__(self, ip: str | None = "9.9.9.9") -> None:
        self.ip = ip


def default_selector(request: Req) -> str | None:
    return request.ip


@pytest.mark.parametrize("name", ["skip", "ip_selector"])
@pytest.mark.parametrize("value", list(NOT_CALLABLE.values()), ids=list(NOT_CALLABLE))
def test_a_skip_or_a_selector_that_cannot_be_called_is_refused_where_it_is_built(
    name: str, value: Any
) -> None:
    options: Options[Req] = Options(**{name: value})
    for core in (Core, AsyncCore):
        with pytest.raises(TypeError, match=f"{name} must be callable"):
            core(options, default_selector)


@pytest.mark.parametrize("name", ["skip", "ip_selector"])
def test_a_function_or_nothing_builds(name: str) -> None:
    for core in (Core, AsyncCore):
        for value in (None, lambda _request: None):
            built: dict[str, Any] = {name: value}
            core(Options(**built), default_selector)


def _evaluated(flavor: str, options: Options[Req], request: Req) -> Lookup | None:
    if flavor == "sync":
        return Core(options, default_selector).evaluate(request)
    return asyncio.run(AsyncCore(options, default_selector).evaluate(request))


@pytest.mark.parametrize("flavor", ["sync", "async"])
def test_a_skip_that_answers_a_coroutine_skips_nobody_and_warns(flavor: str) -> None:
    async def claims(_: Req) -> bool:
        return True

    warnings: list[str] = []
    skip: Any = lambda request: claims(request)
    options: Options[Req] = Options(
        skip=skip, block_condition={"is_vpn": True}, on_warn=warnings.append
    )
    lookup = _evaluated(flavor, options, Req("10.0.0.1"))

    assert lookup is not None and lookup.ip == "10.0.0.1", "the request is looked up"
    assert any("skip answered an awaitable" in line for line in warnings), warnings


@pytest.mark.parametrize("flavor", ["sync", "async"])
def test_a_selector_that_answers_a_coroutine_resolves_no_address(flavor: str) -> None:
    async def address(request: Req) -> str | None:
        return request.ip

    selector: Any = lambda request: address(request)
    options: Options[Req] = Options(ip_selector=selector)
    lookup = _evaluated(flavor, options, Req())

    assert lookup is not None and lookup.result is None
    assert isinstance(lookup.error, VPNDetectionError) and lookup.error.kind == "bad_request"


@pytest.mark.parametrize("fail_closed", [False, True], ids=["fail-open", "fail-closed"])
@pytest.mark.parametrize("flavor", ["sync", "async"])
def test_a_lookup_that_raises_anything_else_is_logged_once_a_minute(
    flavor: str, fail_closed: bool, caplog: pytest.LogCaptureFixture
) -> None:
    client: Any = VPNDetection() if flavor == "sync" else AsyncVPNDetection()
    if flavor == "sync":
        client.close()
    else:
        asyncio.run(client.aclose())
    options: Options[Req] = Options(client=client, fail_closed=fail_closed)
    built: Any = (Core if flavor == "sync" else AsyncCore)(options, default_selector)

    with caplog.at_level(logging.ERROR, logger="vpndetection"):
        for _ in range(3):
            found = (
                built.evaluate(Req()) if flavor == "sync" else asyncio.run(built.evaluate(Req()))
            )
            assert found is not None and found.blocked is fail_closed
            assert type(found.error) is RuntimeError

    [line] = [record.getMessage() for record in caplog.records]
    assert "a lookup raised RuntimeError" in line
    assert ("refused" if fail_closed else "let through") in line
    assert "9.9.9.9" not in line and "closed." not in line


@pytest.mark.parametrize("flavor", ["sync", "async"])
def test_a_selector_may_answer_an_ipaddress_address(flavor: str) -> None:
    selector: Any = lambda request: ipaddress.ip_address(request.ip)
    options: Options[Req] = Options(ip_selector=selector)

    lookup = _evaluated(flavor, options, Req("10.0.0.1"))

    assert lookup is not None and lookup.ip == "10.0.0.1"
    assert lookup.result is not None and lookup.result.is_bogon
