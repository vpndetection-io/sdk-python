from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.batch_lookup_request import BatchLookupRequest
from ...models.batch_lookup_response import BatchLookupResponse
from ...models.lookup_error import LookupError_
from ...types import Response


def _get_kwargs(
    *,
    body: BatchLookupRequest,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/batch",
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> BatchLookupResponse | LookupError_ | None:
    if response.status_code == 200:
        response_200 = BatchLookupResponse.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = LookupError_.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = LookupError_.from_dict(response.json())

        return response_401

    if response.status_code == 402:
        response_402 = LookupError_.from_dict(response.json())

        return response_402

    if response.status_code == 403:
        response_403 = LookupError_.from_dict(response.json())

        return response_403

    if response.status_code == 413:
        response_413 = LookupError_.from_dict(response.json())

        return response_413

    if response.status_code == 429:
        response_429 = LookupError_.from_dict(response.json())

        return response_429

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[BatchLookupResponse | LookupError_]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    body: BatchLookupRequest,
) -> Response[BatchLookupResponse | LookupError_]:
    """Batch

     Looks up as many as 1,000 addresses in one call, for a month of
    sign-ups or a log you are reading back. Each address counts as one
    lookup and gets the answer `GET /{ip}` would give it. One that is
    listed twice is looked up, and counted, once.

    The answers are in `results` and the failures in `errors`, both keyed
    by the address as you wrote it, so one bad line never spoils the rest.
    Read `errors` as well: when the quota runs out part way, the call
    still says `200`, and each address it no longer covered is a `429` in
    there. A `429` for the whole call is the rate limit, and always has
    `Retry-After`.

    A batch needs a paid plan. On the free plan it is refused with a
    `402`, unless it holds a single address, which is answered like any
    lookup.

    Args:
        body (BatchLookupRequest): The addresses to look up and, if you have them, the `User-
            Agent` headers that came with them.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BatchLookupResponse | LookupError_]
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
    body: BatchLookupRequest,
) -> BatchLookupResponse | LookupError_ | None:
    """Batch

     Looks up as many as 1,000 addresses in one call, for a month of
    sign-ups or a log you are reading back. Each address counts as one
    lookup and gets the answer `GET /{ip}` would give it. One that is
    listed twice is looked up, and counted, once.

    The answers are in `results` and the failures in `errors`, both keyed
    by the address as you wrote it, so one bad line never spoils the rest.
    Read `errors` as well: when the quota runs out part way, the call
    still says `200`, and each address it no longer covered is a `429` in
    there. A `429` for the whole call is the rate limit, and always has
    `Retry-After`.

    A batch needs a paid plan. On the free plan it is refused with a
    `402`, unless it holds a single address, which is answered like any
    lookup.

    Args:
        body (BatchLookupRequest): The addresses to look up and, if you have them, the `User-
            Agent` headers that came with them.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BatchLookupResponse | LookupError_
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: BatchLookupRequest,
) -> Response[BatchLookupResponse | LookupError_]:
    """Batch

     Looks up as many as 1,000 addresses in one call, for a month of
    sign-ups or a log you are reading back. Each address counts as one
    lookup and gets the answer `GET /{ip}` would give it. One that is
    listed twice is looked up, and counted, once.

    The answers are in `results` and the failures in `errors`, both keyed
    by the address as you wrote it, so one bad line never spoils the rest.
    Read `errors` as well: when the quota runs out part way, the call
    still says `200`, and each address it no longer covered is a `429` in
    there. A `429` for the whole call is the rate limit, and always has
    `Retry-After`.

    A batch needs a paid plan. On the free plan it is refused with a
    `402`, unless it holds a single address, which is answered like any
    lookup.

    Args:
        body (BatchLookupRequest): The addresses to look up and, if you have them, the `User-
            Agent` headers that came with them.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BatchLookupResponse | LookupError_]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    body: BatchLookupRequest,
) -> BatchLookupResponse | LookupError_ | None:
    """Batch

     Looks up as many as 1,000 addresses in one call, for a month of
    sign-ups or a log you are reading back. Each address counts as one
    lookup and gets the answer `GET /{ip}` would give it. One that is
    listed twice is looked up, and counted, once.

    The answers are in `results` and the failures in `errors`, both keyed
    by the address as you wrote it, so one bad line never spoils the rest.
    Read `errors` as well: when the quota runs out part way, the call
    still says `200`, and each address it no longer covered is a `429` in
    there. A `429` for the whole call is the rate limit, and always has
    `Retry-After`.

    A batch needs a paid plan. On the free plan it is refused with a
    `402`, unless it holds a single address, which is answered like any
    lookup.

    Args:
        body (BatchLookupRequest): The addresses to look up and, if you have them, the `User-
            Agent` headers that came with them.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BatchLookupResponse | LookupError_
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
