from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.user_agent_verdict_verdict import UserAgentVerdictVerdict

T = TypeVar("T", bound="UserAgentVerdict")


@_attrs_define
class UserAgentVerdict:
    """What the `User-Agent` you sent says it is, and whether the address bears that out. From the `scale` tier, and only
    when you send one.

        Attributes:
            agent (str): The browser, app or bot that the `User-Agent` names, such as `Chrome` or `Googlebot`. `Unknown`
                when it names none. Example: Googlebot.
            kind (str): What sort of client the `User-Agent` names: `browser`, `inapp` (a browser inside an app),
                `automation` (a browser that a program drives), `bot`, `ai-bot`, `http-client` (a script or a library) or
                `unknown`. Example: bot.
            verdict (UserAgentVerdictVerdict): `verified`: a bot whose operator vouches for this address, so it is what it
                says. `spoofed`: it uses the name of a bot whose operator vouches for other addresses, and not for this one.
                `unverifiable`: a bot, with nothing published to check it against, or an address that may still be its
                operator's. `not_bot`: it doesn't say it is a bot. A script may not say so either, so read `kind` as well.
                Example: verified.
    """

    agent: str
    kind: str
    verdict: UserAgentVerdictVerdict
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        agent = self.agent

        kind = self.kind

        verdict = self.verdict.value

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "agent": agent,
                "kind": kind,
                "verdict": verdict,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        agent = d.pop("agent")

        kind = d.pop("kind")

        verdict = UserAgentVerdictVerdict(d.pop("verdict"))

        user_agent_verdict = cls(
            agent=agent,
            kind=kind,
            verdict=verdict,
        )

        user_agent_verdict.additional_properties = d
        return user_agent_verdict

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
