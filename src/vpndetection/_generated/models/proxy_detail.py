from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.proxy_detail_match import ProxyDetailMatch
from ..types import UNSET, Unset

T = TypeVar("T", bound="ProxyDetail")


@_attrs_define
class ProxyDetail:
    """Which proxy network had the address, and how steadily, over the last 90 days. An address in steady use and one that
    was seen a single time both set the flag, and these numbers tell them apart. An IPv6 address can also match because
    of its neighbors in the same home or phone: `match` says when, and the numbers are then the whole block's. The
    object is `{}` when the flag is `false`, which it becomes 90 days after `last_seen`, or 7 when `match` is `block`.
    On the `max` tier.

        Attributes:
            match (ProxyDetailMatch | Unset): How the address matched, on `resproxy` and `mobproxy` alone. With `address`,
                this exact address was in the proxy network in the last 90 days. With `block`, another address in the same
                home's or phone's block (its IPv6 /64) was, in the last 7 days, and the other fields describe that block over
                those 7 days. An IPv4 address only ever matches as `address`. Example: address.
            provider (str | Unset): The proxy network's ID. When several had the address, this is the one that had it on the
                most days. It is empty when we can't say which it was. Example: brightdata.
            provider_name (str | Unset): The proxy network's name, to show to people. It is empty when `provider` is, or
                when our catalog has no name for the ID. Example: Bright Data.
            first_seen (datetime.date | Unset): The first of the last 90 days on which a proxy network had the address. It
                may have had it before that too. When `match` is `block`, the first of the last 7 days on which one had the
                block. Example: 2026-06-14.
            last_seen (datetime.date | Unset): The last day a proxy network had the address, never more than 90 days ago.
                The longer ago, the likelier that somebody else has the address now. When `match` is `block`, the last day one
                had the block, never more than 7 days ago. Example: 2026-09-02.
            hits (int | Unset): How many times the address turned up in a proxy network over the 90 days, or its block over
                the 7 when `match` is `block`. Example: 142.
            hits_days_pct (int | Unset): On what share of the 90 days, in percent, the address was in the proxy network that
                had it the most: `100` is every day, `1` a single one. When `match` is `block`, it is the block's share of the 7
                days, so a single day is `14`. Example: 63.
            providers_num (int | Unset): How many different proxy networks had the address over the 90 days, or its block
                over the 7 when `match` is `block`. Example: 2.
    """

    match: ProxyDetailMatch | Unset = UNSET
    provider: str | Unset = UNSET
    provider_name: str | Unset = UNSET
    first_seen: datetime.date | Unset = UNSET
    last_seen: datetime.date | Unset = UNSET
    hits: int | Unset = UNSET
    hits_days_pct: int | Unset = UNSET
    providers_num: int | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        match: str | Unset = UNSET
        if not isinstance(self.match, Unset):
            match = self.match.value

        provider = self.provider

        provider_name = self.provider_name

        first_seen: str | Unset = UNSET
        if not isinstance(self.first_seen, Unset):
            first_seen = self.first_seen.isoformat()

        last_seen: str | Unset = UNSET
        if not isinstance(self.last_seen, Unset):
            last_seen = self.last_seen.isoformat()

        hits = self.hits

        hits_days_pct = self.hits_days_pct

        providers_num = self.providers_num

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if match is not UNSET:
            field_dict["match"] = match
        if provider is not UNSET:
            field_dict["provider"] = provider
        if provider_name is not UNSET:
            field_dict["provider_name"] = provider_name
        if first_seen is not UNSET:
            field_dict["first_seen"] = first_seen
        if last_seen is not UNSET:
            field_dict["last_seen"] = last_seen
        if hits is not UNSET:
            field_dict["hits"] = hits
        if hits_days_pct is not UNSET:
            field_dict["hits_days_pct"] = hits_days_pct
        if providers_num is not UNSET:
            field_dict["providers_num"] = providers_num

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        _match = d.pop("match", UNSET)
        match: ProxyDetailMatch | Unset
        if isinstance(_match, Unset):
            match = UNSET
        else:
            match = ProxyDetailMatch(_match)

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

        hits = d.pop("hits", UNSET)

        hits_days_pct = d.pop("hits_days_pct", UNSET)

        providers_num = d.pop("providers_num", UNSET)

        proxy_detail = cls(
            match=match,
            provider=provider,
            provider_name=provider_name,
            first_seen=first_seen,
            last_seen=last_seen,
            hits=hits,
            hits_days_pct=hits_days_pct,
            providers_num=providers_num,
        )

        proxy_detail.additional_properties = d
        return proxy_detail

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
