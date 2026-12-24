from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="PubproxyDetail")


@_attrs_define
class PubproxyDetail:
    """The public proxies at the address over the last 90 days. A proxy has one end that listens (`entry`) and one where
    its traffic comes out (`exit`), and your visitor arrives from an `exit`. The object is `{}` when `is_pubproxy` is
    `false`, which it becomes 90 days after `last_seen`. On the `max` tier.

        Attributes:
            entry (bool | Unset): Whether a public proxy listens on the address. Example: True.
            exit_ (bool | Unset): Whether a public proxy's traffic comes out of the address, as your visitor's would.
                Example: False.
            protocols (list[str] | Unset): What the proxies here speak: `http`, `https` (an HTTP proxy that tunnels HTTPS as
                well), `socks4` or `socks5`. `[]` when that isn't known. Example: ['http', 'https'].
            num_ports (int | Unset): On how many ports a public proxy listens here. `0` when the address is only an `exit`,
                or when the port isn't known. Example: 1.
            num_proxies (int | Unset): How many public proxies send their traffic out from here. `0` when the address is
                only an `entry`. Example: 0.
            last_seen (datetime.date | Unset): The last day either end of a public proxy was seen here, never more than 90
                days ago. Example: 2026-10-17.
            last_usable (str | Unset): The last day a request through one of these proxies got an answer, as `YYYY-MM-DD`,
                or an empty string when none did in the 90 days. Example: 2026-10-17.
    """

    entry: bool | Unset = UNSET
    exit_: bool | Unset = UNSET
    protocols: list[str] | Unset = UNSET
    num_ports: int | Unset = UNSET
    num_proxies: int | Unset = UNSET
    last_seen: datetime.date | Unset = UNSET
    last_usable: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        entry = self.entry

        exit_ = self.exit_

        protocols: list[str] | Unset = UNSET
        if not isinstance(self.protocols, Unset):
            protocols = self.protocols

        num_ports = self.num_ports

        num_proxies = self.num_proxies

        last_seen: str | Unset = UNSET
        if not isinstance(self.last_seen, Unset):
            last_seen = self.last_seen.isoformat()

        last_usable = self.last_usable

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if entry is not UNSET:
            field_dict["entry"] = entry
        if exit_ is not UNSET:
            field_dict["exit"] = exit_
        if protocols is not UNSET:
            field_dict["protocols"] = protocols
        if num_ports is not UNSET:
            field_dict["num_ports"] = num_ports
        if num_proxies is not UNSET:
            field_dict["num_proxies"] = num_proxies
        if last_seen is not UNSET:
            field_dict["last_seen"] = last_seen
        if last_usable is not UNSET:
            field_dict["last_usable"] = last_usable

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        entry = d.pop("entry", UNSET)

        exit_ = d.pop("exit", UNSET)

        protocols = cast(list[str], d.pop("protocols", UNSET))

        num_ports = d.pop("num_ports", UNSET)

        num_proxies = d.pop("num_proxies", UNSET)

        _last_seen = d.pop("last_seen", UNSET)
        last_seen: datetime.date | Unset
        if isinstance(_last_seen, Unset):
            last_seen = UNSET
        else:
            last_seen = datetime.date.fromisoformat(_last_seen)

        last_usable = d.pop("last_usable", UNSET)

        pubproxy_detail = cls(
            entry=entry,
            exit_=exit_,
            protocols=protocols,
            num_ports=num_ports,
            num_proxies=num_proxies,
            last_seen=last_seen,
            last_usable=last_usable,
        )

        pubproxy_detail.additional_properties = d
        return pubproxy_detail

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
