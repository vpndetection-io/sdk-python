from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="VpnDetail")


@_attrs_define
class VpnDetail:
    """Which VPN it is, and when it was last seen on the address. The object is `{}` when `is_vpn` is `false`, and
    otherwise has every field your plan answers, even one with nothing in it. From the `starter` tier.

        Attributes:
            provider (str | Unset): The VPN's ID, the one to compare in code. It is empty for a VPN we can't name, so test
                `is_vpn` when you mean any VPN. Example: mullvad.
            provider_name (str | Unset): The VPN's name, to show to people. It is empty when `provider` is, or when our
                catalog has no name for the ID. Example: Mullvad.
            last_seen (datetime.date | Unset): The last day the address was seen as this VPN's. One that is weeks back may
                be a server the VPN has left. Example: 2026-09-02.
            confidence (str | Unset): How sure we are that it is a VPN: `high`, `medium` or `low`. Where a customer refused
                by mistake costs you more than a VPN let in, refuse on `high` and ask for more on the others. On the `max` tier.
                Example: high.
            method (str | Unset): Never returned, on any plan. It is declared only so that code written for it keeps
                compiling: read `confidence` in its place.
    """

    provider: str | Unset = UNSET
    provider_name: str | Unset = UNSET
    last_seen: datetime.date | Unset = UNSET
    confidence: str | Unset = UNSET
    method: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        provider = self.provider

        provider_name = self.provider_name

        last_seen: str | Unset = UNSET
        if not isinstance(self.last_seen, Unset):
            last_seen = self.last_seen.isoformat()

        confidence = self.confidence

        method = self.method

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if provider is not UNSET:
            field_dict["provider"] = provider
        if provider_name is not UNSET:
            field_dict["provider_name"] = provider_name
        if last_seen is not UNSET:
            field_dict["last_seen"] = last_seen
        if confidence is not UNSET:
            field_dict["confidence"] = confidence
        if method is not UNSET:
            field_dict["method"] = method

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        provider = d.pop("provider", UNSET)

        provider_name = d.pop("provider_name", UNSET)

        _last_seen = d.pop("last_seen", UNSET)
        last_seen: datetime.date | Unset
        if isinstance(_last_seen, Unset):
            last_seen = UNSET
        else:
            last_seen = datetime.date.fromisoformat(_last_seen)

        confidence = d.pop("confidence", UNSET)

        method = d.pop("method", UNSET)

        vpn_detail = cls(
            provider=provider,
            provider_name=provider_name,
            last_seen=last_seen,
            confidence=confidence,
            method=method,
        )

        vpn_detail.additional_properties = d
        return vpn_detail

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
