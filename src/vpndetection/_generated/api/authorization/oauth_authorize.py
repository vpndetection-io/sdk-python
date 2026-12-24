from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.oauth_authorize_code_challenge_method import OauthAuthorizeCodeChallengeMethod
from ...models.oauth_authorize_response_type import OauthAuthorizeResponseType
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    client_id: str,
    redirect_uri: str,
    response_type: OauthAuthorizeResponseType,
    code_challenge: str,
    code_challenge_method: OauthAuthorizeCodeChallengeMethod,
    scope: str | Unset = UNSET,
    state: str | Unset = UNSET,
    resource: str | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["client_id"] = client_id

    params["redirect_uri"] = redirect_uri

    json_response_type = response_type.value
    params["response_type"] = json_response_type

    params["code_challenge"] = code_challenge

    json_code_challenge_method = code_challenge_method.value
    params["code_challenge_method"] = json_code_challenge_method

    params["scope"] = scope

    params["state"] = state

    params["resource"] = resource

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/oauth/authorize",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Any | None:
    if response.status_code == 302:
        return None

    if response.status_code == 400:
        return None

    if response.status_code == 429:
        return None

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[Any]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    client_id: str,
    redirect_uri: str,
    response_type: OauthAuthorizeResponseType,
    code_challenge: str,
    code_challenge_method: OauthAuthorizeCodeChallengeMethod,
    scope: str | Unset = UNSET,
    state: str | Unset = UNSET,
    resource: str | Unset = UNSET,
) -> Response[Any]:
    """Authorize

     Where you send a person's browser so that they can approve your app. Open
    it there, and never call it from code.

    `client_id` is one you registered or, with no registration at all, an
    `https` URL that serves your app's metadata as JSON: it names that same
    URL as its `client_id`, sets `token_endpoint_auth_method` to `none` and
    lists your `redirect_uris`. An `https` redirect has to share that URL's
    origin, and one on `127.0.0.1`, `[::1]` or `localhost` matches on any
    port. Such an app is granted `apikeys.use` at most.

    Anything wrong with the request is shown to the person and never sent to
    the redirect address. Anybody can register an app, and an error that
    redirected by itself would let them send people from our address to a
    site of their own (RFC 9700, section 4.11.2). Only the person's answer
    comes back to it: a `code`, or `error` `access_denied`, each with your
    `state` and `iss`.

    Args:
        client_id (str):
        redirect_uri (str):
        response_type (OauthAuthorizeResponseType):
        code_challenge (str):
        code_challenge_method (OauthAuthorizeCodeChallengeMethod):
        scope (str | Unset):
        state (str | Unset):
        resource (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        client_id=client_id,
        redirect_uri=redirect_uri,
        response_type=response_type,
        code_challenge=code_challenge,
        code_challenge_method=code_challenge_method,
        scope=scope,
        state=state,
        resource=resource,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    client_id: str,
    redirect_uri: str,
    response_type: OauthAuthorizeResponseType,
    code_challenge: str,
    code_challenge_method: OauthAuthorizeCodeChallengeMethod,
    scope: str | Unset = UNSET,
    state: str | Unset = UNSET,
    resource: str | Unset = UNSET,
) -> Response[Any]:
    """Authorize

     Where you send a person's browser so that they can approve your app. Open
    it there, and never call it from code.

    `client_id` is one you registered or, with no registration at all, an
    `https` URL that serves your app's metadata as JSON: it names that same
    URL as its `client_id`, sets `token_endpoint_auth_method` to `none` and
    lists your `redirect_uris`. An `https` redirect has to share that URL's
    origin, and one on `127.0.0.1`, `[::1]` or `localhost` matches on any
    port. Such an app is granted `apikeys.use` at most.

    Anything wrong with the request is shown to the person and never sent to
    the redirect address. Anybody can register an app, and an error that
    redirected by itself would let them send people from our address to a
    site of their own (RFC 9700, section 4.11.2). Only the person's answer
    comes back to it: a `code`, or `error` `access_denied`, each with your
    `state` and `iss`.

    Args:
        client_id (str):
        redirect_uri (str):
        response_type (OauthAuthorizeResponseType):
        code_challenge (str):
        code_challenge_method (OauthAuthorizeCodeChallengeMethod):
        scope (str | Unset):
        state (str | Unset):
        resource (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        client_id=client_id,
        redirect_uri=redirect_uri,
        response_type=response_type,
        code_challenge=code_challenge,
        code_challenge_method=code_challenge_method,
        scope=scope,
        state=state,
        resource=resource,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
