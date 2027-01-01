from http import HTTPStatus
from typing import Any
from urllib.parse import quote
from uuid import UUID

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.account_rc import AccountRc
from ...models.delivery_destination_result import DeliveryDestinationResult
from ...models.delivery_refusal import DeliveryRefusal
from ...types import Response


def _get_kwargs(
    id: UUID,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/iam/delivery/destinations/{id}/activate".format(
            id=quote(str(id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> AccountRc | DeliveryDestinationResult | DeliveryRefusal | None:
    if response.status_code == 200:
        response_200 = DeliveryDestinationResult.from_dict(response.json())

        return response_200

    if response.status_code == 401:
        response_401 = AccountRc.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = AccountRc.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = AccountRc.from_dict(response.json())

        return response_404

    if response.status_code == 409:
        response_409 = DeliveryRefusal.from_dict(response.json())

        return response_409

    if response.status_code == 500:
        response_500 = AccountRc.from_dict(response.json())

        return response_500

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[AccountRc | DeliveryDestinationResult | DeliveryRefusal]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    id: UUID,
    *,
    client: AuthenticatedClient,
) -> Response[AccountRc | DeliveryDestinationResult | DeliveryRefusal]:
    """Activate

     Starts sending. The first files go out within about a minute, and every new build
    after that.

    It needs a passed test of the settings as they are now, and at least one database
    chosen. Whoever may manage deliveries in your organization gets an email when a key
    or an app has set one up.

    Takes the `delivery.manage` scope, which a key has once somebody who may manage
    deliveries ticks Manage database delivery on it.

    Args:
        id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AccountRc | DeliveryDestinationResult | DeliveryRefusal]
    """

    kwargs = _get_kwargs(
        id=id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    id: UUID,
    *,
    client: AuthenticatedClient,
) -> AccountRc | DeliveryDestinationResult | DeliveryRefusal | None:
    """Activate

     Starts sending. The first files go out within about a minute, and every new build
    after that.

    It needs a passed test of the settings as they are now, and at least one database
    chosen. Whoever may manage deliveries in your organization gets an email when a key
    or an app has set one up.

    Takes the `delivery.manage` scope, which a key has once somebody who may manage
    deliveries ticks Manage database delivery on it.

    Args:
        id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AccountRc | DeliveryDestinationResult | DeliveryRefusal
    """

    return sync_detailed(
        id=id,
        client=client,
    ).parsed


async def asyncio_detailed(
    id: UUID,
    *,
    client: AuthenticatedClient,
) -> Response[AccountRc | DeliveryDestinationResult | DeliveryRefusal]:
    """Activate

     Starts sending. The first files go out within about a minute, and every new build
    after that.

    It needs a passed test of the settings as they are now, and at least one database
    chosen. Whoever may manage deliveries in your organization gets an email when a key
    or an app has set one up.

    Takes the `delivery.manage` scope, which a key has once somebody who may manage
    deliveries ticks Manage database delivery on it.

    Args:
        id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AccountRc | DeliveryDestinationResult | DeliveryRefusal]
    """

    kwargs = _get_kwargs(
        id=id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    id: UUID,
    *,
    client: AuthenticatedClient,
) -> AccountRc | DeliveryDestinationResult | DeliveryRefusal | None:
    """Activate

     Starts sending. The first files go out within about a minute, and every new build
    after that.

    It needs a passed test of the settings as they are now, and at least one database
    chosen. Whoever may manage deliveries in your organization gets an email when a key
    or an app has set one up.

    Takes the `delivery.manage` scope, which a key has once somebody who may manage
    deliveries ticks Manage database delivery on it.

    Args:
        id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AccountRc | DeliveryDestinationResult | DeliveryRefusal
    """

    return (
        await asyncio_detailed(
            id=id,
            client=client,
        )
    ).parsed
