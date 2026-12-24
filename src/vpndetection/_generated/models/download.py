from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.download_outcome import DownloadOutcome

T = TypeVar("T", bound="Download")


@_attrs_define
class Download:
    """One attempt to fetch a file, whether it worked or not, since the ones that didn't are what explains a job that
    stopped.

        Attributes:
            dataset_id (str): The database asked for, as the request had it.
            format_ (str): The format asked for. For a firewall's list it is `feed:` and the name of the file, such as
                `feed:tor-v4.txt`.
            outcome (DownloadOutcome): How it ended. `ok`: you were sent to the file, or it was sent to you. `denied`: you
                have no license, or one that doesn't cover that build. `expired`: a license that had ended or not started.
                `unknown`: no such database, format or build name. `unavailable`: there was no such build to give.
                `unauthorized`: the key was refused, which this list never shows.
            sample (bool): Whether it was the free sample and not the database itself.
            open_ (bool): `true` when you downloaded an Open database. For a sample of one, or one that we delivered to your
                storage, it is `false` all the same.
            bytes_ (int | None): The size of the file in bytes, or null when there was none to give. A download is a link
                that we hand out, so this doesn't prove that the file arrived. It needs a 64-bit number, as in the list.
            http_status (int | None): The status the request got: `302` for a download that worked, and `200` for a
                firewall's list. Null for a file we delivered to your storage.
            apikey_id (None | str): The ID of the key that asked. Null for a download from the console, and for a file we
                delivered to your storage.
            client_ip (None | str): The address the request came from, or null when there was no request, as for a delivery.
            user_agent (None | str): The `User-Agent` the request sent, which tells your firewall from your nightly job.
                Null when it sent none.
            created (datetime.datetime): When the file was asked for, or delivered.
    """

    dataset_id: str
    format_: str
    outcome: DownloadOutcome
    sample: bool
    open_: bool
    bytes_: int | None
    http_status: int | None
    apikey_id: None | str
    client_ip: None | str
    user_agent: None | str
    created: datetime.datetime
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        dataset_id = self.dataset_id

        format_ = self.format_

        outcome = self.outcome.value

        sample = self.sample

        open_ = self.open_

        bytes_: int | None
        bytes_ = self.bytes_

        http_status: int | None
        http_status = self.http_status

        apikey_id: None | str
        apikey_id = self.apikey_id

        client_ip: None | str
        client_ip = self.client_ip

        user_agent: None | str
        user_agent = self.user_agent

        created = self.created.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "dataset_id": dataset_id,
                "format": format_,
                "outcome": outcome,
                "sample": sample,
                "open": open_,
                "bytes": bytes_,
                "http_status": http_status,
                "apikey_id": apikey_id,
                "client_ip": client_ip,
                "user_agent": user_agent,
                "created": created,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        dataset_id = d.pop("dataset_id")

        format_ = d.pop("format")

        outcome = DownloadOutcome(d.pop("outcome"))

        sample = d.pop("sample")

        open_ = d.pop("open")

        def _parse_bytes_(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        bytes_ = _parse_bytes_(d.pop("bytes"))

        def _parse_http_status(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        http_status = _parse_http_status(d.pop("http_status"))

        def _parse_apikey_id(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        apikey_id = _parse_apikey_id(d.pop("apikey_id"))

        def _parse_client_ip(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        client_ip = _parse_client_ip(d.pop("client_ip"))

        def _parse_user_agent(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        user_agent = _parse_user_agent(d.pop("user_agent"))

        created = datetime.datetime.fromisoformat(d.pop("created"))

        download = cls(
            dataset_id=dataset_id,
            format_=format_,
            outcome=outcome,
            sample=sample,
            open_=open_,
            bytes_=bytes_,
            http_status=http_status,
            apikey_id=apikey_id,
            client_ip=client_ip,
            user_agent=user_agent,
            created=created,
        )

        download.additional_properties = d
        return download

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
