"""An async `on_warn`'s lines belong to the request that said them: a core is one instance for
a whole application, so one list for them all let a request be held by another's line, and two
threads take the same one."""

from __future__ import annotations

import asyncio
from typing import Any

import httpx
from helpers import TESTDATA

from vpndetection import AsyncVPNDetection
from vpndetection.middleware import AsyncCore, Options

FREE = next(c for c in TESTDATA["lookup"] if c["name"] == "required-only-not-vpn")["body"]


def address(request: str) -> str:
    return request


def test_a_request_is_held_by_its_own_lines_alone() -> None:
    async def main() -> None:
        looking = asyncio.Event()
        release = asyncio.Event()
        awaited_by: list[asyncio.Task[Any] | None] = []

        async def serve(request: httpx.Request) -> httpx.Response:
            if request.url.path == "/9.9.9.9":
                looking.set()
                await release.wait()
            return httpx.Response(200, json={**FREE, "ip": request.url.path[1:]})

        async def warn(message: str) -> None:
            awaited_by.append(asyncio.current_task())

        async def yes() -> bool:
            return True

        # Warned of before the first request's lookup, so its line waits while that runs.
        skip: Any = lambda ip: yes() if ip == "9.9.9.9" else False
        async with AsyncVPNDetection("k_1", transport=httpx.MockTransport(serve)) as client:
            core: AsyncCore[str] = AsyncCore(
                Options(client=client, skip=skip, on_warn=warn), address
            )
            first = asyncio.ensure_future(core.evaluate("9.9.9.9"))
            await looking.wait()
            await core.evaluate("8.8.8.8")
            assert awaited_by == [], "another request was handed the first one's line"
            release.set()
            await first
            assert awaited_by == [first]

    asyncio.run(main())
