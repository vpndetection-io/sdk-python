from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="DeliveryWebhookAttempt")


@_attrs_define
class DeliveryWebhookAttempt:
    """One event and its answer.

    Attributes:
        id (str): The attempt's ID.
        msg_id (str): The event's ID, the same however often it is sent.
        event_type (None | str): Such as `database.updated`.
        dataset (None | str): The database it was about.
        status_code (int): The HTTP status your endpoint answered. 0 when it didn't.
        status (int): 0 for taken, 1 for waiting, 2 for failed, 3 for being sent.
        response (str): How your endpoint's answer began.
        created (datetime.datetime): When it was posted.
    """

    id: str
    msg_id: str
    event_type: None | str
    dataset: None | str
    status_code: int
    status: int
    response: str
    created: datetime.datetime
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        msg_id = self.msg_id

        event_type: None | str
        event_type = self.event_type

        dataset: None | str
        dataset = self.dataset

        status_code = self.status_code

        status = self.status

        response = self.response

        created = self.created.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "msg_id": msg_id,
                "event_type": event_type,
                "dataset": dataset,
                "status_code": status_code,
                "status": status,
                "response": response,
                "created": created,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        id = d.pop("id")

        msg_id = d.pop("msg_id")

        def _parse_event_type(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        event_type = _parse_event_type(d.pop("event_type"))

        def _parse_dataset(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        dataset = _parse_dataset(d.pop("dataset"))

        status_code = d.pop("status_code")

        status = d.pop("status")

        response = d.pop("response")

        created = datetime.datetime.fromisoformat(d.pop("created"))

        delivery_webhook_attempt = cls(
            id=id,
            msg_id=msg_id,
            event_type=event_type,
            dataset=dataset,
            status_code=status_code,
            status=status,
            response=response,
            created=created,
        )

        delivery_webhook_attempt.additional_properties = d
        return delivery_webhook_attempt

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
