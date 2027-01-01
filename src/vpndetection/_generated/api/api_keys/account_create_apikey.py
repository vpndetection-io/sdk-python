from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.account_create_apikey_request import AccountCreateApikeyRequest
from ...models.account_created_apikey import AccountCreatedApikey
from ...models.account_rc import AccountRc
from ...models.account_refusal import AccountRefusal
from ...types import Response


def _get_kwargs(
    *,
    body: AccountCreateApikeyRequest,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/iam/apikeys",
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> AccountCreatedApikey | AccountRc | AccountRefusal | None:
    if response.status_code == 200:
        response_200 = AccountCreatedApikey.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = AccountRefusal.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = AccountRc.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = AccountRefusal.from_dict(response.json())

        return response_403

    if response.status_code == 409:
        response_409 = AccountRefusal.from_dict(response.json())

        return response_409

    if response.status_code == 429:
        response_429 = AccountRefusal.from_dict(response.json())

        return response_429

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
) -> Response[AccountCreatedApikey | AccountRc | AccountRefusal]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    body: AccountCreateApikeyRequest,
) -> Response[AccountCreatedApikey | AccountRc | AccountRefusal]:
    """Create

     Makes an API key for your organization and answers with its secret,
    which is what your server sends. Put it somewhere safe at once, since
    reading it later takes `reveal` and a scope of its own.

    Say in `allowed_scopes` what the key is for: one made without any can
    neither look an address up nor download a database.

    An API key can make one too, so your own agent gets a key for testing
    and another for the server without anybody opening the console. The
    new key never does more than the one that makes it: the same
    permissions or fewer, from the same addresses or fewer, until the same
    date or sooner. `usage.read`, `alerts.manage`, `delivery.manage` and
    `apikeys.create` are never passed on. The people who manage your keys
    get an email about each, and the new key goes on working after the
    first is revoked. Give a new key half a minute: until it's known
    everywhere, it can be answered `401`.

    Takes the `apikeys.create` scope, which a key has once somebody who
    manages your keys ticks Make narrower keys on it, or `apikeys.manage`,
    which only an app we registered can hold.

    Args:
        body (AccountCreateApikeyRequest): What to call a new key, and what it may do.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AccountCreatedApikey | AccountRc | AccountRefusal]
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
    body: AccountCreateApikeyRequest,
) -> AccountCreatedApikey | AccountRc | AccountRefusal | None:
    """Create

     Makes an API key for your organization and answers with its secret,
    which is what your server sends. Put it somewhere safe at once, since
    reading it later takes `reveal` and a scope of its own.

    Say in `allowed_scopes` what the key is for: one made without any can
    neither look an address up nor download a database.

    An API key can make one too, so your own agent gets a key for testing
    and another for the server without anybody opening the console. The
    new key never does more than the one that makes it: the same
    permissions or fewer, from the same addresses or fewer, until the same
    date or sooner. `usage.read`, `alerts.manage`, `delivery.manage` and
    `apikeys.create` are never passed on. The people who manage your keys
    get an email about each, and the new key goes on working after the
    first is revoked. Give a new key half a minute: until it's known
    everywhere, it can be answered `401`.

    Takes the `apikeys.create` scope, which a key has once somebody who
    manages your keys ticks Make narrower keys on it, or `apikeys.manage`,
    which only an app we registered can hold.

    Args:
        body (AccountCreateApikeyRequest): What to call a new key, and what it may do.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AccountCreatedApikey | AccountRc | AccountRefusal
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: AccountCreateApikeyRequest,
) -> Response[AccountCreatedApikey | AccountRc | AccountRefusal]:
    """Create

     Makes an API key for your organization and answers with its secret,
    which is what your server sends. Put it somewhere safe at once, since
    reading it later takes `reveal` and a scope of its own.

    Say in `allowed_scopes` what the key is for: one made without any can
    neither look an address up nor download a database.

    An API key can make one too, so your own agent gets a key for testing
    and another for the server without anybody opening the console. The
    new key never does more than the one that makes it: the same
    permissions or fewer, from the same addresses or fewer, until the same
    date or sooner. `usage.read`, `alerts.manage`, `delivery.manage` and
    `apikeys.create` are never passed on. The people who manage your keys
    get an email about each, and the new key goes on working after the
    first is revoked. Give a new key half a minute: until it's known
    everywhere, it can be answered `401`.

    Takes the `apikeys.create` scope, which a key has once somebody who
    manages your keys ticks Make narrower keys on it, or `apikeys.manage`,
    which only an app we registered can hold.

    Args:
        body (AccountCreateApikeyRequest): What to call a new key, and what it may do.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AccountCreatedApikey | AccountRc | AccountRefusal]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    body: AccountCreateApikeyRequest,
) -> AccountCreatedApikey | AccountRc | AccountRefusal | None:
    """Create

     Makes an API key for your organization and answers with its secret,
    which is what your server sends. Put it somewhere safe at once, since
    reading it later takes `reveal` and a scope of its own.

    Say in `allowed_scopes` what the key is for: one made without any can
    neither look an address up nor download a database.

    An API key can make one too, so your own agent gets a key for testing
    and another for the server without anybody opening the console. The
    new key never does more than the one that makes it: the same
    permissions or fewer, from the same addresses or fewer, until the same
    date or sooner. `usage.read`, `alerts.manage`, `delivery.manage` and
    `apikeys.create` are never passed on. The people who manage your keys
    get an email about each, and the new key goes on working after the
    first is revoked. Give a new key half a minute: until it's known
    everywhere, it can be answered `401`.

    Takes the `apikeys.create` scope, which a key has once somebody who
    manages your keys ticks Make narrower keys on it, or `apikeys.manage`,
    which only an app we registered can hold.

    Args:
        body (AccountCreateApikeyRequest): What to call a new key, and what it may do.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AccountCreatedApikey | AccountRc | AccountRefusal
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
