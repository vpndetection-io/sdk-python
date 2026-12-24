from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.batch_lookup_request_user_agents import BatchLookupRequestUserAgents


T = TypeVar("T", bound="BatchLookupRequest")


@_attrs_define
class BatchLookupRequest:
    """The addresses to look up and, if you have them, the `User-Agent` headers that came with them.

    Attributes:
        ips (list[str]): The addresses, 1 to 1,000 of them, repeats included. Each different one is a lookup. Example:
            ['1.1.1.1', '2606:4700:4700::1111'].
        user_agents (BatchLookupRequestUserAgents | Unset): The `User-Agent` header each visitor sent, keyed by the
            address as you wrote it in `ips`. From the `scale` tier that address's answer judges it, in `user_agent`. It is
            read for that one answer and never goes into our data. Example: {'66.249.66.1': 'Mozilla/5.0 (compatible;
            Googlebot/2.1; +http://www.google.com/bot.html)'}.
    """

    ips: list[str]
    user_agents: BatchLookupRequestUserAgents | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        ips = self.ips

        user_agents: dict[str, Any] | Unset = UNSET
        if not isinstance(self.user_agents, Unset):
            user_agents = self.user_agents.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "ips": ips,
            }
        )
        if user_agents is not UNSET:
            field_dict["user_agents"] = user_agents

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.batch_lookup_request_user_agents import BatchLookupRequestUserAgents

        d = dict(src_dict)
        ips = cast(list[str], d.pop("ips"))

        _user_agents = d.pop("user_agents", UNSET)
        user_agents: BatchLookupRequestUserAgents | Unset
        if isinstance(_user_agents, Unset):
            user_agents = UNSET
        else:
            user_agents = BatchLookupRequestUserAgents.from_dict(_user_agents)

        batch_lookup_request = cls(
            ips=ips,
            user_agents=user_agents,
        )

        batch_lookup_request.additional_properties = d
        return batch_lookup_request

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
