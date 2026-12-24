from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="CarrierDetail")


@_attrs_define
class CarrierDetail:
    """The phone network the address belongs to. The object is `{}` when `is_carrier` is `false`. From the `scale` tier.

    Attributes:
        name (str | Unset): The phone network's name. Example: T-Mobile US.
        mcc (str | Unset): The phone network's mobile country code, such as `310` for the United States. Example: 310.
        mnc (str | Unset): The phone network's mobile network code, which names the network together with `mcc`. Keep it
            as text, since a leading zero is part of it. Example: 260.
        country (str | Unset): The phone network's country, as a two-letter ISO 3166 code. Example: US.
        confidence (str | Unset): How sure we are that the address is the phone network's: `high`, or `medium` where we
            are less sure. Example: high.
    """

    name: str | Unset = UNSET
    mcc: str | Unset = UNSET
    mnc: str | Unset = UNSET
    country: str | Unset = UNSET
    confidence: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        name = self.name

        mcc = self.mcc

        mnc = self.mnc

        country = self.country

        confidence = self.confidence

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if name is not UNSET:
            field_dict["name"] = name
        if mcc is not UNSET:
            field_dict["mcc"] = mcc
        if mnc is not UNSET:
            field_dict["mnc"] = mnc
        if country is not UNSET:
            field_dict["country"] = country
        if confidence is not UNSET:
            field_dict["confidence"] = confidence

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        name = d.pop("name", UNSET)

        mcc = d.pop("mcc", UNSET)

        mnc = d.pop("mnc", UNSET)

        country = d.pop("country", UNSET)

        confidence = d.pop("confidence", UNSET)

        carrier_detail = cls(
            name=name,
            mcc=mcc,
            mnc=mnc,
            country=country,
            confidence=confidence,
        )

        carrier_detail.additional_properties = d
        return carrier_detail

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
