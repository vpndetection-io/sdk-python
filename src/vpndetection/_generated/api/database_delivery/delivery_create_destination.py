from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.account_rc import AccountRc
from ...models.delivery_create_request import DeliveryCreateRequest
from ...models.delivery_destination_result import DeliveryDestinationResult
from ...models.delivery_refusal import DeliveryRefusal
from ...types import Response


def _get_kwargs(
    *,
    body: DeliveryCreateRequest,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/iam/delivery/destinations",
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> AccountRc | DeliveryDestinationResult | DeliveryRefusal | None:
    if response.status_code == 201:
        response_201 = DeliveryDestinationResult.from_dict(response.json())

        return response_201

    if response.status_code == 400:
        response_400 = DeliveryRefusal.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = AccountRc.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = AccountRc.from_dict(response.json())

        return response_403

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
    *,
    client: AuthenticatedClient,
    body: DeliveryCreateRequest,
) -> Response[AccountRc | DeliveryDestinationResult | DeliveryRefusal]:
    """Create

     Adds a place to send your databases to. It starts as a draft and nothing is sent
    until you activate it.

    A `kind` and a `name` are enough to start, and you can send the rest in the same
    call if you know it. The answer's `setup` holds what your side needs: the trust
    policy for an AWS role, the account to grant and the file to place on Google Cloud,
    the SSH key to authorize, or `signing_secret` for a webhook. `next` says what is
    still missing.

    For Amazon S3 you can choose the role's name first and send its ARN here, then make
    the role with the policy that comes back.

    If something in the call is wrong, nothing is added.

    Takes the `delivery.manage` scope, which a key has once somebody who may manage
    deliveries ticks Manage database delivery on it.

    Args:
        body (DeliveryCreateRequest): A new destination.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AccountRc | DeliveryDestinationResult | DeliveryRefusal]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
    body: DeliveryCreateRequest,
) -> AccountRc | DeliveryDestinationResult | DeliveryRefusal | None:
    """Create

     Adds a place to send your databases to. It starts as a draft and nothing is sent
    until you activate it.

    A `kind` and a `name` are enough to start, and you can send the rest in the same
    call if you know it. The answer's `setup` holds what your side needs: the trust
    policy for an AWS role, the account to grant and the file to place on Google Cloud,
    the SSH key to authorize, or `signing_secret` for a webhook. `next` says what is
    still missing.

    For Amazon S3 you can choose the role's name first and send its ARN here, then make
    the role with the policy that comes back.

    If something in the call is wrong, nothing is added.

    Takes the `delivery.manage` scope, which a key has once somebody who may manage
    deliveries ticks Manage database delivery on it.

    Args:
        body (DeliveryCreateRequest): A new destination.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AccountRc | DeliveryDestinationResult | DeliveryRefusal
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: DeliveryCreateRequest,
) -> Response[AccountRc | DeliveryDestinationResult | DeliveryRefusal]:
    """Create

     Adds a place to send your databases to. It starts as a draft and nothing is sent
    until you activate it.

    A `kind` and a `name` are enough to start, and you can send the rest in the same
    call if you know it. The answer's `setup` holds what your side needs: the trust
    policy for an AWS role, the account to grant and the file to place on Google Cloud,
    the SSH key to authorize, or `signing_secret` for a webhook. `next` says what is
    still missing.

    For Amazon S3 you can choose the role's name first and send its ARN here, then make
    the role with the policy that comes back.

    If something in the call is wrong, nothing is added.

    Takes the `delivery.manage` scope, which a key has once somebody who may manage
    deliveries ticks Manage database delivery on it.

    Args:
        body (DeliveryCreateRequest): A new destination.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AccountRc | DeliveryDestinationResult | DeliveryRefusal]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    body: DeliveryCreateRequest,
) -> AccountRc | DeliveryDestinationResult | DeliveryRefusal | None:
    """Create

     Adds a place to send your databases to. It starts as a draft and nothing is sent
    until you activate it.

    A `kind` and a `name` are enough to start, and you can send the rest in the same
    call if you know it. The answer's `setup` holds what your side needs: the trust
    policy for an AWS role, the account to grant and the file to place on Google Cloud,
    the SSH key to authorize, or `signing_secret` for a webhook. `next` says what is
    still missing.

    For Amazon S3 you can choose the role's name first and send its ARN here, then make
    the role with the policy that comes back.

    If something in the call is wrong, nothing is added.

    Takes the `delivery.manage` scope, which a key has once somebody who may manage
    deliveries ticks Manage database delivery on it.

    Args:
        body (DeliveryCreateRequest): A new destination.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AccountRc | DeliveryDestinationResult | DeliveryRefusal
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
