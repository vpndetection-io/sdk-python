"""A depth or a term the middleware cannot use is refused where it is configured."""

from __future__ import annotations

import datetime
from typing import Any

import pytest

from vpndetection.middleware import RequestView, bind_selectors, validate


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
    [{"CU": 1}.keys(), {"CU": 1}.values(), (c for c in ["CU"]), b"CU", object()],
    ids=["keys", "values", "generator", "bytes", "object"],
)
def test_a_term_no_answer_can_be_compared_with_is_refused(want: Any) -> None:
    with pytest.raises(TypeError, match="location.country"):
        validate({"location": {"country": want}})


def test_a_date_is_still_a_term() -> None:
    validate({"vpn": {"last_seen": datetime.date(2026, 9, 1)}})
