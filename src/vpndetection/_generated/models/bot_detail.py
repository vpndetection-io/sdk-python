from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="BotDetail")


@_attrs_define
class BotDetail:
    """Whose bot works from the address, what it does, and whether it is what it says. The object is `{}` when `is_bot` is
    `false`. From the `scale` tier.

        Attributes:
            provider (str | Unset): The ID of the company that runs the bot. For an unverified address it is the company the
                bot claims to be from, so test `verified` before you trust it. It is empty when nobody is known.
            provider_name (str | Unset): The name of the company in `provider`, to show to people. It is empty when
                `provider` is, or when our catalog has no name for the ID.
            agents (list[str] | Unset): The bots at work here, by the names they use in a `User-Agent`, such as `Googlebot`
                or `GPTBot`. For an unverified address, these are the names it claimed. `[]` when there are none.
            categories (list[str] | Unset): What the bots here do, so that you can let search engines in and keep AI
                training out: `search_engine`, `ai_training`, `ai_search`, `ai_assistant`, `ai_agent`, `seo`, `ads`, `preview`,
                `feed`, `monitoring`, `archiver`, `scanner`, `link_security`, `webhook` or `other`. `[]` when that isn't known.
            verified (bool | Unset): Whether the company that runs the bot vouches for this address. It is the field to test
                before you let a crawler past your other rules.
            identity (str | Unset): How far to believe that the bot is what it says. `verified`: its operator vouches for
                the address. `declared`: it says it is a bot, and nobody can check. `spoofed`: it used the name of a bot whose
                operator vouches for other addresses. `undeclared`: it passes for a browser, or gives no name, and behaves like
                a program.
            verified_by (str | Unset): How a verified address was checked. `list`: its operator publishes it. `rdns`: its
                reverse DNS name is one the operator documents, and leads back to the address. `owner`: it is in the operator's
                own address space. It is empty for any other address.
            confidence (str | Unset): How sure we are of what this object says: `high`, or `medium` where we are less sure.
            first_seen (datetime.date | Unset): The first day we knew the address as a bot's.
            last_seen (datetime.date | Unset): The last day we knew the address as a bot's.
    """

    provider: str | Unset = UNSET
    provider_name: str | Unset = UNSET
    agents: list[str] | Unset = UNSET
    categories: list[str] | Unset = UNSET
    verified: bool | Unset = UNSET
    identity: str | Unset = UNSET
    verified_by: str | Unset = UNSET
    confidence: str | Unset = UNSET
    first_seen: datetime.date | Unset = UNSET
    last_seen: datetime.date | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        provider = self.provider

        provider_name = self.provider_name

        agents: list[str] | Unset = UNSET
        if not isinstance(self.agents, Unset):
            agents = self.agents

        categories: list[str] | Unset = UNSET
        if not isinstance(self.categories, Unset):
            categories = self.categories

        verified = self.verified

        identity = self.identity

        verified_by = self.verified_by

        confidence = self.confidence

        first_seen: str | Unset = UNSET
        if not isinstance(self.first_seen, Unset):
            first_seen = self.first_seen.isoformat()

        last_seen: str | Unset = UNSET
        if not isinstance(self.last_seen, Unset):
            last_seen = self.last_seen.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if provider is not UNSET:
            field_dict["provider"] = provider
        if provider_name is not UNSET:
            field_dict["provider_name"] = provider_name
        if agents is not UNSET:
            field_dict["agents"] = agents
        if categories is not UNSET:
            field_dict["categories"] = categories
        if verified is not UNSET:
            field_dict["verified"] = verified
        if identity is not UNSET:
            field_dict["identity"] = identity
        if verified_by is not UNSET:
            field_dict["verified_by"] = verified_by
        if confidence is not UNSET:
            field_dict["confidence"] = confidence
        if first_seen is not UNSET:
            field_dict["first_seen"] = first_seen
        if last_seen is not UNSET:
            field_dict["last_seen"] = last_seen

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        provider = d.pop("provider", UNSET)

        provider_name = d.pop("provider_name", UNSET)

        agents = cast(list[str], d.pop("agents", UNSET))

        categories = cast(list[str], d.pop("categories", UNSET))

        verified = d.pop("verified", UNSET)

        identity = d.pop("identity", UNSET)

        verified_by = d.pop("verified_by", UNSET)

        confidence = d.pop("confidence", UNSET)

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

        bot_detail = cls(
            provider=provider,
            provider_name=provider_name,
            agents=agents,
            categories=categories,
            verified=verified,
            identity=identity,
            verified_by=verified_by,
            confidence=confidence,
            first_seen=first_seen,
            last_seen=last_seen,
        )

        bot_detail.additional_properties = d
        return bot_detail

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
