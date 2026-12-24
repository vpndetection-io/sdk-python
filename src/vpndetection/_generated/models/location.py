from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="Location")


@_attrs_define
class Location:
    """Where the address is, which isn't always where the person is: behind a VPN it is the server's place, and behind a
    company gateway the gateway's. The country comes on every plan, and the region, city and coordinates from the
    `starter` tier. When we can't place an address, the fields are there and empty, or `0`.

        Attributes:
            continent (str): The continent's code: `AF`, `AN` (Antarctica), `AS`, `EU`, `NA`, `OC` or `SA`. Example: EU.
            continent_name (str): The continent's name, in English. Example: Europe.
            country (str): The country, as a two-letter ISO 3166-1 code. If you serve only some countries, decide what an
                empty one gets: it means that we don't know. Example: AT.
            country_name (str): The country's name, in English. Example: Austria.
            timezone (str): The time zone at the address, by its IANA name, the way date libraries take it. Example:
                Europe/Vienna.
            currency_code (str): The country's currency, as an ISO 4217 code. This is the one to compare, since many
                countries call theirs a dollar. Example: EUR.
            currency_name (str): The currency's name without its country, so Canada's and Singapore's are both `Dollar`.
                Example: Euro.
            currency_symbol (str): The currency's symbol, or its code for one that we have no symbol for. Example: €.
            flag_emoji (str): The country's flag as an emoji, to print beside its name. Example: 🇦🇹.
            flag_unicode (str): The country's flag as Unicode code points, for a program that can't print the emoji.
                Example: U+1F1E6 U+1F1F9.
            region (str | Unset): The state, province or region. From the `starter` tier. Example: Vienna.
            region_code (str | Unset): The region's ISO 3166-2 code, the one to compare when a rule is about a single state.
                Some regions have none. From the `starter` tier. Example: AT-9.
            city (str | Unset): The city. When all we know is the region or the country, it is the likeliest city there, so
                read `accuracy_radius` before you rely on it. From the `starter` tier. Example: Vienna.
            postal_code (str | Unset): The address's own postal code where we know it, and otherwise the city's main one. It
                is empty in countries that have none, and where we know of none. From the `starter` tier. Example: 1230.
            latitude (float | Unset): The latitude of the city, and not of the visitor's house. From the `starter` tier.
                Example: 48.20849.
            longitude (float | Unset): The longitude of the city. From the `starter` tier. Example: 16.37208.
            accuracy_radius (int | Unset): How far off the place can be, in kilometers: two times in three, the true one is
                within this distance. `20000` is anywhere on Earth, as for an anycast address. From the `starter` tier. Example:
                10.
            geoname_id (str | Unset): The city's ID in GeoNames, to join with other data about places. From the `starter`
                tier. Example: 2761369.
            dma_code (str | Unset): The code of the US television market (DMA) the city is in, such as `501` for New York.
                It is empty outside the US. From the `starter` tier.
            last_changed (str | Unset): The last day this address moved to another place in our data, as `YYYY-MM-DD`. From
                the `starter` tier. Example: 2026-10-06.
    """

    continent: str
    continent_name: str
    country: str
    country_name: str
    timezone: str
    currency_code: str
    currency_name: str
    currency_symbol: str
    flag_emoji: str
    flag_unicode: str
    region: str | Unset = UNSET
    region_code: str | Unset = UNSET
    city: str | Unset = UNSET
    postal_code: str | Unset = UNSET
    latitude: float | Unset = UNSET
    longitude: float | Unset = UNSET
    accuracy_radius: int | Unset = UNSET
    geoname_id: str | Unset = UNSET
    dma_code: str | Unset = UNSET
    last_changed: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        continent = self.continent

        continent_name = self.continent_name

        country = self.country

        country_name = self.country_name

        timezone = self.timezone

        currency_code = self.currency_code

        currency_name = self.currency_name

        currency_symbol = self.currency_symbol

        flag_emoji = self.flag_emoji

        flag_unicode = self.flag_unicode

        region = self.region

        region_code = self.region_code

        city = self.city

        postal_code = self.postal_code

        latitude = self.latitude

        longitude = self.longitude

        accuracy_radius = self.accuracy_radius

        geoname_id = self.geoname_id

        dma_code = self.dma_code

        last_changed = self.last_changed

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "continent": continent,
                "continent_name": continent_name,
                "country": country,
                "country_name": country_name,
                "timezone": timezone,
                "currency_code": currency_code,
                "currency_name": currency_name,
                "currency_symbol": currency_symbol,
                "flag_emoji": flag_emoji,
                "flag_unicode": flag_unicode,
            }
        )
        if region is not UNSET:
            field_dict["region"] = region
        if region_code is not UNSET:
            field_dict["region_code"] = region_code
        if city is not UNSET:
            field_dict["city"] = city
        if postal_code is not UNSET:
            field_dict["postal_code"] = postal_code
        if latitude is not UNSET:
            field_dict["latitude"] = latitude
        if longitude is not UNSET:
            field_dict["longitude"] = longitude
        if accuracy_radius is not UNSET:
            field_dict["accuracy_radius"] = accuracy_radius
        if geoname_id is not UNSET:
            field_dict["geoname_id"] = geoname_id
        if dma_code is not UNSET:
            field_dict["dma_code"] = dma_code
        if last_changed is not UNSET:
            field_dict["last_changed"] = last_changed

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        continent = d.pop("continent")

        continent_name = d.pop("continent_name")

        country = d.pop("country")

        country_name = d.pop("country_name")

        timezone = d.pop("timezone")

        currency_code = d.pop("currency_code")

        currency_name = d.pop("currency_name")

        currency_symbol = d.pop("currency_symbol")

        flag_emoji = d.pop("flag_emoji")

        flag_unicode = d.pop("flag_unicode")

        region = d.pop("region", UNSET)

        region_code = d.pop("region_code", UNSET)

        city = d.pop("city", UNSET)

        postal_code = d.pop("postal_code", UNSET)

        latitude = d.pop("latitude", UNSET)

        longitude = d.pop("longitude", UNSET)

        accuracy_radius = d.pop("accuracy_radius", UNSET)

        geoname_id = d.pop("geoname_id", UNSET)

        dma_code = d.pop("dma_code", UNSET)

        last_changed = d.pop("last_changed", UNSET)

        location = cls(
            continent=continent,
            continent_name=continent_name,
            country=country,
            country_name=country_name,
            timezone=timezone,
            currency_code=currency_code,
            currency_name=currency_name,
            currency_symbol=currency_symbol,
            flag_emoji=flag_emoji,
            flag_unicode=flag_unicode,
            region=region,
            region_code=region_code,
            city=city,
            postal_code=postal_code,
            latitude=latitude,
            longitude=longitude,
            accuracy_radius=accuracy_radius,
            geoname_id=geoname_id,
            dma_code=dma_code,
            last_changed=last_changed,
        )

        location.additional_properties = d
        return location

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
