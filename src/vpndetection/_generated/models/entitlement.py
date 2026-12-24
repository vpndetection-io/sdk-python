from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar
from uuid import UUID

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.entitlement_apikey import EntitlementApikey
    from ..models.entitlement_plan import EntitlementPlan
    from ..models.entitlement_usage import EntitlementUsage


T = TypeVar("T", bound="Entitlement")


@_attrs_define
class Entitlement:
    """What is behind an API key: its organization, its plan, and how much of the quota is used.

    Attributes:
        org_id (UUID): The ID of the organization the key belongs to.
        apikey (EntitlementApikey): The key you asked with. Its value isn't repeated here: `id` is what tells one key
            from another.
        plan (EntitlementPlan): The plan your organization is on.
        usage (EntitlementUsage): How much of the quota is used. All of your organization's keys share one quota, so
            this is what they used together.
    """

    org_id: UUID
    apikey: EntitlementApikey
    plan: EntitlementPlan
    usage: EntitlementUsage
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        org_id = str(self.org_id)

        apikey = self.apikey.to_dict()

        plan = self.plan.to_dict()

        usage = self.usage.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "org_id": org_id,
                "apikey": apikey,
                "plan": plan,
                "usage": usage,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.entitlement_apikey import EntitlementApikey
        from ..models.entitlement_plan import EntitlementPlan
        from ..models.entitlement_usage import EntitlementUsage

        d = dict(src_dict)
        org_id = UUID(d.pop("org_id"))

        apikey = EntitlementApikey.from_dict(d.pop("apikey"))

        plan = EntitlementPlan.from_dict(d.pop("plan"))

        usage = EntitlementUsage.from_dict(d.pop("usage"))

        entitlement = cls(
            org_id=org_id,
            apikey=apikey,
            plan=plan,
            usage=usage,
        )

        entitlement.additional_properties = d
        return entitlement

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
