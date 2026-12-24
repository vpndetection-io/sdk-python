from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="SshDetail")


@_attrs_define
class SshDetail:
    """The SSH server that answered at the address. The object is `{}` when `is_ssh` is `false`. From the `scale` tier.

    Attributes:
        port (int | Unset): The port the SSH server answered on, which is always `22`. Example: 22.
        banner (str | Unset): How the server introduced itself, usually with its software and version. It is cut at 512
            characters. Example: SSH-2.0-OpenSSH_9.6p1 Ubuntu-3ubuntu13.5.
        host_key_fp (str | Unset): The fingerprint of the server's host key: `SHA256:` and 64 hexadecimal digits. `ssh-
            keygen` prints the same fingerprint in base64, so convert one of them before you compare. Example:
            SHA256:5f1b3c0e9a7d4826b1e0f7c35a9d2e64780c4b1f93ae5d27c60f18b4e3927ad5.
        session_ok (bool | Unset): Always `true`: a port that was open and never answered as SSH isn't reported.
            Example: True.
        first_seen (datetime.date | Unset): The first day the port was open, within the last 90. Example: 2026-08-24.
        last_seen (datetime.date | Unset): The last day the port was open. Example: 2026-11-15.
    """

    port: int | Unset = UNSET
    banner: str | Unset = UNSET
    host_key_fp: str | Unset = UNSET
    session_ok: bool | Unset = UNSET
    first_seen: datetime.date | Unset = UNSET
    last_seen: datetime.date | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        port = self.port

        banner = self.banner

        host_key_fp = self.host_key_fp

        session_ok = self.session_ok

        first_seen: str | Unset = UNSET
        if not isinstance(self.first_seen, Unset):
            first_seen = self.first_seen.isoformat()

        last_seen: str | Unset = UNSET
        if not isinstance(self.last_seen, Unset):
            last_seen = self.last_seen.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if port is not UNSET:
            field_dict["port"] = port
        if banner is not UNSET:
            field_dict["banner"] = banner
        if host_key_fp is not UNSET:
            field_dict["host_key_fp"] = host_key_fp
        if session_ok is not UNSET:
            field_dict["session_ok"] = session_ok
        if first_seen is not UNSET:
            field_dict["first_seen"] = first_seen
        if last_seen is not UNSET:
            field_dict["last_seen"] = last_seen

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        port = d.pop("port", UNSET)

        banner = d.pop("banner", UNSET)

        host_key_fp = d.pop("host_key_fp", UNSET)

        session_ok = d.pop("session_ok", UNSET)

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

        ssh_detail = cls(
            port=port,
            banner=banner,
            host_key_fp=host_key_fp,
            session_ok=session_ok,
            first_seen=first_seen,
            last_seen=last_seen,
        )

        ssh_detail.additional_properties = d
        return ssh_detail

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
