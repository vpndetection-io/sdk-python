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
import time
from typing import Any

import pytest
from helpers import TESTDATA, Stub

from vpndetection import AsyncVPNDetection, VPNDetection, VPNDetectionError
from vpndetection.middleware import AsyncCore, Core, Guard, Lookup, Options
from vpndetection.models import to_result

PUBLIC_IP = "45.83.91.1"
FREE = next(c for c in TESTDATA["lookup"] if c["name"] == "free-location-asn")["body"]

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


def _lines(caplog: pytest.LogCaptureFixture) -> list[str]:
    return [record.getMessage() for record in caplog.records if record.name == "vpndetection"]


@pytest.mark.parametrize("wrapped", [False, True], ids=["async def", "a lambda around one"])
def test_an_async_on_warn_loses_no_line_on_the_sync_core(
    wrapped: bool, caplog: pytest.LogCaptureFixture
) -> None:
    async def sink(message: str) -> None:
        pass

    on_warn: Any = (lambda message: sink(message)) if wrapped else sink
    core: Core[Req] = Core(Options(on_warn=on_warn), lambda request: request.ip)

    with caplog.at_level(logging.WARNING, logger="vpndetection"):
        core.evaluate(Req(None))
        core.evaluate(Req("10.0.0.1"))

    lines = _lines(caplog)
    assert any("no API key" not in line and "could not resolve" in line for line in lines), lines
    assert any("as 10.0.0.1, which is not a public address" in line for line in lines), lines
    assert sum("on_warn must be a plain function" in line for line in lines) == 1, lines


def test_the_async_core_awaits_an_async_on_warn(caplog: pytest.LogCaptureFixture) -> None:
    said: list[str] = []

    async def sink(message: str) -> None:
        await asyncio.sleep(0)
        said.append(message)

    async def main() -> None:
        stub = Stub({PUBLIC_IP: {"status": 500, "body": {"error": "down"}}})
        async with AsyncVPNDetection(
            "k_1", cache=False, retries=0, transport=stub.transport
        ) as client:
            on_warn: Any = sink
            core: AsyncCore[Req] = AsyncCore(
                Options(client=client, on_warn=on_warn), default_selector
            )
            await core.evaluate(Req(None))
            assert len(said) == 1 and "could not resolve" in said[0], said
            await core.evaluate(Req(PUBLIC_IP))
            assert len(said) == 2 and "a lookup raised server_error" in said[1], said

    with caplog.at_level(logging.WARNING, logger="vpndetection"):
        asyncio.run(main())

    assert _lines(caplog) == []


def test_the_async_core_logs_what_it_says_while_it_is_built(
    caplog: pytest.LogCaptureFixture,
) -> None:
    said: list[str] = []

    async def sink(message: str) -> None:
        said.append(message)

    on_warn: Any = sink
    with caplog.at_level(logging.WARNING, logger="vpndetection"):
        AsyncCore(Options(on_warn=on_warn), default_selector)

    lines = _lines(caplog)
    assert "no API key is set" in lines[0] and "on_warn must be a plain function" in lines[1]
    assert len(lines) == 2 and said == []


def test_an_async_on_warn_that_raises_does_not_fail_the_request(
    caplog: pytest.LogCaptureFixture,
) -> None:
    async def sink(message: str) -> None:
        raise RuntimeError("the warning sink is down")

    async def main() -> Lookup | None:
        on_warn: Any = sink
        core: AsyncCore[Req] = AsyncCore(Options(api_key="k_1", on_warn=on_warn), lambda _: None)
        return await core.evaluate(Req())

    with caplog.at_level(logging.WARNING, logger="vpndetection"):
        lookup = asyncio.run(main())

    assert lookup is not None and lookup.blocked is False
    assert "could not resolve a client address" in caplog.text
    assert "the warning sink is down" in caplog.text


def test_an_async_on_warn_on_a_guard_loses_no_line(caplog: pytest.LogCaptureFixture) -> None:
    async def sink(message: str) -> None:
        pass

    on_warn: Any = sink
    guard = Guard({"asn": {"type": "hosting"}}, on_warn=on_warn)

    with caplog.at_level(logging.WARNING, logger="vpndetection"):
        guard.blocks(Lookup(blocked=False, ip=PUBLIC_IP, result=to_result(FREE)))

    assert "asn.type" in caplog.text and "on_warn must be a plain function" in caplog.text


def test_an_on_warn_that_schedules_its_own_task_is_left_to_it(
    caplog: pytest.LogCaptureFixture,
) -> None:
    said: list[str] = []
    tasks: list[asyncio.Task[None]] = []

    async def send(message: str) -> None:
        said.append(message)

    def on_warn(message: str) -> Any:
        tasks.append(asyncio.ensure_future(send(message)))
        return tasks[-1]

    async def main() -> None:
        core: AsyncCore[Req] = AsyncCore(Options(api_key="k_1", on_warn=on_warn), lambda _: None)
        await core.evaluate(Req())
        await asyncio.gather(*tasks)

    with caplog.at_level(logging.WARNING, logger="vpndetection"):
        asyncio.run(main())

    assert len(said) == 1 and _lines(caplog) == []


@pytest.mark.parametrize("how", ["stuck", "cancels itself"])
def test_an_async_on_warn_that_never_delivers_neither_holds_nor_fails_the_request(
    how: str, caplog: pytest.LogCaptureFixture
) -> None:
    async def sink(message: str) -> None:
        if how == "stuck":
            await asyncio.Event().wait()
        raise asyncio.CancelledError

    async def main() -> Lookup | None:
        on_warn: Any = sink
        core: AsyncCore[Req] = AsyncCore(
            Options(api_key="k_1", timeout=0.05, on_warn=on_warn), lambda _: None
        )
        return await asyncio.wait_for(core.evaluate(Req()), 5)

    with caplog.at_level(logging.WARNING, logger="vpndetection"):
        lookup = asyncio.run(main())

    assert lookup is not None and lookup.blocked is False
    assert "could not resolve a client address" in caplog.text


def test_a_request_canceled_while_an_async_on_warn_runs_stays_canceled(
    caplog: pytest.LogCaptureFixture,
) -> None:
    async def sink(message: str) -> None:
        await asyncio.Event().wait()

    async def main() -> bool:
        on_warn: Any = sink
        core: AsyncCore[Req] = AsyncCore(Options(api_key="k_1", on_warn=on_warn), lambda _: None)
        request = asyncio.ensure_future(core.evaluate(Req()))
        await asyncio.sleep(0.05)
        request.cancel()
        await asyncio.wait([request])
        return request.cancelled()

    with caplog.at_level(logging.WARNING, logger="vpndetection"):
        assert asyncio.run(main()) is True

    assert "could not resolve a client address" in caplog.text


def test_lines_waiting_for_a_stuck_on_warn_share_one_timeout(
    caplog: pytest.LogCaptureFixture,
) -> None:
    async def sink(message: str) -> None:
        await asyncio.Event().wait()

    async def main() -> float:
        on_warn: Any = sink
        core: AsyncCore[Req] = AsyncCore(
            Options(api_key="k_1", timeout=0.5, on_warn=on_warn, skip=lambda _: True),
            default_selector,
        )
        for message in ("first", "second", "third"):
            core._warn(message)
        started = time.monotonic()
        await core.evaluate(Req())
        return time.monotonic() - started

    with caplog.at_level(logging.WARNING, logger="vpndetection"):
        held = asyncio.run(main())

    assert held < 1.2, held
    assert all(message in _lines(caplog) for message in ("first", "second", "third"))
