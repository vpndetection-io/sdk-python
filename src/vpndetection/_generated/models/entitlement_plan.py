from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.entitlement_plan_tier import EntitlementPlanTier

T = TypeVar("T", bound="EntitlementPlan")


@_attrs_define
class EntitlementPlan:
    """The plan your organization is on.

    Attributes:
        key (str): The plan's own ID, and `free` for the free plan. It never changes and is never used again for another
            plan, so this is the one to compare in code. A plan that is sold at several quotas has a key for each, under one
            `name`. Example: starter_4.
        name (str): The plan's name, as the site and the console write it, to show to people. It can change, where `key`
            never does. Example: Starter.
        tier (EntitlementPlanTier): Which fields your lookups are answered with. These four are all there will be, so a
            plan that comes out later has one of them. Every field by plan: https://docs.vpndetection.io/api#what-each-plan-
            answers
    """

    key: str
    name: str
    tier: EntitlementPlanTier
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        key = self.key

        name = self.name

        tier = self.tier.value

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "key": key,
                "name": name,
                "tier": tier,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        key = d.pop("key")

        name = d.pop("name")

        tier = EntitlementPlanTier(d.pop("tier"))

        entitlement_plan = cls(
            key=key,
            name=name,
            tier=tier,
        )

        entitlement_plan.additional_properties = d
        return entitlement_plan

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
