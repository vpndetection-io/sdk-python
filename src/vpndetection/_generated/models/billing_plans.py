from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.billing_org_plan import BillingOrgPlan
    from ..models.billing_plan import BillingPlan
    from ..models.billing_scheduled_plan import BillingScheduledPlan


T = TypeVar("T", bound="BillingPlans")


@_attrs_define
class BillingPlans:
    """Your plan, and what else you can choose.

    Attributes:
        rc (str): `SUCCESS`, or a code for what went wrong.
        currency (str): What every amount is in, as a three-letter code.
        current (BillingOrgPlan): The plan you have.
        scheduled (BillingScheduledPlan): A change you've already made.
        blocked_by (None | str): Why there's nothing to pay for right now. Every `payment_url` is `null` then.

            - `BILLING`: someone who manages your billing should open Billing in the console,
              which says what it needs.
            - `MANAGED`: we set your plan, or you bought it in a marketplace.

            `null` means the links work. We may add other reasons.
        plans (list[BillingPlan]): Every plan you can buy. The free one isn't here.
    """

    rc: str
    currency: str
    current: BillingOrgPlan
    scheduled: BillingScheduledPlan
    blocked_by: None | str
    plans: list[BillingPlan]
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        rc = self.rc

        currency = self.currency

        current = self.current.to_dict()

        scheduled = self.scheduled.to_dict()

        blocked_by: None | str
        blocked_by = self.blocked_by

        plans = []
        for plans_item_data in self.plans:
            plans_item = plans_item_data.to_dict()
            plans.append(plans_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "rc": rc,
                "currency": currency,
                "current": current,
                "scheduled": scheduled,
                "blocked_by": blocked_by,
                "plans": plans,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.billing_org_plan import BillingOrgPlan
        from ..models.billing_plan import BillingPlan
        from ..models.billing_scheduled_plan import BillingScheduledPlan

        d = dict(src_dict)
        rc = d.pop("rc")

        currency = d.pop("currency")

        current = BillingOrgPlan.from_dict(d.pop("current"))

        scheduled = BillingScheduledPlan.from_dict(d.pop("scheduled"))

        def _parse_blocked_by(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        blocked_by = _parse_blocked_by(d.pop("blocked_by"))

        plans = []
        _plans = d.pop("plans")
        for plans_item_data in _plans:
            plans_item = BillingPlan.from_dict(plans_item_data)

            plans.append(plans_item)

        billing_plans = cls(
            rc=rc,
            currency=currency,
            current=current,
            scheduled=scheduled,
            blocked_by=blocked_by,
            plans=plans,
        )

        billing_plans.additional_properties = d
        return billing_plans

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
