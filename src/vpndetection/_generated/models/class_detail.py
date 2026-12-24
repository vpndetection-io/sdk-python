from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="ClassDetail")


@_attrs_define
class ClassDetail:
    """Whose address it is, for `is_hosting`, `is_relay` and `is_cdn`, and for `is_tor` when the node was last seen. The
    object is `{}` when its flag is `false`, and otherwise has all four fields, even one with nothing in it. `relay` and
    `tor` come on every plan, `hosting` and `cdn` from the `scale` tier.

        Attributes:
            provider (str | Unset): The ID of the company or service, the one to compare in code. It is empty when we can't
                say whose the address is, and always for a Tor node. Example: m247.
            provider_name (str | Unset): The company's or service's name, to show to people. It is empty when `provider` is,
                or when our catalog has no name for the ID. Example: M247.
            confidence (str | Unset): How sure we are of the flag: `high`, or `medium` where we are less sure. Example:
                high.
            last_seen (datetime.date | Unset): The last day the address was seen to be what the flag says. Example:
                2026-09-02.
    """

    provider: str | Unset = UNSET
    provider_name: str | Unset = UNSET
    confidence: str | Unset = UNSET
    last_seen: datetime.date | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        provider = self.provider

        provider_name = self.provider_name

        confidence = self.confidence

        last_seen: str | Unset = UNSET
        if not isinstance(self.last_seen, Unset):
            last_seen = self.last_seen.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if provider is not UNSET:
            field_dict["provider"] = provider
        if provider_name is not UNSET:
            field_dict["provider_name"] = provider_name
        if confidence is not UNSET:
            field_dict["confidence"] = confidence
        if last_seen is not UNSET:
            field_dict["last_seen"] = last_seen

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        provider = d.pop("provider", UNSET)

        provider_name = d.pop("provider_name", UNSET)

        confidence = d.pop("confidence", UNSET)

        _last_seen = d.pop("last_seen", UNSET)
        last_seen: datetime.date | Unset
        if isinstance(_last_seen, Unset):
            last_seen = UNSET
        else:
            last_seen = datetime.date.fromisoformat(_last_seen)

        class_detail = cls(
            provider=provider,
            provider_name=provider_name,
            confidence=confidence,
            last_seen=last_seen,
        )

        class_detail.additional_properties = d
        return class_detail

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
