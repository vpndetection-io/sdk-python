from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.client_registration import ClientRegistration
from ...models.client_registration_request import ClientRegistrationRequest
from ...models.oauth_error import OauthError
from ...types import Response


def _get_kwargs(
    *,
    body: ClientRegistrationRequest,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/oauth/register",
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> ClientRegistration | OauthError | None:
    if response.status_code == 201:
        response_201 = ClientRegistration.from_dict(response.json())

        return response_201

    if response.status_code == 400:
        response_400 = OauthError.from_dict(response.json())

        return response_400

    if response.status_code == 500:
        response_500 = OauthError.from_dict(response.json())

        return response_500

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[ClientRegistration | OauthError]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: ClientRegistrationRequest,
) -> Response[ClientRegistration | OauthError]:
    """Register

     Registers an app that can't publish its metadata at a URL of its own
    (RFC 7591). Post the metadata as JSON and use the `client_id` you get at
    `/oauth/authorize` and `/oauth/token`. Nothing is kept until a person
    approves the app, so registering twice does no harm.

    A redirect address is `https` on a public host, or `http` on
    `127.0.0.1`, `[::1]` or `localhost`, where any port matches. A custom
    scheme is refused, and so is a host on one of our domains.

    The person reads `client_name` as your own claim, beside the host you
    redirect to. One that is blank, has our name in it, or mixes Latin
    letters with Cyrillic or Greek, is shown as an unnamed application.

    There is no client secret, whatever you ask for:
    `token_endpoint_auth_method` comes back `none`, and PKCE proves each
    sign-in. The most an app can be granted is `apikeys.use`: our MCP server
    looks addresses up with the key the person picked, and the app never
    sees that key.

    Args:
        body (ClientRegistrationRequest): An app's metadata, as RFC 7591 names it. Anything that
            isn't listed here is ignored.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ClientRegistration | OauthError]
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
    body: ClientRegistrationRequest,
) -> ClientRegistration | OauthError | None:
    """Register

     Registers an app that can't publish its metadata at a URL of its own
    (RFC 7591). Post the metadata as JSON and use the `client_id` you get at
    `/oauth/authorize` and `/oauth/token`. Nothing is kept until a person
    approves the app, so registering twice does no harm.

    A redirect address is `https` on a public host, or `http` on
    `127.0.0.1`, `[::1]` or `localhost`, where any port matches. A custom
    scheme is refused, and so is a host on one of our domains.

    The person reads `client_name` as your own claim, beside the host you
    redirect to. One that is blank, has our name in it, or mixes Latin
    letters with Cyrillic or Greek, is shown as an unnamed application.

    There is no client secret, whatever you ask for:
    `token_endpoint_auth_method` comes back `none`, and PKCE proves each
    sign-in. The most an app can be granted is `apikeys.use`: our MCP server
    looks addresses up with the key the person picked, and the app never
    sees that key.

    Args:
        body (ClientRegistrationRequest): An app's metadata, as RFC 7591 names it. Anything that
            isn't listed here is ignored.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ClientRegistration | OauthError
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: ClientRegistrationRequest,
) -> Response[ClientRegistration | OauthError]:
    """Register

     Registers an app that can't publish its metadata at a URL of its own
    (RFC 7591). Post the metadata as JSON and use the `client_id` you get at
    `/oauth/authorize` and `/oauth/token`. Nothing is kept until a person
    approves the app, so registering twice does no harm.

    A redirect address is `https` on a public host, or `http` on
    `127.0.0.1`, `[::1]` or `localhost`, where any port matches. A custom
    scheme is refused, and so is a host on one of our domains.

    The person reads `client_name` as your own claim, beside the host you
    redirect to. One that is blank, has our name in it, or mixes Latin
    letters with Cyrillic or Greek, is shown as an unnamed application.

    There is no client secret, whatever you ask for:
    `token_endpoint_auth_method` comes back `none`, and PKCE proves each
    sign-in. The most an app can be granted is `apikeys.use`: our MCP server
    looks addresses up with the key the person picked, and the app never
    sees that key.

    Args:
        body (ClientRegistrationRequest): An app's metadata, as RFC 7591 names it. Anything that
            isn't listed here is ignored.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ClientRegistration | OauthError]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    body: ClientRegistrationRequest,
) -> ClientRegistration | OauthError | None:
    """Register

     Registers an app that can't publish its metadata at a URL of its own
    (RFC 7591). Post the metadata as JSON and use the `client_id` you get at
    `/oauth/authorize` and `/oauth/token`. Nothing is kept until a person
    approves the app, so registering twice does no harm.

    A redirect address is `https` on a public host, or `http` on
    `127.0.0.1`, `[::1]` or `localhost`, where any port matches. A custom
    scheme is refused, and so is a host on one of our domains.

    The person reads `client_name` as your own claim, beside the host you
    redirect to. One that is blank, has our name in it, or mixes Latin
    letters with Cyrillic or Greek, is shown as an unnamed application.

    There is no client secret, whatever you ask for:
    `token_endpoint_auth_method` comes back `none`, and PKCE proves each
    sign-in. The most an app can be granted is `apikeys.use`: our MCP server
    looks addresses up with the key the person picked, and the app never
    sees that key.

    Args:
        body (ClientRegistrationRequest): An app's metadata, as RFC 7591 names it. Anything that
            isn't listed here is ignored.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ClientRegistration | OauthError
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
