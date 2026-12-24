from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.database_format import DatabaseFormat

T = TypeVar("T", bound="DatabaseFormatSize")


@_attrs_define
class DatabaseFormatSize:
    """One format of a database, and how big its file is.

    Attributes:
        format_ (DatabaseFormat): `csvgz` is a gzipped CSV. `mmdb` is a file that any MMDB reader can look an address up
            in, without loading the whole of it.
        bytes_ (int | None): The size of the file in bytes, or null while no build of it is out. It needs a 64-bit
            number, since a file can grow past what 32 bits hold.
    """

    format_: DatabaseFormat
    bytes_: int | None
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        format_ = self.format_.value

        bytes_: int | None
        bytes_ = self.bytes_

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "format": format_,
                "bytes": bytes_,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        format_ = DatabaseFormat(d.pop("format"))

        def _parse_bytes_(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        bytes_ = _parse_bytes_(d.pop("bytes"))

        database_format_size = cls(
            format_=format_,
            bytes_=bytes_,
        )

        database_format_size.additional_properties = d
        return database_format_size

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
