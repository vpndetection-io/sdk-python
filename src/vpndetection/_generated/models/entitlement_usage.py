from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="EntitlementUsage")


@_attrs_define
class EntitlementUsage:
    """How much of the quota is used. All of your organization's keys share one quota, so this is what they used together.

    Attributes:
        requests (int): The lookups counted since `window_start`, whichever key made them. It can run a few seconds
            behind.
        quota (int): How many lookups the plan includes, or `0` for a plan that includes none.
        hard_limit (int | None): The count at which lookups stop: from there on each one is a `429` without `Retry-
            After`, uncounted. This is the quota itself, or with overage on, the quota and as much more as your overage cap
            pays for. Null means that nothing stops them, since overage is on without a cap.
        window_start (datetime.datetime): When the count in `requests` began.
        window_end (datetime.datetime): When the quota resets, and the count starts again from zero.
    """

    requests: int
    quota: int
    hard_limit: int | None
    window_start: datetime.datetime
    window_end: datetime.datetime
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        requests = self.requests

        quota = self.quota

        hard_limit: int | None
        hard_limit = self.hard_limit

        window_start = self.window_start.isoformat()

        window_end = self.window_end.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "requests": requests,
                "quota": quota,
                "hard_limit": hard_limit,
                "window_start": window_start,
                "window_end": window_end,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        requests = d.pop("requests")

        quota = d.pop("quota")

        def _parse_hard_limit(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        hard_limit = _parse_hard_limit(d.pop("hard_limit"))

        window_start = datetime.datetime.fromisoformat(d.pop("window_start"))

        window_end = datetime.datetime.fromisoformat(d.pop("window_end"))

        entitlement_usage = cls(
            requests=requests,
            quota=quota,
            hard_limit=hard_limit,
            window_start=window_start,
            window_end=window_end,
        )

        entitlement_usage.additional_properties = d
        return entitlement_usage

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
