from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.account_rc import AccountRc
from ...models.billing_plans import BillingPlans
from ...models.usage_refusal import UsageRefusal
from ...types import Response


def _get_kwargs() -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/iam/billing/plans",
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> AccountRc | BillingPlans | UsageRefusal | None:
    if response.status_code == 200:
        response_200 = BillingPlans.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = UsageRefusal.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = AccountRc.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = AccountRc.from_dict(response.json())

        return response_403

    if response.status_code == 500:
        response_500 = AccountRc.from_dict(response.json())

        return response_500

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[AccountRc | BillingPlans | UsageRefusal]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
) -> Response[AccountRc | BillingPlans | UsageRefusal]:
    """Plans

     Lists every plan you can buy, what each costs, and which one you're on. Each price has a
    `payment_url`.

    Give that link to whoever looks after your billing. It opens the console on the plan you
    picked, for your organization, and shows what they'll be charged before they pay. Nothing
    here spends money by itself, so a program can recommend a plan and a person decides.

    Every working API key can ask this, whichever scopes it has. An OAuth token needs
    `org.read`.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AccountRc | BillingPlans | UsageRefusal]
    """

    kwargs = _get_kwargs()

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
) -> AccountRc | BillingPlans | UsageRefusal | None:
    """Plans

     Lists every plan you can buy, what each costs, and which one you're on. Each price has a
    `payment_url`.

    Give that link to whoever looks after your billing. It opens the console on the plan you
    picked, for your organization, and shows what they'll be charged before they pay. Nothing
    here spends money by itself, so a program can recommend a plan and a person decides.

    Every working API key can ask this, whichever scopes it has. An OAuth token needs
    `org.read`.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AccountRc | BillingPlans | UsageRefusal
    """

    return sync_detailed(
        client=client,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
) -> Response[AccountRc | BillingPlans | UsageRefusal]:
    """Plans

     Lists every plan you can buy, what each costs, and which one you're on. Each price has a
    `payment_url`.

    Give that link to whoever looks after your billing. It opens the console on the plan you
    picked, for your organization, and shows what they'll be charged before they pay. Nothing
    here spends money by itself, so a program can recommend a plan and a person decides.

    Every working API key can ask this, whichever scopes it has. An OAuth token needs
    `org.read`.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AccountRc | BillingPlans | UsageRefusal]
    """

    kwargs = _get_kwargs()

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
) -> AccountRc | BillingPlans | UsageRefusal | None:
    """Plans

     Lists every plan you can buy, what each costs, and which one you're on. Each price has a
    `payment_url`.

    Give that link to whoever looks after your billing. It opens the console on the plan you
    picked, for your organization, and shows what they'll be charged before they pay. Nothing
    here spends money by itself, so a program can recommend a plan and a person decides.

    Every working API key can ask this, whichever scopes it has. An OAuth token needs
    `org.read`.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AccountRc | BillingPlans | UsageRefusal
    """

    return (
        await asyncio_detailed(
            client=client,
        )
    ).parsed
