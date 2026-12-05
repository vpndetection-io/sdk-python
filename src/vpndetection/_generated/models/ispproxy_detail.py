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
    """The address in ISP Proxy IP: a proxy server in a datacenter, on address space an
    internet service provider registers or announces, listed at least once in the
    last 90 days. An address no longer listed keeps its flag and the values of its
    last day listed, so `last_seen` is what says how recent they are. Every key is
    present when the object is populated; the object is `{}` when its flag is false.

        Attributes:
            provider (str | Unset): The proxy network's ID, or an empty string where unattributed. Example: brightdata.
            provider_name (str | Unset): The name the provider catalog gives the proxy network; an empty string where
                the catalog names none or the address is unattributed.
                 Example: Bright Data.
            first_seen (datetime.date | Unset): The first day the address was listed as an ISP proxy, kept while it stays
                listed. Example: 2026-12-03.
            last_seen (datetime.date | Unset): The last day the address was listed as an ISP proxy, earlier than the newest
                day once it is no longer listed.
                 Example: 2026-12-03.
            confidence (IspproxyDetailConfidence | Unset): How strongly the address is known to be an ISP proxy: `high`
                where a proxy
                service is known to sell or run it, `medium` where it runs as a proxy server
                whose seller isn't known, `low` where it shares a leased block with such
                addresses.
                 Example: high.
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
