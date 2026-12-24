from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.database_license_type_type_1 import DatabaseLicenseTypeType1
from ..models.database_license_type_type_2_type_1 import DatabaseLicenseTypeType2Type1
from ..models.database_license_type_type_3_type_1 import DatabaseLicenseTypeType3Type1
from ..models.standing import Standing

if TYPE_CHECKING:
    from ..models.database_version import DatabaseVersion


T = TypeVar("T", bound="Database")


@_attrs_define
class Database:
    """A family of databases, and your organization's license for it. The license is for the whole family, while a download
    asks for one version of it, by its `id` in `versions`.

        Attributes:
            base (str): The family's ID. A license is held for this one, so it covers a new version of the family from the
                day it comes out. Example: vpn_ip.
            name (str): The family's name, as the docs and the console write it. Example: VPN IP.
            summary (str): What the family holds, in a sentence.
            license_type (DatabaseLicenseTypeType1 | DatabaseLicenseTypeType2Type1 | DatabaseLicenseTypeType3Type1 | None):
                What your agreement lets you do with the data: `evaluation` to try it out, `standard` to use it inside your
                organization, and `redistribute` to pass it on in a product of your own. Null when you have no license.
            starts (datetime.datetime | None): When the license starts, or null when you have none.
            expires (datetime.datetime | None): When the license ends and downloads stop. Null when no end is set, as for an
                agreement that renews itself (`renews_at` says when), and when you have none.
            renews_at (datetime.datetime | None): When an agreement that renews itself starts its next term. Null when it
                has no set term, when `expires` ends it instead, and when you have no license.
            notice_due_at (datetime.datetime | None): The last day to tell us that you won't renew the term that ends at
                `renews_at`. Null when `renews_at` is, and when your agreement asks for no notice.
            in_term (bool): Whether you can download it now. `false` before the license starts, once it has ended, and when
                you have none.
            standing (Standing): How your organization stands with a database. `licensed`: download it. `expired`: its
                license has ended, or starts on a day still to come, which `starts` says. `unlicensed`: there is no license, so
                ask us for one.
            open_ (bool): Whether it is an Open database, free under CC BY-SA 4.0: credit VPNDetection with a link to
                https://vpndetection.io, and share what you build from it under the same license. Every organization has a
                `standard` license for these from the start.
            versions (list[DatabaseVersion]): Every version of the family that is out, the oldest first. Its `id` is what
                the other database calls take.
    """

    base: str
    name: str
    summary: str
    license_type: (
        DatabaseLicenseTypeType1
        | DatabaseLicenseTypeType2Type1
        | DatabaseLicenseTypeType3Type1
        | None
    )
    starts: datetime.datetime | None
    expires: datetime.datetime | None
    renews_at: datetime.datetime | None
    notice_due_at: datetime.datetime | None
    in_term: bool
    standing: Standing
    open_: bool
    versions: list[DatabaseVersion]
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        base = self.base

        name = self.name

        summary = self.summary

        license_type: None | str
        if (
            isinstance(self.license_type, DatabaseLicenseTypeType1)
            or isinstance(self.license_type, DatabaseLicenseTypeType2Type1)
            or isinstance(self.license_type, DatabaseLicenseTypeType3Type1)
        ):
            license_type = self.license_type.value
        else:
            license_type = self.license_type

        starts: None | str
        if isinstance(self.starts, datetime.datetime):
            starts = self.starts.isoformat()
        else:
            starts = self.starts

        expires: None | str
        if isinstance(self.expires, datetime.datetime):
            expires = self.expires.isoformat()
        else:
            expires = self.expires

        renews_at: None | str
        if isinstance(self.renews_at, datetime.datetime):
            renews_at = self.renews_at.isoformat()
        else:
            renews_at = self.renews_at

        notice_due_at: None | str
        if isinstance(self.notice_due_at, datetime.datetime):
            notice_due_at = self.notice_due_at.isoformat()
        else:
            notice_due_at = self.notice_due_at

        in_term = self.in_term

        standing = self.standing.value

        open_ = self.open_

        versions = []
        for versions_item_data in self.versions:
            versions_item = versions_item_data.to_dict()
            versions.append(versions_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "base": base,
                "name": name,
                "summary": summary,
                "license_type": license_type,
                "starts": starts,
                "expires": expires,
                "renews_at": renews_at,
                "notice_due_at": notice_due_at,
                "in_term": in_term,
                "standing": standing,
                "open": open_,
                "versions": versions,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.database_version import DatabaseVersion

        d = dict(src_dict)
        base = d.pop("base")

        name = d.pop("name")

        summary = d.pop("summary")

        def _parse_license_type(
            data: object,
        ) -> (
            DatabaseLicenseTypeType1
            | DatabaseLicenseTypeType2Type1
            | DatabaseLicenseTypeType3Type1
            | None
        ):
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                license_type_type_1 = DatabaseLicenseTypeType1(data)

                return license_type_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, str):
                    raise TypeError()
                license_type_type_2_type_1 = DatabaseLicenseTypeType2Type1(data)

                return license_type_type_2_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, str):
                    raise TypeError()
                license_type_type_3_type_1 = DatabaseLicenseTypeType3Type1(data)

                return license_type_type_3_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(
                DatabaseLicenseTypeType1
                | DatabaseLicenseTypeType2Type1
                | DatabaseLicenseTypeType3Type1
                | None,
                data,
            )

        license_type = _parse_license_type(d.pop("license_type"))

        def _parse_starts(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                starts_type_0 = datetime.datetime.fromisoformat(data)

                return starts_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        starts = _parse_starts(d.pop("starts"))

        def _parse_expires(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                expires_type_0 = datetime.datetime.fromisoformat(data)

                return expires_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        expires = _parse_expires(d.pop("expires"))

        def _parse_renews_at(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                renews_at_type_0 = datetime.datetime.fromisoformat(data)

                return renews_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        renews_at = _parse_renews_at(d.pop("renews_at"))

        def _parse_notice_due_at(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                notice_due_at_type_0 = datetime.datetime.fromisoformat(data)

                return notice_due_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        notice_due_at = _parse_notice_due_at(d.pop("notice_due_at"))

        in_term = d.pop("in_term")

        standing = Standing(d.pop("standing"))

        open_ = d.pop("open")

        versions = []
        _versions = d.pop("versions")
        for versions_item_data in _versions:
            versions_item = DatabaseVersion.from_dict(versions_item_data)

            versions.append(versions_item)

        database = cls(
            base=base,
            name=name,
            summary=summary,
            license_type=license_type,
            starts=starts,
            expires=expires,
            renews_at=renews_at,
            notice_due_at=notice_due_at,
            in_term=in_term,
            standing=standing,
            open_=open_,
            versions=versions,
        )

        database.additional_properties = d
        return database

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
