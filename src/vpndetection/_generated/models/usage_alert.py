from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar
from uuid import UUID

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="UsageAlert")


@_attrs_define
class UsageAlert:
    """An email when usage passes a share of the quota.

    Attributes:
        id (UUID): The alert's ID.
        name (str): The name you gave it, or empty.
        label (str): What the email calls it: its name, or its share of the quota.
        threshold_pct (int): The share of your quota, as a percentage.
        created (datetime.datetime): When it was added.
        updated (datetime.datetime): When it last changed.
    """

    id: UUID
    name: str
    label: str
    threshold_pct: int
    created: datetime.datetime
    updated: datetime.datetime
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = str(self.id)

        name = self.name

        label = self.label

        threshold_pct = self.threshold_pct

        created = self.created.isoformat()

        updated = self.updated.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "name": name,
                "label": label,
                "threshold_pct": threshold_pct,
                "created": created,
                "updated": updated,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        id = UUID(d.pop("id"))

        name = d.pop("name")

        label = d.pop("label")

        threshold_pct = d.pop("threshold_pct")

        created = datetime.datetime.fromisoformat(d.pop("created"))

        updated = datetime.datetime.fromisoformat(d.pop("updated"))

        usage_alert = cls(
            id=id,
            name=name,
            label=label,
            threshold_pct=threshold_pct,
            created=created,
            updated=updated,
        )

        usage_alert.additional_properties = d
        return usage_alert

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
