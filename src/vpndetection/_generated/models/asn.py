from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="Asn")


@_attrs_define
class Asn:
    """The network that announces the address: who runs the line or the server, and not where the visitor is. When no
    network announces it, `asn` is `0` and the rest is empty. On every plan, with `type` from the `starter` tier.

        Attributes:
            asn (int): The network's AS number, or `0` when no network announces the address. Example: 9009.
            name (str): The organization that runs the network. Example: M247 Europe SRL.
            domain (str): The domain of the organization that runs the network. Example: m247global.com.
            prefix (str): The block the address is announced in, the smallest one when several cover it. People who keep
                coming back under new addresses often stay inside it. Example: 146.70.116.0/24.
            country (str): Where the network is registered, as a two-letter code. For the address itself, read
                `location.country`. Example: RO.
            rpki_status (str): Whether the network is authorized to announce this block, by RPKI: `valid`, `invalid:origin`
                (another network is authorized), `invalid:length` (only a larger block is) or `not_found` (nobody has said).
                Example: not_found.
            type_ (str | Unset): What kind of network it is: `isp`, `hosting`, `education`, `government` or `business`. That
                is one word for the whole network, so an internet provider that also rents out servers reads `isp` for both. A
                rule about servers should read `is_hosting`. From the `starter` tier. Example: hosting.
    """

    asn: int
    name: str
    domain: str
    prefix: str
    country: str
    rpki_status: str
    type_: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        asn = self.asn

        name = self.name

        domain = self.domain

        prefix = self.prefix

        country = self.country

        rpki_status = self.rpki_status

        type_ = self.type_

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "asn": asn,
                "name": name,
                "domain": domain,
                "prefix": prefix,
                "country": country,
                "rpki_status": rpki_status,
            }
        )
        if type_ is not UNSET:
            field_dict["type"] = type_

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        asn = d.pop("asn")

        name = d.pop("name")

        domain = d.pop("domain")

        prefix = d.pop("prefix")

        country = d.pop("country")

        rpki_status = d.pop("rpki_status")

        type_ = d.pop("type", UNSET)

        asn = cls(
            asn=asn,
            name=name,
            domain=domain,
            prefix=prefix,
            country=country,
            rpki_status=rpki_status,
            type_=type_,
        )

        asn.additional_properties = d
        return asn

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
