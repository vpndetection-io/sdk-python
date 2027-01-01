from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.usage_ranking_row import UsageRankingRow


T = TypeVar("T", bound="UsageRanking")


@_attrs_define
class UsageRanking:
    """A ranking of your requests or lookups.

    Attributes:
        rc (str): `SUCCESS`, or a code for what went wrong.
        since (datetime.datetime): The start of what is counted, moved back to a whole hour or day.
        until (datetime.datetime): The end, moved on to a whole hour or day.
        by (str): What was ranked.
        total (int | None): What the rows are a share of. Null where only the busiest are kept.
        through (datetime.date | None): The last UTC day whose lookups are sorted. Null for the other rankings, and
            until there is one.
        rows (list[UsageRankingRow]): Largest first.
    """

    rc: str
    since: datetime.datetime
    until: datetime.datetime
    by: str
    total: int | None
    through: datetime.date | None
    rows: list[UsageRankingRow]
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        rc = self.rc

        since = self.since.isoformat()

        until = self.until.isoformat()

        by = self.by

        total: int | None
        total = self.total

        through: None | str
        if isinstance(self.through, datetime.date):
            through = self.through.isoformat()
        else:
            through = self.through

        rows = []
        for rows_item_data in self.rows:
            rows_item = rows_item_data.to_dict()
            rows.append(rows_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "rc": rc,
                "since": since,
                "until": until,
                "by": by,
                "total": total,
                "through": through,
                "rows": rows,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.usage_ranking_row import UsageRankingRow

        d = dict(src_dict)
        rc = d.pop("rc")

        since = datetime.datetime.fromisoformat(d.pop("since"))

        until = datetime.datetime.fromisoformat(d.pop("until"))

        by = d.pop("by")

        def _parse_total(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        total = _parse_total(d.pop("total"))

        def _parse_through(data: object) -> datetime.date | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                through_type_0 = datetime.date.fromisoformat(data)

                return through_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.date | None, data)

        through = _parse_through(d.pop("through"))

        rows = []
        _rows = d.pop("rows")
        for rows_item_data in _rows:
            rows_item = UsageRankingRow.from_dict(rows_item_data)

            rows.append(rows_item)

        usage_ranking = cls(
            rc=rc,
            since=since,
            until=until,
            by=by,
            total=total,
            through=through,
            rows=rows,
        )

        usage_ranking.additional_properties = d
        return usage_ranking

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
