from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.ispproxy_detail_confidence import IspproxyDetailConfidence
from ..types import UNSET, Unset

T = TypeVar("T", bound="IspproxyDetail")


@_attrs_define
class IspproxyDetail:
    """Which service sells the address as an ISP proxy, and how sure we are of it. The server is in a datacenter while its
    addresses are an internet provider's, so a look at the network alone takes it for a home. The object is `{}` when
    `is_ispproxy` is `false`, which it becomes 90 days after `last_seen`. On the `max` tier.

        Attributes:
            provider (str | Unset): The proxy service's ID. Below `high` confidence it is our best guess, and it is empty
                when we have none. Example: brightdata.
            provider_name (str | Unset): The service's name, to show to people. It is empty when `provider` is, or when our
                catalog has no name for the ID. Example: Bright Data.
            first_seen (datetime.date | Unset): The day the address was first listed as an ISP proxy. It stays the same for
                as long as the address is listed. Example: 2026-12-03.
            last_seen (datetime.date | Unset): The last day the address was listed as an ISP proxy. When that is some days
                back, it isn't listed anymore. Example: 2026-12-03.
            confidence (IspproxyDetailConfidence | Unset): How sure we are that this is an ISP proxy: `high` is sure, and
                `medium` is likely. `low` is a maybe, too weak to refuse anybody on by itself. Example: high.
    """

    provider: str | Unset = UNSET
    provider_name: str | Unset = UNSET
    first_seen: datetime.date | Unset = UNSET
    last_seen: datetime.date | Unset = UNSET
    confidence: IspproxyDetailConfidence | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        provider = self.provider

        provider_name = self.provider_name

        first_seen: str | Unset = UNSET
        if not isinstance(self.first_seen, Unset):
            first_seen = self.first_seen.isoformat()

        last_seen: str | Unset = UNSET
        if not isinstance(self.last_seen, Unset):
            last_seen = self.last_seen.isoformat()

        confidence: str | Unset = UNSET
        if not isinstance(self.confidence, Unset):
            confidence = self.confidence.value

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if provider is not UNSET:
            field_dict["provider"] = provider
        if provider_name is not UNSET:
            field_dict["provider_name"] = provider_name
        if first_seen is not UNSET:
            field_dict["first_seen"] = first_seen
        if last_seen is not UNSET:
            field_dict["last_seen"] = last_seen
        if confidence is not UNSET:
            field_dict["confidence"] = confidence

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        provider = d.pop("provider", UNSET)

        provider_name = d.pop("provider_name", UNSET)

        _first_seen = d.pop("first_seen", UNSET)
        first_seen: datetime.date | Unset
        if isinstance(_first_seen, Unset):
            first_seen = UNSET
        else:
            first_seen = datetime.date.fromisoformat(_first_seen)

        _last_seen = d.pop("last_seen", UNSET)
        last_seen: datetime.date | Unset
        if isinstance(_last_seen, Unset):
            last_seen = UNSET
        else:
            last_seen = datetime.date.fromisoformat(_last_seen)

        _confidence = d.pop("confidence", UNSET)
        confidence: IspproxyDetailConfidence | Unset
        if isinstance(_confidence, Unset):
            confidence = UNSET
        else:
            confidence = IspproxyDetailConfidence(_confidence)

        ispproxy_detail = cls(
            provider=provider,
            provider_name=provider_name,
            first_seen=first_seen,
            last_seen=last_seen,
            confidence=confidence,
        )

        ispproxy_detail.additional_properties = d
        return ispproxy_detail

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
