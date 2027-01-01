from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.delivery_destination import DeliveryDestination
    from ..models.delivery_destination_result_setup import DeliveryDestinationResultSetup


T = TypeVar("T", bound="DeliveryDestinationResult")


@_attrs_define
class DeliveryDestinationResult:
    """A destination, and what your side needs for it.

    Attributes:
        rc (str): `SUCCESS`, or a code for what went wrong.
        destination (DeliveryDestination): A place your databases are sent to.
        setup (DeliveryDestinationResultSetup): What to set up on your side, by kind. A field is null while it depends
            on
            something you haven't sent yet.

            - `s3`: `trust_policy` and `permissions_policy` for the role, and the `external_id` in the first
            - `s3_compatible`: `permissions_policy`, for a key on AWS
            - `gcs`: `service_account` to grant `role` on the bucket, and `verification_file` with its `path` and `contents`
            - `azure_blob`: `sas_permissions`
            - `sftp`: `public_key` for the login's authorized keys
        signing_secret (str | Unset): A new webhook's signing secret. Only creating one with its `url` answers
            with it.
    """

    rc: str
    destination: DeliveryDestination
    setup: DeliveryDestinationResultSetup
    signing_secret: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        rc = self.rc

        destination = self.destination.to_dict()

        setup = self.setup.to_dict()

        signing_secret = self.signing_secret

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "rc": rc,
                "destination": destination,
                "setup": setup,
            }
        )
        if signing_secret is not UNSET:
            field_dict["signing_secret"] = signing_secret

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.delivery_destination import DeliveryDestination
        from ..models.delivery_destination_result_setup import DeliveryDestinationResultSetup

        d = dict(src_dict)
        rc = d.pop("rc")

        destination = DeliveryDestination.from_dict(d.pop("destination"))

        setup = DeliveryDestinationResultSetup.from_dict(d.pop("setup"))

        signing_secret = d.pop("signing_secret", UNSET)

        delivery_destination_result = cls(
            rc=rc,
            destination=destination,
            setup=setup,
            signing_secret=signing_secret,
        )

        delivery_destination_result.additional_properties = d
        return delivery_destination_result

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
