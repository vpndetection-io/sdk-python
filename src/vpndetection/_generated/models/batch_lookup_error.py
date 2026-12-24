from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="BatchLookupError")


@_attrs_define
class BatchLookupError:
    """Why one address of a batch has no answer, in the words its own lookup would have used.

    Attributes:
        status (int): The HTTP status this address's own lookup would have had: `400` for something that is no address,
            `429` once the quota is used, and `500` when the lookup failed on our side, which is the one to try again.
            Example: 400.
        error (str): The message that goes with the status, the same as for a single lookup. Example: not a valid IP
            address.
    """

    status: int
    error: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        status = self.status

        error = self.error

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "status": status,
                "error": error,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        status = d.pop("status")

        error = d.pop("error")

        batch_lookup_error = cls(
            status=status,
            error=error,
        )

        batch_lookup_error.additional_properties = d
        return batch_lookup_error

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
