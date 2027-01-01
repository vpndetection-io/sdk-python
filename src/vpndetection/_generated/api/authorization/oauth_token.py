from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.oauth_error import OauthError
from ...models.token_request import TokenRequest
from ...models.token_response import TokenResponse
from ...types import Response


def _get_kwargs(
    *,
    body: TokenRequest,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/oauth/token",
    }

    _kwargs["data"] = body.to_dict()
    headers["Content-Type"] = "application/x-www-form-urlencoded"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> OauthError | TokenResponse | None:
    if response.status_code == 200:
        response_200 = TokenResponse.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = OauthError.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = OauthError.from_dict(response.json())

        return response_401

    if response.status_code == 500:
        response_500 = OauthError.from_dict(response.json())

        return response_500

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[OauthError | TokenResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: TokenRequest,
) -> Response[OauthError | TokenResponse]:
    """Token

     Trades a device code, an authorization code or a refresh token for an
    access token, with a new refresh token beside it.

    A device code (`urn:ietf:params:oauth:grant-type:device_code`) answers
    `authorization_pending` until the person has decided, and `slow_down`
    when you ask too often: wait longer from then on.

    An authorization code goes with its `code_verifier` and the same
    `redirect_uri`. It works once, and the first try spends it even when the
    verifier is wrong. A second use also ends what the first one got.

    A refresh token works once as well, so store the new one before you do
    anything else. One that comes back after it was spent is refused, and can
    end the whole authorization, since somebody may have copied it.

    Args:
        body (TokenRequest): What to trade for tokens. Which fields are needed depends on
            `grant_type`.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[OauthError | TokenResponse]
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
    client: AuthenticatedClient | Client,
    body: TokenRequest,
) -> OauthError | TokenResponse | None:
    """Token

     Trades a device code, an authorization code or a refresh token for an
    access token, with a new refresh token beside it.

    A device code (`urn:ietf:params:oauth:grant-type:device_code`) answers
    `authorization_pending` until the person has decided, and `slow_down`
    when you ask too often: wait longer from then on.

    An authorization code goes with its `code_verifier` and the same
    `redirect_uri`. It works once, and the first try spends it even when the
    verifier is wrong. A second use also ends what the first one got.

    A refresh token works once as well, so store the new one before you do
    anything else. One that comes back after it was spent is refused, and can
    end the whole authorization, since somebody may have copied it.

    Args:
        body (TokenRequest): What to trade for tokens. Which fields are needed depends on
            `grant_type`.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        OauthError | TokenResponse
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: TokenRequest,
) -> Response[OauthError | TokenResponse]:
    """Token

     Trades a device code, an authorization code or a refresh token for an
    access token, with a new refresh token beside it.

    A device code (`urn:ietf:params:oauth:grant-type:device_code`) answers
    `authorization_pending` until the person has decided, and `slow_down`
    when you ask too often: wait longer from then on.

    An authorization code goes with its `code_verifier` and the same
    `redirect_uri`. It works once, and the first try spends it even when the
    verifier is wrong. A second use also ends what the first one got.

    A refresh token works once as well, so store the new one before you do
    anything else. One that comes back after it was spent is refused, and can
    end the whole authorization, since somebody may have copied it.

    Args:
        body (TokenRequest): What to trade for tokens. Which fields are needed depends on
            `grant_type`.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[OauthError | TokenResponse]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    body: TokenRequest,
) -> OauthError | TokenResponse | None:
    """Token

     Trades a device code, an authorization code or a refresh token for an
    access token, with a new refresh token beside it.

    A device code (`urn:ietf:params:oauth:grant-type:device_code`) answers
    `authorization_pending` until the person has decided, and `slow_down`
    when you ask too often: wait longer from then on.

    An authorization code goes with its `code_verifier` and the same
    `redirect_uri`. It works once, and the first try spends it even when the
    verifier is wrong. A second use also ends what the first one got.

    A refresh token works once as well, so store the new one before you do
    anything else. One that comes back after it was spent is refused, and can
    end the whole authorization, since somebody may have copied it.

    Args:
        body (TokenRequest): What to trade for tokens. Which fields are needed depends on
            `grant_type`.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        OauthError | TokenResponse
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
