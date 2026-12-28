# [<img src="https://s3.vpndetection.io/vpndetection-public/brand/mark.svg" alt="VPNDetection" height="28"/>](https://vpndetection.io/?utm_source=readme&utm_medium=referral&utm_campaign=sdk-python) VPNDetection Python Client Library

[![PyPI](https://img.shields.io/pypi/v/vpndetection.svg)](https://pypi.org/project/vpndetection/)
[![license](https://img.shields.io/pypi/l/vpndetection.svg)](LICENSE)

Check an IP address for a VPN, a proxy, Tor or a relay from Python, one at a time, under asyncio, or a whole list in one call. This is the official client for [VPNDetection](https://vpndetection.io/?utm_source=readme&utm_medium=referral&utm_campaign=sdk-python), typed throughout, with a cache built in.

## Getting Started

```bash
pip install vpndetection
```

You need Python 3.11 or newer and an API key, which is free [in the console](https://app.vpndetection.io/auth/signup?utm_source=readme&utm_medium=referral&utm_campaign=sdk-python) and takes no card. Put it in `VPNDETECTION_API_KEY`.

Say your marketplace pays its sellers, and every night a script goes over the accounts opened that day before any of them is paid:

```python
import os

from vpndetection import VPNDetection, VPNDetectionError


def decide(result):
    if result.is_relay:
        return "allow"
    if result.is_tor or result.is_vpn:
        return "ask"
    return "allow"


def judge(client, address):
    try:
        return decide(client.lookup(address))
    except VPNDetectionError as err:
        if err.kind in ("unauthorized", "forbidden"):
            raise  # the key doesn't work, so nobody would be checked tonight
        return "record"


opened_today = {
    "ada": "37.120.201.195",
    "ben": "104.28.80.157",
    "cleo": "129.240.118.130",
}

with VPNDetection(os.environ["VPNDETECTION_API_KEY"]) as client:
    for account, address in opened_today.items():
        print(account, judge(client, address))
```

```text
ada ask
ben allow
cleo allow
```

Ada opened her account through NordVPN in Milan, so she types in a code from her email before the first payout. Ben is on iCloud Private Relay, which hides his iPhone's address from the sites he opens in Safari, and he has done nothing to earn a question. That is why `is_relay` is read before the rest. `record` is for the night no answer comes: the account goes on tomorrow's list, because a lookup that failed says nothing about the seller.

A free key answers these flags, the country, the network and the hostname. The VPN's name and the proxy and hosting flags need [a paid plan that answers them](https://vpndetection.io/pricing?utm_source=readme&utm_medium=referral&utm_campaign=sdk-python).

An IPv6 address can be flagged as a residential or mobile proxy because of a neighbor. `match` on `resproxy` and `mobproxy` says which: `address` when this very address was in the proxy network, and `block` when another one in the same home or phone was in the last 7 days, which is weaker evidence.

## Send a list as one batch

With ten thousand addresses, it is tempting to `asyncio.gather` ten thousand lookups. Each of those is a request of its own, and together they run into the rate limit. On a paid plan, `lookup_batch` puts up to 1,000 addresses in a request and sends a few requests side by side:

```python
with VPNDetection(os.environ["VPNDETECTION_API_KEY"]) as client:
    answers = client.lookup_batch(opened_today.values())

for account, address in opened_today.items():
    answer = answers[address]
    if isinstance(answer, VPNDetectionError):
        print(account, "record", answer.kind)
    else:
        print(account, decide(answer))
```

You get a dict with each address as you wrote it, so a repeated address is one entry. **An address that failed has its error as its value**: a typo in the export costs you that line and nothing else, as long as you check for the error before you read a flag. If the quota runs out midway, the addresses already answered keep their answers and the rest carry `quota_exceeded`, which is your list for the next run. Private addresses and cached answers aren't sent.

It takes any iterable of strings or `ipaddress` objects, and a pandas column works once you `dropna()` it, since a missing value stops the whole call. A single string is refused too.

With a free key, keep the loop of the first script. A batch of two addresses or more needs a paid plan, and without one each of them comes back as a `bad_request` with status 402.

## Share one async client

`AsyncVPNDetection` has the same methods, awaited:

```python
import asyncio
import os

from vpndetection import AsyncVPNDetection


async def main():
    async with AsyncVPNDetection(os.environ["VPNDETECTION_API_KEY"]) as client:
        result = await client.lookup("37.120.201.195")
        print(result.is_vpn, result.location.country)  # True IT


asyncio.run(main())
```

Make it when your service starts and close it when the service stops (`await client.aclose()` without the `async with`). The connections and the cache live in the client, so one per request throws both away. When fifty tasks ask about the same address at once, one request goes out and all fifty get its answer.

One async client works on one event loop after another, as each `asyncio.run()` in a test suite or a job worker is, and on several at once. The ordinary client can be shared by threads.

## What to do when a lookup fails

A failed lookup raises `VPNDetectionError`, after two more attempts where another one could help. `err.kind` says what to do now:

| `err.kind` | What happened | For a nightly script |
| --- | --- | --- |
| `quota_exceeded` | your organization's quota is used up, or a paid plan has reached its overage cap | stop, and keep the rest for after the reset |
| `rate_limited` | too many requests at once; `err.retry_after_seconds` is the wait | wait, then send fewer at a time |
| `network`, `server_error` | a timeout, no connection, or a fault of ours | put the account on the next run's list |
| `unauthorized`, `forbidden` | the key is unknown or revoked, or it isn't allowed to make this call or to make it from this server | stop and fix the key |
| `bad_request` | the text isn't an IP address, or your plan has no batches | skip it and look at the export |

`err.status` has the HTTP status and `err.message` our wording. A used-up quota fails every lookup until it resets, so [catch that one by name](https://docs.vpndetection.io/get-started/sdks?utm_source=readme&utm_medium=referral&utm_campaign=sdk-python#when-your-quota-is-used). `CappedAnswerError` is the same kind with an answer attached as `err.result`, for an answer marked `cap_reached`, and the one `except` above covers it. An option that can't work, such as `timeout=0`, is a `ValueError` on the line that sets it.

## Tell Googlebot from a copy

Anyone can put Googlebot in a `User-Agent`. Send the header along with the address and you learn whether Google stands behind both. In this sample and the next ones, `client` is an open one:

```python
agent = "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"
result = client.lookup("66.249.66.1", user_agent=agent)
if result.user_agent is not None:
    print(result.user_agent.verdict)  # verified
```

The same header from a VPN is `spoofed`. `unverifiable` is a bot whose owner publishes nothing to check, and `not_bot` a browser or a script. `user_agent` is `None` unless your plan answers it. For a batch, pass `user_agents`, a dict from address to header. [Real crawlers](https://docs.vpndetection.io/guides/verify-crawlers?utm_source=readme&utm_medium=referral&utm_campaign=sdk-python) builds a rule on it.

## What the client does by itself

| It | By default | Change it with |
| --- | --- | --- |
| caches answers | 10,000 addresses, for an hour | `cache_max_size`, `cache_ttl` in seconds, or `cache=False` |
| tries again | twice | `retries` |
| limits each attempt | to 30 seconds | `timeout`; `None` is no limit here, and on a single call the client's own |
| sends parts of a batch together | 8 at once | `concurrency`, here or on one `lookup_batch` |
| knows private addresses | `10.0.0.1` and its like are answered on the spot, with `is_bogon` true and no quota used | `client.is_bogon(address)`, or `from vpndetection import is_bogon` |
| connects through `httpx` | respects `HTTPS_PROXY` | `transport`, such as an `httpx.MockTransport` in your tests |

With a person waiting, half a minute is too long. `retries` and `timeout` go on a single call too: `client.lookup(address, timeout=2, retries=0)`.

## See what your key has left

```python
mine = client.my_entitlement()
print(mine.plan.name, mine.usage.requests, mine.usage.hard_limit, mine.usage.window_end)
```

`hard_limit` is where answers stop, `None` if they don't, and `window_end` is when the count starts over. The count itself runs a few seconds behind. In code, compare `plan.key`, since `plan.name` is there to be shown. `client.my_ip()` looks up the address your call comes from, which on a server is the server's own; it is asked anew each time, and it counts.

## Keep a database fresh

For old logs by the million, or a machine that can't call out, use a file. Tor IP is open to every organization, so any key with **Download databases** ticked can fetch it:

```python
import hashlib
from pathlib import Path

path = Path("tor_ip_v1.mmdb")
newest = client.database.checksums("tor_ip_v1", "mmdb")["sha256"]
have = hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None
if have != newest:
    client.database.download("tor_ip_v1", "mmdb", path)
```

`download` writes to a `.part` file and moves it over yours once every byte is there, so a program that is reading yesterday's copy goes on reading a whole file. ([Reading it](https://docs.vpndetection.io/get-started/databases?utm_source=readme&utm_medium=referral&utm_campaign=sdk-python) takes the `maxminddb` package.) A link that cannot be fetched, or a transfer that breaks halfway, raises a `network` error, and a full disk its `OSError`; either way your copy is left alone.

`database.list()` has every database we publish, with your license for it and, under `versions`, the IDs that the other calls take. `metadata` describes a database's columns, and `downloads` shows who fetched what. `download_url` hands you a link that soon expires, and `download_bytes` the file in memory, which suits only the small ones. These two and `download` take `build=`, for the build a webhook told you about (each is kept 7 days). Every call here takes a `timeout`, except the two that carry the file. [Fetching files by API](https://docs.vpndetection.io/integrations/database-api?utm_source=readme&utm_medium=referral&utm_campaign=sdk-python) has the rest. For a database you have no license for, [ask for an evaluation](https://vpndetection.io/contact?purpose=evaluation&subject=Evaluation+license&utm_source=readme&utm_medium=referral&utm_campaign=sdk-python).

## For apps that sign people in

Say you write an assistant, and its users have VPNDetection accounts of their own. In a browser they approve your app and pick the API key it may use, and nobody pastes anything. Your app never sees that key. It gets a token for our [MCP server](https://docs.vpndetection.io/integrations/mcp?utm_source=readme&utm_medium=referral&utm_campaign=sdk-python), which looks addresses up on the person's quota, while `lookup` takes a key and no token. The scopes are listed under [Keys and sign-in](https://docs.vpndetection.io/api/auth?utm_source=readme&utm_medium=referral&utm_campaign=sdk-python#oauth-tokens). None of the calls below sends a key, so the client is made without one.

### Sign in with OAuth (device flow)

A command-line program prints a link and a code, and the person finishes in whatever browser is at hand:

```python
from vpndetection import VPNDetection

with VPNDetection() as signin:
    device = signin.oauth.device_authorization(
        "your-client-id", scope="account.read apikeys.read apikeys.reveal"
    )
    print(f"Open {device.verification_uri} and enter {device.user_code}")
    tokens = signin.oauth.poll_device_token("your-client-id", device)

if tokens.apikey is None:
    raise SystemExit("No API key was picked")
client = VPNDetection(tokens.apikey)
```

The poll blocks until they decide. It raises `OauthAccessDeniedError` if they refuse and `OauthExpiredTokenError` if the code runs out. `oauth.revoke("your-client-id", tokens.refresh_token)` ends the sign-in. Only clients we registered ourselves can use this flow and be handed the key, our CLI for one. An app of yours takes the route below.

### Sign in with OAuth (authorization code)

A web or desktop app sends the browser away and gets it back. Make a new PKCE pair for each sign-in:

```python
from vpndetection import VPNDetection

signin = VPNDetection()
redirect_uri = "http://127.0.0.1:8765/callback"
pkce = signin.oauth.create_pkce()

url = signin.oauth.authorization_url(
    "your-client-id", redirect_uri, pkce.challenge, scope="apikeys.use", state="your-state"
)
# Open url in a browser. It comes back to redirect_uri with code and state.
tokens = signin.oauth.exchange_authorization_code(
    "your-client-id", code, pkce.verifier, redirect_uri
)
```

Make sure `state` is the one you sent before you exchange `code`, since a code is good for one try. What you keep is `tokens.access_token` and `tokens.refresh_token`, since `tokens.apikey` stays `None` for an app of your own. Before the first expires, `oauth.exchange_refresh_token("your-client-id", tokens.refresh_token)` trades the second for a new pair, once. An app can also serve a client metadata document and use its https URL as the client ID.

### Register a client

If you have no client ID and serve no such document, ask for one from the code:

```python
registration = signin.oauth.register(["http://127.0.0.1:8765/callback"], client_name="Your App")
```

`registration.client_id` goes where `your-client-id` stands above. The redirect has to be https with a public host name, or http to the person's own machine, on any port. We keep nothing until somebody approves your app, so it can register again whenever it has lost its ID.

## Store the answer you acted on

A seller will ask in March why a payout was held in December, and by then the address may be somebody else's. Keep the answer with the account as `result.raw`, the JSON as it arrived. `json.dumps(dataclasses.asdict(result))` works until the first answer with a date in it, such as `result.relay.last_seen`, which is a `datetime.date` that `json` refuses. A private address was never sent, so its `raw` is empty.

## None is not False

A field your plan doesn't answer is `None`, which says that nobody looked. `flagged` turns it into `False` for you, so use it only where you know your plan has the field ([which plan has what](https://docs.vpndetection.io/get-started/plans-and-fields?utm_source=readme&utm_medium=referral&utm_campaign=sdk-python#a-missing-field-is-not-false)).

```python
result.is_hosting  # None on a free key
result.flagged("is_hosting")  # False on a free key, even for a server
```

## Other Libraries

There are official VPNDetection client libraries available for many languages including PHP, Python, Go, Java, Ruby, and many popular frameworks such as Django, Rails, and Laravel. See our GitHub at https://github.com/vpndetection-io for more.

## About VPNDetection

VPN Detection API: Accurate anonymity detection identifying VPNs, residential proxies, hosting servers, Tor nodes, CDNs, relays and more.

[<picture><source media="(prefers-color-scheme: dark)" srcset="https://s3.vpndetection.io/vpndetection-public/brand/logo-dark.svg"><img src="https://s3.vpndetection.io/vpndetection-public/brand/logo.svg" alt="VPNDetection" height="40"/></picture>](https://vpndetection.io/?utm_source=readme&utm_medium=referral&utm_campaign=sdk-python)

## License

This project is licensed under the [MIT License](LICENSE).
