from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.database_checksum_response_200 import DatabaseChecksumResponse200
from ...models.database_format import DatabaseFormat
from ...models.error import Error
from ...types import UNSET, Response


def _get_kwargs(
    *,
    id: str,
    format_: DatabaseFormat,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["id"] = id

    json_format_ = format_.value
    params["format"] = json_format_

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/database/checksum",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> DatabaseChecksumResponse200 | Error | None:
    if response.status_code == 200:
        response_200 = DatabaseChecksumResponse200.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = Error.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = Error.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = Error.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = Error.from_dict(response.json())

        return response_404

    if response.status_code == 503:
        response_503 = Error.from_dict(response.json())

        return response_503

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[DatabaseChecksumResponse200 | Error]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    id: str,
    format_: DatabaseFormat,
) -> Response[DatabaseChecksumResponse200 | Error]:
    """Checksums

     The digests of one file of the current build. Ask for them before you download: when one matches
    your copy, there is nothing new to fetch. Check a new file against them too, before you put it to
    use. If it doesn't match, a new build may have come out in between, so fetch both again before you
    suspect the file.

    Args:
        id (str):
        format_ (DatabaseFormat): `csvgz` is a gzipped CSV. `mmdb` is a file that any MMDB reader
            can look an address up in, without loading the whole of it.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DatabaseChecksumResponse200 | Error]
    """

    kwargs = _get_kwargs(
        id=id,
        format_=format_,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
    id: str,
    format_: DatabaseFormat,
) -> DatabaseChecksumResponse200 | Error | None:
    """Checksums

     The digests of one file of the current build. Ask for them before you download: when one matches
    your copy, there is nothing new to fetch. Check a new file against them too, before you put it to
    use. If it doesn't match, a new build may have come out in between, so fetch both again before you
    suspect the file.

    Args:
        id (str):
        format_ (DatabaseFormat): `csvgz` is a gzipped CSV. `mmdb` is a file that any MMDB reader
            can look an address up in, without loading the whole of it.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DatabaseChecksumResponse200 | Error
    """

    return sync_detailed(
        client=client,
        id=id,
        format_=format_,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    id: str,
    format_: DatabaseFormat,
) -> Response[DatabaseChecksumResponse200 | Error]:
    """Checksums

     The digests of one file of the current build. Ask for them before you download: when one matches
    your copy, there is nothing new to fetch. Check a new file against them too, before you put it to
    use. If it doesn't match, a new build may have come out in between, so fetch both again before you
    suspect the file.

    Args:
        id (str):
        format_ (DatabaseFormat): `csvgz` is a gzipped CSV. `mmdb` is a file that any MMDB reader
            can look an address up in, without loading the whole of it.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DatabaseChecksumResponse200 | Error]
    """

    kwargs = _get_kwargs(
        id=id,
        format_=format_,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    id: str,
    format_: DatabaseFormat,
) -> DatabaseChecksumResponse200 | Error | None:
    """Checksums

     The digests of one file of the current build. Ask for them before you download: when one matches
    your copy, there is nothing new to fetch. Check a new file against them too, before you put it to
    use. If it doesn't match, a new build may have come out in between, so fetch both again before you
    suspect the file.

    Args:
        id (str):
        format_ (DatabaseFormat): `csvgz` is a gzipped CSV. `mmdb` is a file that any MMDB reader
            can look an address up in, without loading the whole of it.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DatabaseChecksumResponse200 | Error
    """

    return (
        await asyncio_detailed(
            client=client,
            id=id,
            format_=format_,
        )
    ).parsed
