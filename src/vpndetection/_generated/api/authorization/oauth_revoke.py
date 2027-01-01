from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.oauth_error import OauthError
from ...models.oauth_revoke_response_200 import OauthRevokeResponse200
from ...models.revoke_request import RevokeRequest
from ...types import Response


def _get_kwargs(
    *,
    body: RevokeRequest,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/oauth/revoke",
    }

    _kwargs["data"] = body.to_dict()
    headers["Content-Type"] = "application/x-www-form-urlencoded"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> OauthError | OauthRevokeResponse200 | None:
    if response.status_code == 200:
        response_200 = OauthRevokeResponse200.from_dict(response.json())

        return response_200

    if response.status_code == 500:
        response_500 = OauthError.from_dict(response.json())

        return response_500

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[OauthError | OauthRevokeResponse200]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: RevokeRequest,
) -> Response[OauthError | OauthRevokeResponse200]:
    """Revoke

     Ends a token (RFC 7009). A refresh token takes the whole authorization
    with it, access tokens too, while an access token ends alone.

    The answer is `200` for any token, real or not, so that nobody can use
    this call to learn which ones are alive.

    Args:
        body (RevokeRequest): The token to end.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[OauthError | OauthRevokeResponse200]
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
    body: RevokeRequest,
) -> OauthError | OauthRevokeResponse200 | None:
    """Revoke

     Ends a token (RFC 7009). A refresh token takes the whole authorization
    with it, access tokens too, while an access token ends alone.

    The answer is `200` for any token, real or not, so that nobody can use
    this call to learn which ones are alive.

    Args:
        body (RevokeRequest): The token to end.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        OauthError | OauthRevokeResponse200
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: RevokeRequest,
) -> Response[OauthError | OauthRevokeResponse200]:
    """Revoke

     Ends a token (RFC 7009). A refresh token takes the whole authorization
    with it, access tokens too, while an access token ends alone.

    The answer is `200` for any token, real or not, so that nobody can use
    this call to learn which ones are alive.

    Args:
        body (RevokeRequest): The token to end.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[OauthError | OauthRevokeResponse200]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    body: RevokeRequest,
) -> OauthError | OauthRevokeResponse200 | None:
    """Revoke

     Ends a token (RFC 7009). A refresh token takes the whole authorization
    with it, access tokens too, while an access token ends alone.

    The answer is `200` for any token, real or not, so that nobody can use
    this call to learn which ones are alive.

    Args:
        body (RevokeRequest): The token to end.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        OauthError | OauthRevokeResponse200
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
