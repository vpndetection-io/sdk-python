"""What the middleware does with an option it cannot use.

Through 6.3.0 a `skip` or an `ip_selector` that was no function (a string, a number, a list)
built the middleware and then raised `TypeError` out of every request it saw, in Django, Flask and
FastAPI alike (measured 2026-12-13). A request must never fail because the middleware could not
judge it: what cannot be called is refused where the middleware is built.
"""

from __future__ import annotations

from typing import Any

import pytest

from vpndetection.middleware import AsyncCore, Core, Options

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
