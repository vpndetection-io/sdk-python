from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.account_created_apikey import AccountCreatedApikey
from ...models.account_rc import AccountRc
from ...types import Response


def _get_kwargs() -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/iam/apikeys/self/rotate",
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> AccountCreatedApikey | AccountRc | None:
    if response.status_code == 200:
        response_200 = AccountCreatedApikey.from_dict(response.json())

        return response_200

    if response.status_code == 401:
        response_401 = AccountRc.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = AccountRc.from_dict(response.json())

        return response_403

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
) -> Response[AccountCreatedApikey | AccountRc]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
) -> Response[AccountCreatedApikey | AccountRc]:
    """Rotate itself

     Gives the API key that makes this call a new secret and answers with
    it. The secret you called with stops working within seconds, so save
    the new one first thing.

    Takes the `apikeys.create` scope, which a key has once somebody who
    manages your keys ticks Make narrower keys on it.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AccountCreatedApikey | AccountRc]
    """

    kwargs = _get_kwargs()

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
) -> AccountCreatedApikey | AccountRc | None:
    """Rotate itself

     Gives the API key that makes this call a new secret and answers with
    it. The secret you called with stops working within seconds, so save
    the new one first thing.

    Takes the `apikeys.create` scope, which a key has once somebody who
    manages your keys ticks Make narrower keys on it.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AccountCreatedApikey | AccountRc
    """

    return sync_detailed(
        client=client,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
) -> Response[AccountCreatedApikey | AccountRc]:
    """Rotate itself

     Gives the API key that makes this call a new secret and answers with
    it. The secret you called with stops working within seconds, so save
    the new one first thing.

    Takes the `apikeys.create` scope, which a key has once somebody who
    manages your keys ticks Make narrower keys on it.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AccountCreatedApikey | AccountRc]
    """

    kwargs = _get_kwargs()

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
) -> AccountCreatedApikey | AccountRc | None:
    """Rotate itself

     Gives the API key that makes this call a new secret and answers with
    it. The secret you called with stops working within seconds, so save
    the new one first thing.

    Takes the `apikeys.create` scope, which a key has once somebody who
    manages your keys ticks Make narrower keys on it.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AccountCreatedApikey | AccountRc
    """

    return (
        await asyncio_detailed(
            client=client,
        )
    ).parsed
