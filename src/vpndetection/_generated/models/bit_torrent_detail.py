from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="BitTorrentDetail")


@_attrs_define
class BitTorrentDetail:
    """The BitTorrent clients seen at the address over the last 90 days. The object is `{}` when `is_bittorrent` is
    `false`. From the `scale` tier.

        Attributes:
            verified (bool | Unset): Whether a client was certainly here: one answered, or two or more others reported it at
                the same time. Example: True.
            id_matches_ip (bool | Unset): Whether a client made its ID out of this very address, as BEP 42 asks. That is
                good evidence of a real client, even when `verified` is `false`. Example: False.
            first_seen (datetime.date | Unset): The first of the 90 days on which a client was seen here. Example:
                2026-08-21.
            last_seen (datetime.date | Unset): The last day a client was seen here. Example: 2026-11-15.
            last_reachable (str | Unset): The last day a client here could be reached from outside, as `YYYY-MM-DD`, or an
                empty string when none could, as behind most home routers. Example: 2026-11-14.
            days_seen (int | Unset): On how many of the 90 days a client was seen here. Example: 37.
            num_ports (int | Unset): How many different ports clients used here over the 90 days. Example: 4.
            peak_num_ports (int | Unset): The most ports in use on one day: about how many clients shared the address at
                once. It is high on a VPN or a phone network. Example: 2.
            indexer (bool | Unset): Whether this is a program that maps the BitTorrent network, and not people sharing
                files. Example: False.
            clients (list[str] | Unset): The two-letter codes by which the clients name themselves, such as `LT`
                (libtorrent, in qBittorrent and Deluge) or `UT` (uTorrent). `[]` when none did. Example: ['LT', 'UT'].
    """

    verified: bool | Unset = UNSET
    id_matches_ip: bool | Unset = UNSET
    first_seen: datetime.date | Unset = UNSET
    last_seen: datetime.date | Unset = UNSET
    last_reachable: str | Unset = UNSET
    days_seen: int | Unset = UNSET
    num_ports: int | Unset = UNSET
    peak_num_ports: int | Unset = UNSET
    indexer: bool | Unset = UNSET
    clients: list[str] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        verified = self.verified

        id_matches_ip = self.id_matches_ip

        first_seen: str | Unset = UNSET
        if not isinstance(self.first_seen, Unset):
            first_seen = self.first_seen.isoformat()

        last_seen: str | Unset = UNSET
        if not isinstance(self.last_seen, Unset):
            last_seen = self.last_seen.isoformat()

        last_reachable = self.last_reachable

        days_seen = self.days_seen

        num_ports = self.num_ports

        peak_num_ports = self.peak_num_ports

        indexer = self.indexer

        clients: list[str] | Unset = UNSET
        if not isinstance(self.clients, Unset):
            clients = self.clients

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if verified is not UNSET:
            field_dict["verified"] = verified
        if id_matches_ip is not UNSET:
            field_dict["id_matches_ip"] = id_matches_ip
        if first_seen is not UNSET:
            field_dict["first_seen"] = first_seen
        if last_seen is not UNSET:
            field_dict["last_seen"] = last_seen
        if last_reachable is not UNSET:
            field_dict["last_reachable"] = last_reachable
        if days_seen is not UNSET:
            field_dict["days_seen"] = days_seen
        if num_ports is not UNSET:
            field_dict["num_ports"] = num_ports
        if peak_num_ports is not UNSET:
            field_dict["peak_num_ports"] = peak_num_ports
        if indexer is not UNSET:
            field_dict["indexer"] = indexer
        if clients is not UNSET:
            field_dict["clients"] = clients

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        verified = d.pop("verified", UNSET)

        id_matches_ip = d.pop("id_matches_ip", UNSET)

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

        last_reachable = d.pop("last_reachable", UNSET)

        days_seen = d.pop("days_seen", UNSET)

        num_ports = d.pop("num_ports", UNSET)

        peak_num_ports = d.pop("peak_num_ports", UNSET)

        indexer = d.pop("indexer", UNSET)

        clients = cast(list[str], d.pop("clients", UNSET))

        bit_torrent_detail = cls(
            verified=verified,
            id_matches_ip=id_matches_ip,
            first_seen=first_seen,
            last_seen=last_seen,
            last_reachable=last_reachable,
            days_seen=days_seen,
            num_ports=num_ports,
            peak_num_ports=peak_num_ports,
            indexer=indexer,
            clients=clients,
        )

        bit_torrent_detail.additional_properties = d
        return bit_torrent_detail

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
