from http import HTTPStatus
from typing import Any
from urllib.parse import quote
from uuid import UUID

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.account_rc import AccountRc
from ...models.delivery_refusal import DeliveryRefusal
from ...models.delivery_test_result import DeliveryTestResult
from ...types import Response


def _get_kwargs(
    id: UUID,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/iam/delivery/destinations/{id}/test".format(
            id=quote(str(id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> AccountRc | DeliveryRefusal | DeliveryTestResult | None:
    if response.status_code == 200:
        response_200 = DeliveryTestResult.from_dict(response.json())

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

    if response.status_code == 429:
        response_429 = DeliveryRefusal.from_dict(response.json())

        return response_429

    if response.status_code == 500:
        response_500 = AccountRc.from_dict(response.json())

        return response_500

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[AccountRc | DeliveryRefusal | DeliveryTestResult]:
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
) -> Response[AccountRc | DeliveryRefusal | DeliveryTestResult]:
    """Test

     Connects to the destination, writes a small file and deletes it again, or posts a
    test event to a webhook. It can take a minute and a half when a server doesn't
    answer.

    A test that fails still answers `200`, with `ok` false and the step that failed.
    Your organization's keys and apps get 30 tests an hour between them.

    Takes the `delivery.manage` scope, which a key has once somebody who may manage
    deliveries ticks Manage database delivery on it.

    Args:
        id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AccountRc | DeliveryRefusal | DeliveryTestResult]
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
) -> AccountRc | DeliveryRefusal | DeliveryTestResult | None:
    """Test

     Connects to the destination, writes a small file and deletes it again, or posts a
    test event to a webhook. It can take a minute and a half when a server doesn't
    answer.

    A test that fails still answers `200`, with `ok` false and the step that failed.
    Your organization's keys and apps get 30 tests an hour between them.

    Takes the `delivery.manage` scope, which a key has once somebody who may manage
    deliveries ticks Manage database delivery on it.

    Args:
        id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AccountRc | DeliveryRefusal | DeliveryTestResult
    """

    return sync_detailed(
        id=id,
        client=client,
    ).parsed


async def asyncio_detailed(
    id: UUID,
    *,
    client: AuthenticatedClient,
) -> Response[AccountRc | DeliveryRefusal | DeliveryTestResult]:
    """Test

     Connects to the destination, writes a small file and deletes it again, or posts a
    test event to a webhook. It can take a minute and a half when a server doesn't
    answer.

    A test that fails still answers `200`, with `ok` false and the step that failed.
    Your organization's keys and apps get 30 tests an hour between them.

    Takes the `delivery.manage` scope, which a key has once somebody who may manage
    deliveries ticks Manage database delivery on it.

    Args:
        id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AccountRc | DeliveryRefusal | DeliveryTestResult]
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
) -> AccountRc | DeliveryRefusal | DeliveryTestResult | None:
    """Test

     Connects to the destination, writes a small file and deletes it again, or posts a
    test event to a webhook. It can take a minute and a half when a server doesn't
    answer.

    A test that fails still answers `200`, with `ok` false and the step that failed.
    Your organization's keys and apps get 30 tests an hour between them.

    Takes the `delivery.manage` scope, which a key has once somebody who may manage
    deliveries ticks Manage database delivery on it.

    Args:
        id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AccountRc | DeliveryRefusal | DeliveryTestResult
    """

    return (
        await asyncio_detailed(
            id=id,
            client=client,
        )
    ).parsed
