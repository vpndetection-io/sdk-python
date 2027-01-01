from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="DeliveryRotatedSecret")


@_attrs_define
class DeliveryRotatedSecret:
    """A webhook's new signing secret.

    Attributes:
        rc (str): `SUCCESS`, or a code for what went wrong.
        signing_secret (str | Unset): The new secret. If it is missing, the change was made all the same: read it
            with Signing secret.
    """

    rc: str
    signing_secret: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        rc = self.rc

        signing_secret = self.signing_secret

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "rc": rc,
            }
        )
        if signing_secret is not UNSET:
            field_dict["signing_secret"] = signing_secret

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        rc = d.pop("rc")

        signing_secret = d.pop("signing_secret", UNSET)

        delivery_rotated_secret = cls(
            rc=rc,
            signing_secret=signing_secret,
        )

        delivery_rotated_secret.additional_properties = d
        return delivery_rotated_secret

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
