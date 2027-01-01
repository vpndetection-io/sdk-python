# Changelog

What each release changed for you, newest first. Each line is a commit's summary, linked to its full description and diff. Releases before 5.4.2 are described by their release commits.

## 6.6.2 - 2027-01-01

### Fixes

- Reject ambiguous base URLs before sending a request ([`2fb4bfd`](https://github.com/vpndetection-io/sdk-python/commit/2fb4bfd1a93a69f7924c735757f2442b66b3d821))
- Report a malformed batch error only for its address ([`188f9ba`](https://github.com/vpndetection-io/sdk-python/commit/188f9ba4c43effa550a73d6a2cbcbb27324fe027))
- Check all required fields in every successful checksum response ([`ea5a554`](https://github.com/vpndetection-io/sdk-python/commit/ea5a55453f50ff082020391b194cf88bcd5dbdfa))
- Replace lone surrogates in user agents so lookups still run ([`5bdfbcc`](https://github.com/vpndetection-io/sdk-python/commit/5bdfbcc3b8f463f9abfbd73bf8c9bc9f175730a7))
- Keep asynchronous middleware warnings with their own request ([`c276d94`](https://github.com/vpndetection-io/sdk-python/commit/c276d9491ecc87905c2dbb7c09884bd2cdb36a83))
- Cancel a lookup without waiting for its queued warnings ([`1dcbfe9`](https://github.com/vpndetection-io/sdk-python/commit/1dcbfe9db36a00d74f6f5d3a8e352c35103f7a33))
- Reject nested mappings that can never match a block condition ([`b486f1f`](https://github.com/vpndetection-io/sdk-python/commit/b486f1f39c52f3574b56b6b38d1b95a6bc3d52bb))
- Warn when a client address selector returns a network interface ([`65015c5`](https://github.com/vpndetection-io/sdk-python/commit/65015c5950cfedc976365f86d35d11efe7347f8e))
- Recognize eleven more crawler signatures ([`15b5739`](https://github.com/vpndetection-io/sdk-python/commit/15b5739a91c2f4f68816b2c8db64cb8d304e1e35))
- Require AnyIO 4.17.0 or later ([`43379ce`](https://github.com/vpndetection-io/sdk-python/commit/43379cee18c5fd3db58d14e0521523b71dba7d7b))

## 6.6.1 - 2026-12-29

### Fixes

- Refuse a base_url with an @ past its host, so the API key stays with its host ([`1ad5e09`](https://github.com/vpndetection-io/sdk-python/commit/1ad5e09f77b98e38c749ec9b588838ae1b8f9ff9))
- Middleware: look up an address a proxy wrote with its port ([`88690d2`](https://github.com/vpndetection-io/sdk-python/commit/88690d2c53877affc9aa12afd6780006732c9cf9))
- Middleware: an async on_warn no longer loses its warnings ([`05ea663`](https://github.com/vpndetection-io/sdk-python/commit/05ea663635e20fbb787626502d02fbd7c32f1c9d))
- Give each call its own result.raw, so editing one answer changes no later one ([`dde9461`](https://github.com/vpndetection-io/sdk-python/commit/dde9461ceeddfc1613fdfdd532ee04c2746c2a3d))
- Middleware: recognize three more crawlers ([`61a411f`](https://github.com/vpndetection-io/sdk-python/commit/61a411f0cf87d24540f46ca99f05482fd64b13ff))

## 6.6.0 - 2026-12-28

### Features

- resproxy.match and mobproxy.match say whether the address or its IPv6 block matched ([`ed09f2c`](https://github.com/vpndetection-io/sdk-python/commit/ed09f2c36f2ce4726ffdbc4afe57da4c933b6dd2))

### Fixes

- Middleware: an ip_selector may answer an ipaddress address ([`3571fb4`](https://github.com/vpndetection-io/sdk-python/commit/3571fb4c9b11d814b649703e59df42d508890836))
- Middleware: log a lookup that raises anything but the library's error ([`2e4ee74`](https://github.com/vpndetection-io/sdk-python/commit/2e4ee74091c2c82bfb47b204806b427998c61c08))
- Middleware: a skip that answers a coroutine skips nobody ([`70dc400`](https://github.com/vpndetection-io/sdk-python/commit/70dc400af96baaaa8bff5a9ed7f09421c3483463))
- The wait between retries stops growing at a minute ([`0bfe075`](https://github.com/vpndetection-io/sdk-python/commit/0bfe075bd5eccbeba69a11327594c246b507e0d1))
- An answer of the wrong shape, or past what Python can read, is a server_error ([`7fc07a1`](https://github.com/vpndetection-io/sdk-python/commit/7fc07a17d88698b35e744a816f0caaf9986aef9a))
- A batch that waited on a canceled one asks again as one batch ([`db58dfa`](https://github.com/vpndetection-io/sdk-python/commit/db58dfa3b8bf2637c034712360b331a9380d769a))
- With an API key, a login in base_url no longer takes its place ([`d563c51`](https://github.com/vpndetection-io/sdk-python/commit/d563c5125d7ed10cb8dab21d3b85ab99668a149f))
- download_url hands back only a whole http or https link ([`ae86970`](https://github.com/vpndetection-io/sdk-python/commit/ae86970eb86504805bae04a09eb3b3537a3ee4ab))
- Keep over-long batch lines from failing the addresses sent with them ([`f936c64`](https://github.com/vpndetection-io/sdk-python/commit/f936c64c44a349f39f69b9cbaf2d37f34147e4b3))
- Middleware: recognize five more crawlers ([`a3eb6e6`](https://github.com/vpndetection-io/sdk-python/commit/a3eb6e687e16afec4a4974f2e994bd872d7e0d76))

## 6.5.1 - 2026-12-27

### Fixes

- Middleware: recognize 8 more crawlers ([`d64f906`](https://github.com/vpndetection-io/sdk-python/commit/d64f906d1510cfdf974dafc1869a582a46ab7227))
- Middleware: recognize 4 more crawlers ([`72a7c89`](https://github.com/vpndetection-io/sdk-python/commit/72a7c89b9fa1f76e1f4d69cfff459f9f6c9eec72))
- A null anywhere in a lookup answer is refused ([`71e0d49`](https://github.com/vpndetection-io/sdk-python/commit/71e0d49a196922e9028603b181684362b37a0005))
- Middleware: a base URL that names no lookup API is logged as an error ([`871ceaa`](https://github.com/vpndetection-io/sdk-python/commit/871ceaaa24a1aa914c74047f4690735e4796ec85))
- A user and password in base_url are kept out of printed URLs and sign-in links ([`297d08c`](https://github.com/vpndetection-io/sdk-python/commit/297d08caa20f14b74ed5faf9e9d790b7b89eee44))
- A download that cannot be fetched or read fails as a network error ([`deb9190`](https://github.com/vpndetection-io/sdk-python/commit/deb9190c935a22454a3db77f736908cf3ba40c58))
- print(vars(client)) no longer shows the API key ([`208779e`](https://github.com/vpndetection-io/sdk-python/commit/208779eb02150544ec11f261f16f3aac29e7b3b6))
- A base_url no request can be sent to is refused where the client is built ([`5b85254`](https://github.com/vpndetection-io/sdk-python/commit/5b85254dab93cfbdbeb19cdd93270deeec4e74c2))
- Package metadata: list Python 3.15 ([`4852c81`](https://github.com/vpndetection-io/sdk-python/commit/4852c810999ebc69c0f0a337968d3283dc2d7ad5))
- Middleware: a depth or a term it cannot use is refused where it is set ([`61664c3`](https://github.com/vpndetection-io/sdk-python/commit/61664c343269c05dcb8c1db8661452c2b91d92e2))
- Text no request can hold, and a huge timeout, fail as the library's own errors ([`2f5e550`](https://github.com/vpndetection-io/sdk-python/commit/2f5e550495b8fb4ebdeeb6d28027bd715889e8a5))
- Middleware: an async skip or ip_selector is refused where it is set ([`77e7a6b`](https://github.com/vpndetection-io/sdk-python/commit/77e7a6b34ebd7b9f77eb032a772dc1ba01e44d7d))
- Middleware: printing its options no longer shows the API key or a base_url password ([`85f8f28`](https://github.com/vpndetection-io/sdk-python/commit/85f8f2807e01b795adf7859b294566ca93573a5e))

## 6.5.0 - 2026-12-25

### Features

- Middleware: recognize 7 more crawlers ([`522aaea`](https://github.com/vpndetection-io/sdk-python/commit/522aaea04b86f8e4c0585bf4e678b56a18fd36be))

### Fixes

- lookup refuses text that is no IP address, with nothing sent ([`fe1641f`](https://github.com/vpndetection-io/sdk-python/commit/fe1641f80d3325932dc06f565747e70f391549a9))
- Refuse an answer whose detail object or list is null, instead of dropping it ([`d2438a7`](https://github.com/vpndetection-io/sdk-python/commit/d2438a75a6f86db68bb8de5edce18149e15afa33))

## 6.4.0 - 2026-12-24

### Features

- Middleware: a failed lookup and a missing key are logged ([`1499e35`](https://github.com/vpndetection-io/sdk-python/commit/1499e355d6ed8755871c333358d27e6c923ae174))
- Middleware: allow_bots sends the User-Agent of 8 more named crawlers ([`dac9e2d`](https://github.com/vpndetection-io/sdk-python/commit/dac9e2d7cbef5b21e274c001d0268a8fc938b234))

### Fixes

- AsyncVPNDetection: serve one event loop after another, or several at once ([`6d11fc2`](https://github.com/vpndetection-io/sdk-python/commit/6d11fc2a786b6da65a33f4f1f098277e6eaf52bc))
- Middleware: report a condition on any member the answer lacks, at any depth ([`73599ef`](https://github.com/vpndetection-io/sdk-python/commit/73599ef72827b8d21a18431a82a9c98a3ed5b8c5))
- Middleware: cut a long User-Agent to the 1,024 bytes the API reads ([`e53feac`](https://github.com/vpndetection-io/sdk-python/commit/e53feacaf17767079a36ae02619dea85fbade87f))
- Middleware: an any-of entry with no term matches nothing ([`9e7d929`](https://github.com/vpndetection-io/sdk-python/commit/9e7d9290f4c96b05e9ce3f2694d86fbbb0be0895))
- Spec 2026.12.23: doc comments say who can use each OAuth flow and which databases are open ([`8cc80f9`](https://github.com/vpndetection-io/sdk-python/commit/8cc80f91a653976b5b982f67389f5586f3ddcd3d))

## 6.3.4 - 2026-12-23

### Fixes

- Middleware: the spent-quota log never repeats text that is no address ([`ec84460`](https://github.com/vpndetection-io/sdk-python/commit/ec844607f0c834151b2516a5ae1bf29a14504fad))
- Middleware: timeout=None and retries=None are the middleware's defaults ([`e2f69e8`](https://github.com/vpndetection-io/sdk-python/commit/e2f69e8648a6966f521e81b7e424b11403e2e2ac))
- Middleware: a bound whose limit is no number is refused when built ([`5806bec`](https://github.com/vpndetection-io/sdk-python/commit/5806bec050624fad46176de589d96a9603abe687))
- Middleware: allow_bots remembers only a public address, under its canonical text ([`589543d`](https://github.com/vpndetection-io/sdk-python/commit/589543d90bb6192d0684bc82a7e60f8aaa256a52))
- Middleware: name a non-public or over-quota address without its zone ([`2618d1c`](https://github.com/vpndetection-io/sdk-python/commit/2618d1c12ae8a37eeba343861622d645aacb8cef))
- Middleware: allowBots sends the User-Agent of 14 more named crawlers ([`5737b3d`](https://github.com/vpndetection-io/sdk-python/commit/5737b3dfdda6ef1f13ee3713f2b3a1540d1905ea))

## 6.3.3 - 2026-12-22

### Fixes

- Middleware: allow_bots remembers a long client address as a short digest ([`eaf8d70`](https://github.com/vpndetection-io/sdk-python/commit/eaf8d709147d7ea6e10913e48f08adb0eebb984e))
- Middleware: warn of a non-public client address once, whatever it is ([`285cd5c`](https://github.com/vpndetection-io/sdk-python/commit/285cd5c2141f643b0a261df01cd4a6a3d95ffdf8))
- Zoned bogons: answer every one locally, under the text passed ([`36e12ae`](https://github.com/vpndetection-io/sdk-python/commit/36e12aee2469dd539f38050081dfc7b569b5e46e))
- Spec 2026.12.22: the ISP proxy confidence levels reworded ([`c13d76c`](https://github.com/vpndetection-io/sdk-python/commit/c13d76c624207fba6beb539f7390d6e073e137b3))

## 6.3.2 - 2026-12-21

### Fixes

- Crawler terms: six more bots ([`7df2754`](https://github.com/vpndetection-io/sdk-python/commit/7df275415d72f21cfad3526c2b8c809de5ad8760))
- Dependencies: floor certifi, h11, idna and anyio past their advisories ([`11c8e45`](https://github.com/vpndetection-io/sdk-python/commit/11c8e455cb49f89d8bc645862d70706b3c428123))
- Crawler terms: six more bots ([`dfbeac6`](https://github.com/vpndetection-io/sdk-python/commit/dfbeac678f0c37ffe44b129668a5ec414e192bc2))
- Crawler terms: seven more bots ([`5f1877a`](https://github.com/vpndetection-io/sdk-python/commit/5f1877a568d45ec012ddd6543fc1c0c5b83bb3b4))
- Crawler terms: Adyen and AlertSite ([`fab9ed9`](https://github.com/vpndetection-io/sdk-python/commit/fab9ed9df406b5ef2fd9ec007106239a19fa56e8))
- Crawler terms: four more bots ([`0e9f307`](https://github.com/vpndetection-io/sdk-python/commit/0e9f30715bd863c44d4f1c6a287f5fe9235c526a))
- Capped answer: say the organization's quota is used up ([`db86cd6`](https://github.com/vpndetection-io/sdk-python/commit/db86cd6c87922d79373870c52135dceaa75df314))
- Crawler terms: nine more bots ([`60b4b97`](https://github.com/vpndetection-io/sdk-python/commit/60b4b9741f7f8bddb34a4489d34c9c8c204c0a11))
- Spec 2026.12.14.3: a paid plan answers its own fields ([`11890df`](https://github.com/vpndetection-io/sdk-python/commit/11890df902bfbb372f882a8f141f68621bb902bc))
- Crawler terms: daum/ and www.deadlinkchecker.com ([`af658b6`](https://github.com/vpndetection-io/sdk-python/commit/af658b69d7e2905dffc4e31a33859819be0ea30b))
- Spec 2026.12.14: an ISP proxy's medium confidence names no confirmed seller ([`6b24e9c`](https://github.com/vpndetection-io/sdk-python/commit/6b24e9cf070369a30fd5ca6fcfd8c8f8fd6b0502))
- Middleware: allow_bots sends the agents of 5 more crawlers ([`7fa79c2`](https://github.com/vpndetection-io/sdk-python/commit/7fa79c2183f981020ca49d80982dc4add641a381))

## 6.3.1 - 2026-12-13

### Fixes

- Middleware: refuse a skip or a client-address selector that cannot be called where it is built ([`d278618`](https://github.com/vpndetection-io/sdk-python/commit/d27861872247bb5041000d406ece97464f88e736))
- Middleware: allow_bots sends the agents of 4 more crawlers ([`28f7023`](https://github.com/vpndetection-io/sdk-python/commit/28f702338786244c399b961ee8ec2baf4fba74f6))
- Middleware: allow_bots sends the agents of 7 more crawlers ([`7664856`](https://github.com/vpndetection-io/sdk-python/commit/7664856c4d1477fde2a5f35d06582465869e9bb0))
- Cache: one entry for every spelling of an IPv6 address ([`98230f7`](https://github.com/vpndetection-io/sdk-python/commit/98230f7a9ff60740dbcfeac29aad34c341ceb0ce))
- Middleware: allow_bots sends the agents of 9 more crawlers ([`8798d0b`](https://github.com/vpndetection-io/sdk-python/commit/8798d0badb400f2cb4369cbecb7748f5ccef5953))
- Middleware: allow_bots sends the agents of 5 more crawlers ([`c57e4c1`](https://github.com/vpndetection-io/sdk-python/commit/c57e4c197d23788a2137ef948909d24ac090a0cb))
- Middleware: allow_bots sends the agents of 5 more crawlers ([`96ad92e`](https://github.com/vpndetection-io/sdk-python/commit/96ad92e4d241e12fa8b88c5f7959d0ce0d3a9764))
- Spec 2026.12.06: a public proxy flag turns false 90 days after the last sighting ([`c745acd`](https://github.com/vpndetection-io/sdk-python/commit/c745acd716c1c9b03607b84a2566756b4f549473))
- Middleware: allow_bots sends the agents of 36 more crawlers ([`75120d8`](https://github.com/vpndetection-io/sdk-python/commit/75120d883fbee44255293ffa484877867eaf2d85))
- Spec 2026.12.05.2: a proxy flag turns false 90 days after the last sighting ([`c656c9b`](https://github.com/vpndetection-io/sdk-python/commit/c656c9b2df67e309150097e7f5790e5e36cd0956))

## 6.3.0 - 2026-12-05

### Features

- ISP Proxy IP: is_ispproxy and ispproxy on every answer ([`66a654c`](https://github.com/vpndetection-io/sdk-python/commit/66a654cd56782133e013eee1a561ac3dd55ed7ff))
- Middleware: log a spent quota (429 quota_exceeded) once a minute ([`15929af`](https://github.com/vpndetection-io/sdk-python/commit/15929af5e8ff5119746f368852d41b090439bd3b))

## 6.2.3 - 2026-12-02

### Fixes

- Read a tuple of block conditions as a list, and refuse one that is no mapping ([`f594c4d`](https://github.com/vpndetection-io/sdk-python/commit/f594c4d73c373e3d329f5536bb60c618e895e7b4))

## 6.2.2 - 2026-12-02

### Fixes

- Read an optional member sent as null as absent ([`08973fb`](https://github.com/vpndetection-io/sdk-python/commit/08973fb60224ee80d483d67d665925769c192aa4))
- Refuse what is not an address, and take ipaddress addresses in a batch ([`9515baf`](https://github.com/vpndetection-io/sdk-python/commit/9515baff1d28f319dac73e3b1ee0f8ef0dfe1f35))
- Refuse an empty list of block conditions at build ([`c602799`](https://github.com/vpndetection-io/sdk-python/commit/c602799367207f517d703ea728f75ad0eb9d3a98))

## 6.2.1 - 2026-12-01

### Fixes

- Refuse a middleware retry count at build ([`73cdd2a`](https://github.com/vpndetection-io/sdk-python/commit/73cdd2abdd8c7edf4efef09a8bca095615b34948))
- Refuse a cache size or TTL no cache can keep at build ([`e503d03`](https://github.com/vpndetection-io/sdk-python/commit/e503d03f71f0b91c6fb213487ee120d90ee21d87))

## 6.2.0 - 2026-12-01

### Features

- Name the library in every request's User-Agent ([`06011bc`](https://github.com/vpndetection-io/sdk-python/commit/06011bcc0cd3ac2ebc777808a9f0e2fd2d66d1ed))

### Fixes

- Re-pin the spec to 2026.11.30: the identity's credential and the member list, and the cap's wording ([`eb370e0`](https://github.com/vpndetection-io/sdk-python/commit/eb370e04b4aad4ec37f40b11dfbdb0c9dc523ae1))

## 6.1.0 - 2026-11-29

### Features

- A capped answer raises CappedAnswerError, a VPNDetectionError ([`6c9e410`](https://github.com/vpndetection-io/sdk-python/commit/6c9e41001765c1cda64e3bfa2f717d4b16e75e8e))

## 6.0.0 - 2026-11-29

### Breaking changes

- A capped answer raises quota_exceeded, carrying the basics as result ([`b2f17f6`](https://github.com/vpndetection-io/sdk-python/commit/b2f17f65eaf2b6745c14f8886128e33bd3b8d037))
- Re-pin the spec to 2026.11.29: drop trial_expired and vpn.method ([`fc68be2`](https://github.com/vpndetection-io/sdk-python/commit/fc68be21d7b42f4717f6a066833c2aeb99610034))
- is_vpn and the AS's type read None when an answer leaves them out ([`5a43b82`](https://github.com/vpndetection-io/sdk-python/commit/5a43b82a4dbcb75dfc5f6375bfae70dbf553c4c2))
- Middleware: a capped lookup fails open and logs quota_exceeded once a minute ([`92f92e6`](https://github.com/vpndetection-io/sdk-python/commit/92f92e6dca3d7973e194dac576df93d118caff29))

## 5.25.0 - 2026-11-29

### Features

- Read an answer without is_vpn: a free key past its day's full answers ([`642166f`](https://github.com/vpndetection-io/sdk-python/commit/642166f6044f8a566b2381c8a8eab561034c43cf))

## 5.24.0 - 2026-11-27

### Features

- Read a keyless answer without the AS's type ([`9bbcd81`](https://github.com/vpndetection-io/sdk-python/commit/9bbcd81e14dc3259531c50eb13b6ed2859df81ce))

## 5.23.1 - 2026-11-26

### Fixes

- Middleware: a condition on the verdict is no plan gap for a request that sent no agent ([`65dee3e`](https://github.com/vpndetection-io/sdk-python/commit/65dee3ee3816aabf769524b18d51bbfcef91d31e))

## 5.23.0 - 2026-11-26

### Features

- Middleware: allowBots sends only a crawler's User-Agent, at most four an address ([`c1538b5`](https://github.com/vpndetection-io/sdk-python/commit/c1538b5a2ffcbfeda39b825353418259740af0b9))

## 5.22.1 - 2026-11-25

### Fixes

- README: one paid plan, Data; the entitlement example names it ([`91e04c6`](https://github.com/vpndetection-io/sdk-python/commit/91e04c6fda69294cfc2d92e40726d8d8eccf09f2))
- Spec 2026.11.25: doc comments name a paid plan, the entitlement example the Data plan ([`09c3205`](https://github.com/vpndetection-io/sdk-python/commit/09c32051473ef17a195d592bce652edc112d1ef7))

## 5.22.0 - 2026-11-24

### Fixes

- A condition on a list member, such as pubproxy.protocols or a web row's port, matches any element; before, it never matched ([`9c46ed2`](https://github.com/vpndetection-io/sdk-python/commit/9c46ed207e34c5133597bc9a9934fa53038b3edc))

## 5.21.1 - 2026-11-24

### Fixes

- Re-pin the spec to 2026.11.23, and refuse a detail's first_seen or last_seen that is not a day ([`e1d0a7f`](https://github.com/vpndetection-io/sdk-python/commit/e1d0a7f751872cacc1e158a8b44cfd5ef047063f))

## 5.21.0 - 2026-11-23

### Features

- Send a user agent with a lookup, and let a verified crawler through the middleware ([`f49ebeb`](https://github.com/vpndetection-io/sdk-python/commit/f49ebebb8b74fc32631c9a5d58d344fb8602abe5))

### Fixes

- Re-pin the spec to 2026.11.22: the bot detail's provider wording ([`35865c8`](https://github.com/vpndetection-io/sdk-python/commit/35865c83a00ddd5f7b1ec5b4c3662138a5f1db42))

## 5.20.0 - 2026-11-22

### Features

- Re-pin the spec to 2026.11.21: is_bot and bot, and the AS's country and RPKI status required ([`c9a62b7`](https://github.com/vpndetection-io/sdk-python/commit/c9a62b7be4b2c47a436495e13438c33724d9d574))
- Read is_bot and bot on every answer ([`c25368a`](https://github.com/vpndetection-io/sdk-python/commit/c25368a6bf85417e2abfb5ea6639891b52a93ff1))

### Fixes

- Require the AS's country and RPKI status, as the API always sends them ([`6139511`](https://github.com/vpndetection-io/sdk-python/commit/613951126c8acf1d0b19f726cc66e3cbb23a968c))

## 5.19.0 - 2026-11-20

### Features

- Re-pin the spec to 2026.11.20: the network, service, company and abuse members ([`4e85389`](https://github.com/vpndetection-io/sdk-python/commit/4e853894f10e14fbfd4df4d3f5ef9f0419607f1b))
- Read the network, service, company and abuse members of an answer ([`abd234d`](https://github.com/vpndetection-io/sdk-python/commit/abd234d2a0bfbd21feb400ed16b1208537033671))

### Fixes

- Cache a spent trial's or a reached cap's answer for a minute at most ([`4a2ff93`](https://github.com/vpndetection-io/sdk-python/commit/4a2ff93c8b7033be87d8249ee6db5ee8f911274d))
- Describe the free plan's trial without a count or a period ([`61899c2`](https://github.com/vpndetection-io/sdk-python/commit/61899c22ec3f563877eee6f2d0b263b4a1f53d67))

## 5.18.1 - 2026-11-19

### Fixes

- Re-pin the spec to 2026.11.18: a key over plain HTTP is refused ([`117495e`](https://github.com/vpndetection-io/sdk-python/commit/117495e7b28e032329a876e2f70fd8165220cbd6))

## 5.18.0 - 2026-11-18

### Features

- Read cap_reached past a paid plan's overage cap, and re-pin the spec ([`afdba4c`](https://github.com/vpndetection-io/sdk-python/commit/afdba4cde969f9286594b66f7ab9b24805e794ab))

## 5.17.0 - 2026-11-17

### Features

- Hand back a vocabulary value this release was not built with, and read the plan's name ([`de76573`](https://github.com/vpndetection-io/sdk-python/commit/de765731a8e5b0b8d83de21ab5d1b6ec21fb22e8))

## 5.16.0 - 2026-11-14

### Features

- Re-pin the spec to 2026.11.14: is_bogon on every answer, and provider_name beside each provider ([`7ff4f74`](https://github.com/vpndetection-io/sdk-python/commit/7ff4f742d0e6fb9f9788fff36501c4ccc7970b39))

### Fixes

- Re-pin the spec to 2026.11.12: plainer words on the 401 and the batch rate limit ([`86edbd5`](https://github.com/vpndetection-io/sdk-python/commit/86edbd5fd851b6b7235693a41b618777ca1c64ab))
- Say that a batch request of one address is answered as its lookup ([`b16159a`](https://github.com/vpndetection-io/sdk-python/commit/b16159a9672a6b01da9cfb6e9e5eb76613d77202))

## 5.15.2 - 2026-11-11

### Fixes

- Say Unlimited, the free plan, never the Unlimited tier, and re-pin the spec ([`bd6dbdd`](https://github.com/vpndetection-io/sdk-python/commit/bd6dbdd7cfaf8b23f10d52a69502d747613a4425))

## 5.15.1 - 2026-11-11

### Fixes

- Say the free plan's daily trial, never a trial key, and re-pin the spec ([`d45b58a`](https://github.com/vpndetection-io/sdk-python/commit/d45b58a4b8e90df2a61f4c21ce196fdd3b8cc2de))

## 5.15.0 - 2026-11-11

### Features

- Add trial_expired for a trial key's answers, and re-pin the spec ([`975b383`](https://github.com/vpndetection-io/sdk-python/commit/975b3831ed259a0c2bcce51506bac99d2e47f5fc))

## 5.14.2 - 2026-11-11

### Fixes

- Name the Unlimited tier and its terms, and re-pin the spec ([`b329ab1`](https://github.com/vpndetection-io/sdk-python/commit/b329ab1e0bf4a885c9cc643fa679d2593a7e57d2))

## 5.14.1 - 2026-11-11

### Fixes

- Re-pin the spec's 2026.11.11 rebuild: plainer words on lookups without a key ([`a2052b8`](https://github.com/vpndetection-io/sdk-python/commit/a2052b81acefd4b82dac90500284c793fd1860d6))

## 5.14.0 - 2026-11-11

### Features

- Re-pin the spec to 2026.11.11: a lookup without a key answers more ([`32ea9b5`](https://github.com/vpndetection-io/sdk-python/commit/32ea9b5b996bc5c891748adcb786a105e9ce6ba5))

## 5.13.1 - 2026-11-11

### Fixes

- Refuse a client concurrency that is not a whole number from 1 ([`73716d1`](https://github.com/vpndetection-io/sdk-python/commit/73716d11ca8e97afe94baef75a410b01e4ba6588))
- Re-pin the spec to 2026.11.10: a plainer datacenter proxy description ([`27c6267`](https://github.com/vpndetection-io/sdk-python/commit/27c62675ba716a5d4fc002dac06ed657b6e8e91e))
- Re-pin the spec to 2026.11.08: plainer endpoint descriptions ([`b1476e4`](https://github.com/vpndetection-io/sdk-python/commit/b1476e4c66619dd5d061f83ae228be1abe3a1da5))

## 5.13.0 - 2026-11-07

### Features

- Download the build a database.updated webhook names ([`5cc638d`](https://github.com/vpndetection-io/sdk-python/commit/5cc638db222fa3a8eef9ed9f4b7a36aee98e69ce))

## 5.12.4 - 2026-11-06

### Fixes

- End a device poll for a NaN lifetime, and once a wait hits the deadline ([`52b0dd9`](https://github.com/vpndetection-io/sdk-python/commit/52b0dd96167b102b18ee1ad800e2c506348632e7))

## 5.12.3 - 2026-10-28

### Fixes

- Read a date-time whose T or Z is lowercase ([`4778c40`](https://github.com/vpndetection-io/sdk-python/commit/4778c40414a3fd39e441b290cff5ec2a2bd5017f))

## 5.12.2 - 2026-10-26

### Fixes

- Re-pin the spec to 2026.10.25: Retry-After on myip's 429 ([`7312f09`](https://github.com/vpndetection-io/sdk-python/commit/7312f091f366cc4d09680f70d4b6c5ed6d7ed054))

## 5.12.1 - 2026-10-25

### Fixes

- Refuse a retry count that is not a whole number, and non-RFC 3339 dates ([`a993604`](https://github.com/vpndetection-io/sdk-python/commit/a99360440a02271ef5306aa969e7da8ec517e134))

## 5.12.0 - 2026-10-23

### Features

- Add oauth.register, for RFC 7591 dynamic client registration ([`73c5a7d`](https://github.com/vpndetection-io/sdk-python/commit/73c5a7dc1188b9bef36906060d04ebaf437fd114))

## 5.11.1 - 2026-10-22

### Fixes

- Retry an answer whose member has the wrong type, at any depth ([`adc6992`](https://github.com/vpndetection-io/sdk-python/commit/adc6992c1eb42c35a08725eedd51a062606d278c))

## 5.11.0 - 2026-10-20

### Features

- Add location and asn to lookup results, a bogon's included ([`7c3c51e`](https://github.com/vpndetection-io/sdk-python/commit/7c3c51e57174171193d76825f3d6e9cbfe5a69a3))
- Read open on databases and downloads, and mark vpn.method deprecated ([`7253d88`](https://github.com/vpndetection-io/sdk-python/commit/7253d88e7b15c3ff719d88305a4824c31662631e))

## 5.10.0 - 2026-10-19

### Features

- Re-pin the spec to 2026.10.19: num_ports and num_proxies in the pubproxy detail ([`9d74815`](https://github.com/vpndetection-io/sdk-python/commit/9d74815fcaa1f153dd9fe34016cc0ee2a7380360))

## 5.9.0 - 2026-10-18

### Features

- Re-pin the spec to 2026.10.18: is_pubproxy and the pubproxy detail ([`9935f6c`](https://github.com/vpndetection-io/sdk-python/commit/9935f6c0571754e05a50b21051ab1c977c965b15))

## 5.8.0 - 2026-10-17

### Features

- Re-pin the spec to 2026.10.16: dynamic client registration ([`ba70f10`](https://github.com/vpndetection-io/sdk-python/commit/ba70f108b023480203ed2e2afa0c6f9113c651eb))

## 5.7.3 - 2026-10-16

### Fixes

- Re-pin the spec to 2026.10.15: descriptions in US spelling ([`f8795fc`](https://github.com/vpndetection-io/sdk-python/commit/f8795fcb1353b678ab9aeeae9fe04cfdc53f5aef))

## 5.7.2 - 2026-10-15

### Fixes

- Read Retry-After as whole seconds or an HTTP date, nothing else ([`65e7850`](https://github.com/vpndetection-io/sdk-python/commit/65e785016e8196388be4ec49d9a40b2293a6f928))
- Trim the key and the base URL, and refuse a key no header can carry ([`3dd5e91`](https://github.com/vpndetection-io/sdk-python/commit/3dd5e917740454491b943e0b245c69f7a3da7717))
- Classify a 4xx by status, and fail an unreadable 2xx with its status ([`04f9f06`](https://github.com/vpndetection-io/sdk-python/commit/04f9f067361ee5e8a1ce61b9f4b8842740eb67e3))

## 5.7.1 - 2026-10-10

### Fixes

- Re-pin the spec to 2026.10.09: rotating a key needs apikeys.reveal ([`43b0e17`](https://github.com/vpndetection-io/sdk-python/commit/43b0e17da8b6de44bba8c8e8558ecc819a905fce))

## 5.7.0 - 2026-10-06

### Features

- Add the authorization code sign-in, with PKCE ([`136d47c`](https://github.com/vpndetection-io/sdk-python/commit/136d47ca847f7c9003aa51430024d03f02dbee47))

## 5.6.1 - 2026-10-04

### Fixes

- Re-pin the spec to 2026.10.03: metadata needs no license ([`ed0b251`](https://github.com/vpndetection-io/sdk-python/commit/ed0b25152f520b1b7782a39152601d7a20ea1d36))

## 5.6.0 - 2026-10-03

### Features

- Add Guard, a block condition one view applies to the attached answer ([`feba979`](https://github.com/vpndetection-io/sdk-python/commit/feba979ad967533bf8935888ca5d0c53d56bf5e3))

## 5.5.3 - 2026-10-02

### Fixes

- Bound the poll's wait, a long Retry-After and a timeout past 292 years ([`147e07b`](https://github.com/vpndetection-io/sdk-python/commit/147e07b8d55f10f35a58b46833be063a603e93dd))

## 5.5.2 - 2026-09-29

### Fixes

- Recognize 26 more reserved ranges as bogons, as the API does ([`7897696`](https://github.com/vpndetection-io/sdk-python/commit/7897696b8ccdef1df6a2c4fd196d68684f7d89ed))

## 5.5.1 - 2026-09-28

### Fixes

- Judge an IPv4-mapped address as the IPv4 address it carries ([`9f8909a`](https://github.com/vpndetection-io/sdk-python/commit/9f8909a99cc07a6711adceb99bb57842dae773fc))

## 5.5.0 - 2026-09-27

### Features

- Re-pin the spec to 2026.09.26, adding client_id_metadata_document_supported ([`618387d`](https://github.com/vpndetection-io/sdk-python/commit/618387d61fda8ee2bdbea10d6eaed04029a39f91))

## 5.4.2 - 2026-09-25

### Fixes

- Share one request per address between concurrent misses ([`4287790`](https://github.com/vpndetection-io/sdk-python/commit/42877901b0dd218126520b67d9c96eff688da459))
