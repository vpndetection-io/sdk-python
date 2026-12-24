"""Deciding whether an answer is worth blocking.

The condition is written in the shape of a `Result` and keyed by the same names the
API uses, so what you write here reads like what you get back.
"""

from __future__ import annotations

import dataclasses
import decimal
import math
import numbers
from collections.abc import Mapping
from typing import Any

__all__ = [
    "BlockCondition",
    "Conditions",
    "constraint_count",
    "matches",
    "missing_members",
    "validate",
]

#: What makes a request worth blocking. Only the members you name are considered, and
#: they must all hold.
#:
#: A value may be a scalar (equality, strings without regard to case), a list meaning
#: any-of, a dict of ``gte``/``gt``/``lte``/``lt`` bounding a number, or a nested
#: condition. A member set to ``False`` or ``None`` is ignored entirely - a condition
#: states the positive signals you act on, so there is no way to write "block when this
#: is false", which would otherwise read as blocking everybody. A limit of ``None`` in a
#: bound is unset, and a bound needs one limit that is a number::
#:
#:     {"is_vpn": True}
#:     {"is_vpn": True, "vpn": {"provider": "nordvpn"}}
#:     {"is_resproxy": True, "resproxy": {"hits": {"gte": 5}}}
#:     {"vpn": {"confidence": ["high", "medium"]}}
BlockCondition = dict[str, Any]

#: One condition, or a list (or tuple) of them meaning any one blocking is enough.
Conditions = BlockCondition | list[BlockCondition] | tuple[BlockCondition, ...]

_BOUND_KEYS = frozenset({"gte", "gt", "lte", "lt"})


def matches(condition: Conditions, result: Any) -> bool:
    """Whether an answer satisfies the condition, and should therefore be blocked."""
    for one in _as_list(condition):
        if _matches_object(one, result):
            return True
    return False


def missing_members(condition: Conditions, result: Any) -> list[str]:
    """The members a condition names that this answer did not carry: a top-level member,
    ``is_vpn`` among them, or a paid one inside an object every plan gets, by its path
    (``asn.type``).

    A field your plan does not include is absent rather than false, so a condition
    naming one can never match and the block would silently never fire. Gating is per
    top-level member, so a detail object present but empty is a real answer meaning the
    flag is false, not a plan gap. A member an answer leaves out, ``is_vpn`` and ``asn.type``
    among them, reads ``None`` and is reported, so a condition on it is a plan gap there.

    A locally answered bogon needs no special case: it is synthesized in the widest
    shape, so every member is present and nothing reads as missing.
    """
    missing: list[str] = []
    for one in _as_list(condition):
        _collect_missing(one, result, "", missing)
    return missing


def validate(condition: Conditions | None) -> None:
    """Refuse a condition that constrains nothing or is no mapping, an empty list of them, and a
    limit or a term no answer can be compared with.

    Ignoring ``False`` means ``{"is_vpn": False}`` and ``{}`` have no terms left to
    satisfy, so they would match every answer and block all traffic. Nobody writes that
    on purpose, and failing when the middleware is built beats discovering it in
    production. An empty list is the opposite mistake: it matches nothing, so the
    middleware built with one is configured to block and never does, which ``None`` says
    plainly.

    A bound's limit that is no number (NaN, text, a bool, a list or an object) is refused, and
    so is a bound with no limit set: a NaN limit held for every answer carrying the member, and
    text raised on every request. A NaN given as a term equals no answer. A limit of ``None``
    is unset.
    """
    if condition is None:
        return
    if isinstance(condition, list | tuple) and not condition:
        raise ValueError(
            "vpndetection: an empty list of block conditions blocks nothing; leave "
            "block_condition as None to only enrich the request, or list the conditions to "
            "block on"
        )
    for one in _as_list(condition):
        if constraint_count(one) == 0:
            raise ValueError(
                f"vpndetection: block condition {one!r} constrains nothing, which would "
                "block every request; a member set to False or None is ignored, so state "
                "the positive signals you act on"
            )
        if not isinstance(one, Mapping):
            raise TypeError(
                f"vpndetection: block condition {one!r} is no mapping of members to the values "
                'that block, such as {"is_vpn": True}; a list of them blocks on any one'
            )
        for member, want in one.items():
            _check_term(want, str(member))


def _check_term(want: Any, path: str) -> None:
    """Refuse what no answer can be compared with under `path`, naming it: a bound's limit that
    is no number, a bound with no limit and a NaN."""
    if isinstance(want, dict) and _is_bound(want):
        limits = _limits(want)
        if not limits:
            raise ValueError(
                f"vpndetection: block condition {path} is a bound with no limit; give gte, gt, "
                "lte or lt a number"
            )
        for side, limit in limits.items():
            if not _is_number(limit):
                got = "NaN" if _is_nan(limit) else type(limit).__name__
                raise ValueError(
                    f"vpndetection: block condition {path}.{side} must be a number, not {got}"
                )
    elif isinstance(want, Mapping):
        for member, inner in want.items():
            _check_term(inner, f"{path}.{member}")
    elif isinstance(want, (list, tuple, set, frozenset)):
        for entry in want:
            _check_term(entry, path)
    elif _is_nan(want):
        raise ValueError(f"vpndetection: block condition {path} is NaN, which no answer equals")


def _is_number(value: Any) -> bool:
    """A real number, a ``Decimal`` included, and never a bool or a NaN."""
    real = isinstance(value, (numbers.Real, decimal.Decimal)) and not isinstance(value, bool)
    return real and not _is_nan(value)


def _is_nan(value: Any) -> bool:
    if isinstance(value, decimal.Decimal):
        return value.is_nan()
    # A rational is never NaN, and one past a float's range would not convert.
    if not isinstance(value, numbers.Real) or isinstance(value, numbers.Rational):
        return False
    return math.isnan(value)


def _limits(bound: dict[str, Any]) -> dict[str, Any]:
    """The limits a bound sets: one of ``None`` is unset."""
    return {side: limit for side, limit in bound.items() if limit is not None}


def constraint_count(condition: Any) -> int:
    """How many leaf constraints a condition actually carries."""
    if condition is None or condition is False:
        return 0
    if isinstance(condition, dict):
        if _is_bound(condition):
            return 1
        return sum(constraint_count(value) for value in condition.values())
    if isinstance(condition, (list, tuple, set, frozenset)):
        return sum(constraint_count(entry) for entry in condition)
    return 1


def _as_list(condition: Conditions) -> list[BlockCondition]:
    if isinstance(condition, list | tuple):
        return list(condition)
    return [condition]


def _collect_missing(
    condition: BlockCondition, value: Any, prefix: str, missing: list[str]
) -> None:
    for member, want in condition.items():
        if constraint_count(want) == 0:
            continue
        path = f"{prefix}{member}"
        got = getattr(value, member, None)
        if _left_out(value, member) or (not prefix and got is None):
            if path not in missing:
                missing.append(path)
            continue
        if isinstance(want, dict) and not _is_bound(want) and _is_record(got):
            _collect_missing(want, got, f"{path}.", missing)


def _is_record(value: Any) -> bool:
    return dataclasses.is_dataclass(value) and not isinstance(value, type)


def _left_out(value: Any, member: str) -> bool:
    """Whether a member inside an object every plan gets, one the type marks as held
    (``asn.type``), is absent from the answer: it reads ``None``, where a served one is a
    string. A top-level member that is ``None`` is reported by ``_collect_missing`` itself."""
    held = getattr(value, "__dataclass_fields__", {}).get(member)
    return held is not None and bool(held.metadata.get("held")) and getattr(value, member) is None


def _matches_object(condition: BlockCondition, value: Any) -> bool:
    for member, want in condition.items():
        if constraint_count(want) == 0:
            continue
        got = getattr(value, member, None)
        if not _matches_value(want, got):
            return False
    return True


def _matches_value(want: Any, got: Any) -> bool:
    """Whether one value satisfies one want.

    An ABSENT member arrives here as ``None``, which is exactly what "not in your plan"
    looks like. Every branch below must therefore reject it, which is what makes an
    unserved member fail a match rather than pass it. A new branch that does not would
    silently let a member nobody was served block a request.

    A member the answer holds as a list (``pubproxy.protocols``, the ``web`` rows)
    matches when any one element does, so an object term is a partial match on a
    single element, never spread across several.
    """
    if isinstance(got, (list, tuple)):
        return any(_matches_value(want, element) for element in got)
    if isinstance(want, (list, tuple, set, frozenset)):
        # An entry with no term (a `None`, or a mapping of them) is no choice: read as a
        # condition it would match anything, so one unset setting would block everybody.
        return any(_matches_value(entry, got) for entry in want if constraint_count(entry))
    if isinstance(want, dict):
        if _is_bound(want):
            return _matches_bound(want, got)
        return _matches_object(want, got)
    if isinstance(want, str) and isinstance(got, str):
        # Providers are lowercase slugs on the wire and a caller should not have to
        # know that, so a string compares without case.
        return want.casefold() == got.casefold()
    if isinstance(want, bool) or isinstance(got, bool):
        return want is got
    return bool(want == got)


def _matches_bound(bound: dict[str, Any], got: Any) -> bool:
    limits = _limits(bound)
    if not limits or isinstance(got, bool) or not isinstance(got, (int, float)):
        return False
    if "gte" in limits and got < limits["gte"]:
        return False
    if "gt" in limits and got <= limits["gt"]:
        return False
    if "lte" in limits and got > limits["lte"]:
        return False
    return not ("lt" in limits and got >= limits["lt"])


def _is_bound(value: dict[str, Any]) -> bool:
    return len(value) > 0 and _BOUND_KEYS.issuperset(value)
