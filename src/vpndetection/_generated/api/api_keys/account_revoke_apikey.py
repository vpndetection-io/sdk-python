from http import HTTPStatus
from typing import Any
from urllib.parse import quote
from uuid import UUID

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.account_rc import AccountRc
from ...types import Response


def _get_kwargs(
    id: UUID,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/iam/apikeys/{id}/revoke".format(
            id=quote(str(id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> AccountRc | None:
    if response.status_code == 200:
        response_200 = AccountRc.from_dict(response.json())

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

    if response.status_code == 500:
        response_500 = AccountRc.from_dict(response.json())

        return response_500

    if response.status_code == 502:
        response_502 = AccountRc.from_dict(response.json())

        return response_502

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[AccountRc]:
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
) -> Response[AccountRc]:
    """Revoke

     Stops a key working, for good. It stays in the list with its `revoked_at`, so whatever it did while
    it was alive still has a name, and revoking it a second time does no harm. Takes the
    `apikeys.manage` scope, which only an app we registered can hold.

    Args:
        id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AccountRc]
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
) -> AccountRc | None:
    """Revoke

     Stops a key working, for good. It stays in the list with its `revoked_at`, so whatever it did while
    it was alive still has a name, and revoking it a second time does no harm. Takes the
    `apikeys.manage` scope, which only an app we registered can hold.

    Args:
        id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AccountRc
    """

    return sync_detailed(
        id=id,
        client=client,
    ).parsed


async def asyncio_detailed(
    id: UUID,
    *,
    client: AuthenticatedClient,
) -> Response[AccountRc]:
    """Revoke

     Stops a key working, for good. It stays in the list with its `revoked_at`, so whatever it did while
    it was alive still has a name, and revoking it a second time does no harm. Takes the
    `apikeys.manage` scope, which only an app we registered can hold.

    Args:
        id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AccountRc]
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
) -> AccountRc | None:
    """Revoke

     Stops a key working, for good. It stays in the list with its `revoked_at`, so whatever it did while
    it was alive still has a name, and revoking it a second time does no harm. Takes the
    `apikeys.manage` scope, which only an app we registered can hold.

    Args:
        id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AccountRc
    """

    return (
        await asyncio_detailed(
            id=id,
            client=client,
        )
    ).parsed
