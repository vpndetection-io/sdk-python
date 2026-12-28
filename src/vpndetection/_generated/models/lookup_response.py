from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.abuse_contact import AbuseContact
    from ..models.asn import Asn
    from ..models.bit_torrent_detail import BitTorrentDetail
    from ..models.bot_detail import BotDetail
    from ..models.carrier_detail import CarrierDetail
    from ..models.class_detail import ClassDetail
    from ..models.company import Company
    from ..models.dns_resolver_detail import DnsResolverDetail
    from ..models.ispproxy_detail import IspproxyDetail
    from ..models.location import Location
    from ..models.proxy_detail import ProxyDetail
    from ..models.pubproxy_detail import PubproxyDetail
    from ..models.satellite_detail import SatelliteDetail
    from ..models.smtp_detail import SmtpDetail
    from ..models.ssh_detail import SshDetail
    from ..models.user_agent_verdict import UserAgentVerdict
    from ..models.vpn_detail import VpnDetail
    from ..models.web_detail import WebDetail


T = TypeVar("T", bound="LookupResponse")


@_attrs_define
class LookupResponse:
    """What we know about one address. Read `is_relay` first, then `is_tor` and `is_vpn`, then the proxy flags, and
    `is_hosting` last: many relay addresses look like a server's as well, and iPhone users are behind them. A field your
    plan doesn't answer is missing, and nobody checked it, so it isn't `false`. Each field below says from which tier it
    is answered, `starter`, `scale` or `max`, and `plan.tier` in `GET /api/v1/entitlement` is the one you are on. Every
    field by plan: https://docs.vpndetection.io/api#what-each-plan-answers

        Attributes:
            ip (str): The address that was looked up, in its shortest spelling. An IPv4 address written as IPv6
                (`::ffff:1.1.1.1`) comes back as IPv4. Example: 1.1.1.1.
            is_bogon (bool | Unset): Whether the address is private or reserved, such as `10.0.0.5` or `127.0.0.1`. In
                production it means that you looked up your own proxy or load balancer rather than your visitor. Every other
                flag is then `false`. On every plan.
            is_vpn (bool | Unset): Whether the address belongs to a VPN. A VPN we can't name counts too: the flag is `true`
                and `vpn.provider` is empty. On every plan.
            is_hosting (bool | Unset): Whether the address belongs to a hosting or cloud company. The request comes from a
                server, then, and not from somebody's home or phone: a scraper, perhaps, but also a search engine, a webhook you
                asked for, a VPN or a relay. From the `starter` tier.
            is_relay (bool | Unset): Whether the visitor comes through a privacy relay, such as iCloud Private Relay, or
                through a company gateway, such as Zscaler. iPhone users or a whole office can share such an address, so let
                them through before you test any other flag. On every plan.
            is_tor (bool | Unset): Whether the address is a Tor node. Every kind of node counts, so now and then it is a
                volunteer with a node at home, browsing without Tor. On every plan.
            is_cdn (bool | Unset): Whether the address is a CDN's, such as Cloudflare's or Fastly's. If your visitors keep
                showing up with this flag, your code is probably looking up your own CDN in place of them. From the `starter`
                tier.
            is_bot (bool | Unset): Whether an automated client works from the address: a search engine's crawler, an AI
                company's, an uptime monitor, an internet scanner or a webhook sender. The flag is about the address, while
                `user_agent` judges the request itself. From the `starter` tier.
            is_resproxy (bool | Unset): Whether the address was in a residential proxy network in the last 90 days or, for
                IPv6, whether another address in the same home was in the last 7. It is usually somebody's home connection, lent
                to strangers, often without its owner knowing, and by now it may be another household's. Ask for more before you
                refuse. From the `scale` tier.
            is_dcproxy (bool | Unset): Whether a datacenter proxy service sold the address, or ran on it, in the last 90
                days. Nobody lives there, which makes this the clearest of the five proxy flags. From the `scale` tier.
            is_mobproxy (bool | Unset): Whether the address was in a mobile proxy network in the last 90 days or, for IPv6,
                whether another address of the same phone was in the last 7. Phones share IPv4 addresses by the thousand, so one
                phone lent to strangers marks all the others. From the `scale` tier.
            is_ispproxy (bool | Unset): Whether an ISP proxy service sold the address, or ran on it, in the last 90 days: a
                server in a datacenter, on addresses that an internet provider registers or announces, so that it passes for a
                home connection. From the `scale` tier.
            is_pubproxy (bool | Unset): Whether a public proxy, one that anybody can use, listened on the address or sent
                its traffic out from it in the last 90 days. From the `scale` tier.
            is_anycast (bool | Unset): Whether the address is announced from many places at once, as those of public DNS
                servers, CDNs and some company gateways are. It has no one place, so don't act on its `location`. On every plan.
            is_carrier (bool | Unset): Whether the address belongs to a phone network, where thousands of people can share
                one. It is a reason to go easier on the visitor: turn the refusal another flag asks for into a question. From
                the `scale` tier.
            is_satellite (bool | Unset): Whether the address belongs to a satellite internet operator, such as Starlink: a
                home far from any cable, a ship, a plane. Many people share few addresses there, as on a phone network. From the
                `scale` tier.
            is_ssh (bool | Unset): Whether an SSH server answered at the address in the last 90 days, on port 22. It hints
                at a machine more than at a person, so weigh it in a review and never refuse on it alone. From the `scale` tier.
            is_smtp (bool | Unset): Whether a mail server answered at the address in the last 90 days, on port 587. From the
                `scale` tier.
            is_web (bool | Unset): Whether a web server answered at the address in the last 30 days, on port 80 or 443.
                Plenty of homes and offices have one, in a router or a camera. From the `scale` tier.
            is_dns_resolver (bool | Unset): Whether a DNS server answered at the address in the last 90 days. Many of them
                refuse strangers: `dns_resolver.answer_correct` marks the ones that resolve names for anybody. From the `scale`
                tier.
            is_bittorrent (bool | Unset): Whether a BitTorrent client was seen at the address in the last 90 days. Where
                many people share an address, on a VPN or a phone network, it says little about the one in front of you. From
                the `scale` tier.
            vpn (VpnDetail | Unset): Which VPN it is, and when it was last seen on the address. The object is `{}` when
                `is_vpn` is `false`, and otherwise has every field your plan answers, even one with nothing in it. From the
                `starter` tier.
            hosting (ClassDetail | Unset): Whose address it is, for `is_hosting`, `is_relay` and `is_cdn`, and for `is_tor`
                when the node was last seen. The object is `{}` when its flag is `false`, and otherwise has all four fields,
                even one with nothing in it. `relay` and `tor` come on every plan, `hosting` and `cdn` from the `scale` tier.
            relay (ClassDetail | Unset): Whose address it is, for `is_hosting`, `is_relay` and `is_cdn`, and for `is_tor`
                when the node was last seen. The object is `{}` when its flag is `false`, and otherwise has all four fields,
                even one with nothing in it. `relay` and `tor` come on every plan, `hosting` and `cdn` from the `scale` tier.
            tor (ClassDetail | Unset): Whose address it is, for `is_hosting`, `is_relay` and `is_cdn`, and for `is_tor` when
                the node was last seen. The object is `{}` when its flag is `false`, and otherwise has all four fields, even one
                with nothing in it. `relay` and `tor` come on every plan, `hosting` and `cdn` from the `scale` tier.
            cdn (ClassDetail | Unset): Whose address it is, for `is_hosting`, `is_relay` and `is_cdn`, and for `is_tor` when
                the node was last seen. The object is `{}` when its flag is `false`, and otherwise has all four fields, even one
                with nothing in it. `relay` and `tor` come on every plan, `hosting` and `cdn` from the `scale` tier.
            bot (BotDetail | Unset): Whose bot works from the address, what it does, and whether it is what it says. The
                object is `{}` when `is_bot` is `false`. From the `scale` tier.
            resproxy (ProxyDetail | Unset): Which proxy network had the address, and how steadily, over the last 90 days. An
                address in steady use and one that was seen a single time both set the flag, and these numbers tell them apart.
                An IPv6 address can also match because of its neighbors in the same home or phone: `match` says when, and the
                numbers are then the whole block's. The object is `{}` when the flag is `false`, which it becomes 90 days after
                `last_seen`, or 7 when `match` is `block`. On the `max` tier.
            dcproxy (ProxyDetail | Unset): Which proxy network had the address, and how steadily, over the last 90 days. An
                address in steady use and one that was seen a single time both set the flag, and these numbers tell them apart.
                An IPv6 address can also match because of its neighbors in the same home or phone: `match` says when, and the
                numbers are then the whole block's. The object is `{}` when the flag is `false`, which it becomes 90 days after
                `last_seen`, or 7 when `match` is `block`. On the `max` tier.
            mobproxy (ProxyDetail | Unset): Which proxy network had the address, and how steadily, over the last 90 days. An
                address in steady use and one that was seen a single time both set the flag, and these numbers tell them apart.
                An IPv6 address can also match because of its neighbors in the same home or phone: `match` says when, and the
                numbers are then the whole block's. The object is `{}` when the flag is `false`, which it becomes 90 days after
                `last_seen`, or 7 when `match` is `block`. On the `max` tier.
            ispproxy (IspproxyDetail | Unset): Which service sells the address as an ISP proxy, and how sure we are of it.
                The server is in a datacenter while its addresses are an internet provider's, so a look at the network alone
                takes it for a home. The object is `{}` when `is_ispproxy` is `false`, which it becomes 90 days after
                `last_seen`. On the `max` tier.
            pubproxy (PubproxyDetail | Unset): The public proxies at the address over the last 90 days. A proxy has one end
                that listens (`entry`) and one where its traffic comes out (`exit`), and your visitor arrives from an `exit`.
                The object is `{}` when `is_pubproxy` is `false`, which it becomes 90 days after `last_seen`. On the `max` tier.
            carrier (CarrierDetail | Unset): The phone network the address belongs to. The object is `{}` when `is_carrier`
                is `false`. From the `scale` tier.
            satellite (SatelliteDetail | Unset): The satellite operator the address belongs to, and whom it sells to. The
                object is `{}` when `is_satellite` is `false`. From the `scale` tier.
            ssh (SshDetail | Unset): The SSH server that answered at the address. The object is `{}` when `is_ssh` is
                `false`. From the `scale` tier.
            smtp (SmtpDetail | Unset): The mail server that answered at the address. The object is `{}` when `is_smtp` is
                `false`. From the `scale` tier.
            web (list[WebDetail] | Unset): What the web server answered, an entry for each port, the lowest first. `[]` when
                `is_web` is `false`. From the `scale` tier.
            dns_resolver (DnsResolverDetail | Unset): What the DNS server at the address answered. The object is `{}` when
                `is_dns_resolver` is `false`. From the `scale` tier.
            bittorrent (BitTorrentDetail | Unset): The BitTorrent clients seen at the address over the last 90 days. The
                object is `{}` when `is_bittorrent` is `false`. From the `scale` tier.
            location (Location | Unset): Where the address is, which isn't always where the person is: behind a VPN it is
                the server's place, and behind a company gateway the gateway's. The country comes on every plan, and the region,
                city and coordinates from the `starter` tier. When we can't place an address, the fields are there and empty, or
                `0`.
            asn (Asn | Unset): The network that announces the address: who runs the line or the server, and not where the
                visitor is. When no network announces it, `asn` is `0` and the rest is empty. On every plan, with `type` from
                the `starter` tier.
            company (Company | Unset): Who uses the address, often a customer of the network in `asn`. The fields are empty
                when we have no record. On the `max` tier.
            hostname (str | Unset): The name reverse DNS (PTR) gives the address, or an empty string when we know of none.
                Whoever runs the network can put anything there, so take it as a hint and never as proof. On every plan.
            abuse (AbuseContact | Unset): Whom to write to when somebody attacks you or sends spam from the address. The
                fields are empty when we have no contact. On the `max` tier.
            user_agent (UserAgentVerdict | Unset): What the `User-Agent` you sent says it is, and whether the address bears
                that out. From the `scale` tier, and only when you send one.
            cap_reached (bool | Unset): No longer returned, since a key past its quota gets a `429` and no answer. It is
                declared only so that code written for it keeps compiling.
    """

    ip: str
    is_bogon: bool | Unset = UNSET
    is_vpn: bool | Unset = UNSET
    is_hosting: bool | Unset = UNSET
    is_relay: bool | Unset = UNSET
    is_tor: bool | Unset = UNSET
    is_cdn: bool | Unset = UNSET
    is_bot: bool | Unset = UNSET
    is_resproxy: bool | Unset = UNSET
    is_dcproxy: bool | Unset = UNSET
    is_mobproxy: bool | Unset = UNSET
    is_ispproxy: bool | Unset = UNSET
    is_pubproxy: bool | Unset = UNSET
    is_anycast: bool | Unset = UNSET
    is_carrier: bool | Unset = UNSET
    is_satellite: bool | Unset = UNSET
    is_ssh: bool | Unset = UNSET
    is_smtp: bool | Unset = UNSET
    is_web: bool | Unset = UNSET
    is_dns_resolver: bool | Unset = UNSET
    is_bittorrent: bool | Unset = UNSET
    vpn: VpnDetail | Unset = UNSET
    hosting: ClassDetail | Unset = UNSET
    relay: ClassDetail | Unset = UNSET
    tor: ClassDetail | Unset = UNSET
    cdn: ClassDetail | Unset = UNSET
    bot: BotDetail | Unset = UNSET
    resproxy: ProxyDetail | Unset = UNSET
    dcproxy: ProxyDetail | Unset = UNSET
    mobproxy: ProxyDetail | Unset = UNSET
    ispproxy: IspproxyDetail | Unset = UNSET
    pubproxy: PubproxyDetail | Unset = UNSET
    carrier: CarrierDetail | Unset = UNSET
    satellite: SatelliteDetail | Unset = UNSET
    ssh: SshDetail | Unset = UNSET
    smtp: SmtpDetail | Unset = UNSET
    web: list[WebDetail] | Unset = UNSET
    dns_resolver: DnsResolverDetail | Unset = UNSET
    bittorrent: BitTorrentDetail | Unset = UNSET
    location: Location | Unset = UNSET
    asn: Asn | Unset = UNSET
    company: Company | Unset = UNSET
    hostname: str | Unset = UNSET
    abuse: AbuseContact | Unset = UNSET
    user_agent: UserAgentVerdict | Unset = UNSET
    cap_reached: bool | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        ip = self.ip

        is_bogon = self.is_bogon

        is_vpn = self.is_vpn

        is_hosting = self.is_hosting

        is_relay = self.is_relay

        is_tor = self.is_tor

        is_cdn = self.is_cdn

        is_bot = self.is_bot

        is_resproxy = self.is_resproxy

        is_dcproxy = self.is_dcproxy

        is_mobproxy = self.is_mobproxy

        is_ispproxy = self.is_ispproxy

        is_pubproxy = self.is_pubproxy

        is_anycast = self.is_anycast

        is_carrier = self.is_carrier

        is_satellite = self.is_satellite

        is_ssh = self.is_ssh

        is_smtp = self.is_smtp

        is_web = self.is_web

        is_dns_resolver = self.is_dns_resolver

        is_bittorrent = self.is_bittorrent

        vpn: dict[str, Any] | Unset = UNSET
        if not isinstance(self.vpn, Unset):
            vpn = self.vpn.to_dict()

        hosting: dict[str, Any] | Unset = UNSET
        if not isinstance(self.hosting, Unset):
            hosting = self.hosting.to_dict()

        relay: dict[str, Any] | Unset = UNSET
        if not isinstance(self.relay, Unset):
            relay = self.relay.to_dict()

        tor: dict[str, Any] | Unset = UNSET
        if not isinstance(self.tor, Unset):
            tor = self.tor.to_dict()

        cdn: dict[str, Any] | Unset = UNSET
        if not isinstance(self.cdn, Unset):
            cdn = self.cdn.to_dict()

        bot: dict[str, Any] | Unset = UNSET
        if not isinstance(self.bot, Unset):
            bot = self.bot.to_dict()

        resproxy: dict[str, Any] | Unset = UNSET
        if not isinstance(self.resproxy, Unset):
            resproxy = self.resproxy.to_dict()

        dcproxy: dict[str, Any] | Unset = UNSET
        if not isinstance(self.dcproxy, Unset):
            dcproxy = self.dcproxy.to_dict()

        mobproxy: dict[str, Any] | Unset = UNSET
        if not isinstance(self.mobproxy, Unset):
            mobproxy = self.mobproxy.to_dict()

        ispproxy: dict[str, Any] | Unset = UNSET
        if not isinstance(self.ispproxy, Unset):
            ispproxy = self.ispproxy.to_dict()

        pubproxy: dict[str, Any] | Unset = UNSET
        if not isinstance(self.pubproxy, Unset):
            pubproxy = self.pubproxy.to_dict()

        carrier: dict[str, Any] | Unset = UNSET
        if not isinstance(self.carrier, Unset):
            carrier = self.carrier.to_dict()

        satellite: dict[str, Any] | Unset = UNSET
        if not isinstance(self.satellite, Unset):
            satellite = self.satellite.to_dict()

        ssh: dict[str, Any] | Unset = UNSET
        if not isinstance(self.ssh, Unset):
            ssh = self.ssh.to_dict()

        smtp: dict[str, Any] | Unset = UNSET
        if not isinstance(self.smtp, Unset):
            smtp = self.smtp.to_dict()

        web: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.web, Unset):
            web = []
            for web_item_data in self.web:
                web_item = web_item_data.to_dict()
                web.append(web_item)

        dns_resolver: dict[str, Any] | Unset = UNSET
        if not isinstance(self.dns_resolver, Unset):
            dns_resolver = self.dns_resolver.to_dict()

        bittorrent: dict[str, Any] | Unset = UNSET
        if not isinstance(self.bittorrent, Unset):
            bittorrent = self.bittorrent.to_dict()

        location: dict[str, Any] | Unset = UNSET
        if not isinstance(self.location, Unset):
            location = self.location.to_dict()

        asn: dict[str, Any] | Unset = UNSET
        if not isinstance(self.asn, Unset):
            asn = self.asn.to_dict()

        company: dict[str, Any] | Unset = UNSET
        if not isinstance(self.company, Unset):
            company = self.company.to_dict()

        hostname = self.hostname

        abuse: dict[str, Any] | Unset = UNSET
        if not isinstance(self.abuse, Unset):
            abuse = self.abuse.to_dict()

        user_agent: dict[str, Any] | Unset = UNSET
        if not isinstance(self.user_agent, Unset):
            user_agent = self.user_agent.to_dict()

        cap_reached = self.cap_reached

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "ip": ip,
            }
        )
        if is_bogon is not UNSET:
            field_dict["is_bogon"] = is_bogon
        if is_vpn is not UNSET:
            field_dict["is_vpn"] = is_vpn
        if is_hosting is not UNSET:
            field_dict["is_hosting"] = is_hosting
        if is_relay is not UNSET:
            field_dict["is_relay"] = is_relay
        if is_tor is not UNSET:
            field_dict["is_tor"] = is_tor
        if is_cdn is not UNSET:
            field_dict["is_cdn"] = is_cdn
        if is_bot is not UNSET:
            field_dict["is_bot"] = is_bot
        if is_resproxy is not UNSET:
            field_dict["is_resproxy"] = is_resproxy
        if is_dcproxy is not UNSET:
            field_dict["is_dcproxy"] = is_dcproxy
        if is_mobproxy is not UNSET:
            field_dict["is_mobproxy"] = is_mobproxy
        if is_ispproxy is not UNSET:
            field_dict["is_ispproxy"] = is_ispproxy
        if is_pubproxy is not UNSET:
            field_dict["is_pubproxy"] = is_pubproxy
        if is_anycast is not UNSET:
            field_dict["is_anycast"] = is_anycast
        if is_carrier is not UNSET:
            field_dict["is_carrier"] = is_carrier
        if is_satellite is not UNSET:
            field_dict["is_satellite"] = is_satellite
        if is_ssh is not UNSET:
            field_dict["is_ssh"] = is_ssh
        if is_smtp is not UNSET:
            field_dict["is_smtp"] = is_smtp
        if is_web is not UNSET:
            field_dict["is_web"] = is_web
        if is_dns_resolver is not UNSET:
            field_dict["is_dns_resolver"] = is_dns_resolver
        if is_bittorrent is not UNSET:
            field_dict["is_bittorrent"] = is_bittorrent
        if vpn is not UNSET:
            field_dict["vpn"] = vpn
        if hosting is not UNSET:
            field_dict["hosting"] = hosting
        if relay is not UNSET:
            field_dict["relay"] = relay
        if tor is not UNSET:
            field_dict["tor"] = tor
        if cdn is not UNSET:
            field_dict["cdn"] = cdn
        if bot is not UNSET:
            field_dict["bot"] = bot
        if resproxy is not UNSET:
            field_dict["resproxy"] = resproxy
        if dcproxy is not UNSET:
            field_dict["dcproxy"] = dcproxy
        if mobproxy is not UNSET:
            field_dict["mobproxy"] = mobproxy
        if ispproxy is not UNSET:
            field_dict["ispproxy"] = ispproxy
        if pubproxy is not UNSET:
            field_dict["pubproxy"] = pubproxy
        if carrier is not UNSET:
            field_dict["carrier"] = carrier
        if satellite is not UNSET:
            field_dict["satellite"] = satellite
        if ssh is not UNSET:
            field_dict["ssh"] = ssh
        if smtp is not UNSET:
            field_dict["smtp"] = smtp
        if web is not UNSET:
            field_dict["web"] = web
        if dns_resolver is not UNSET:
            field_dict["dns_resolver"] = dns_resolver
        if bittorrent is not UNSET:
            field_dict["bittorrent"] = bittorrent
        if location is not UNSET:
            field_dict["location"] = location
        if asn is not UNSET:
            field_dict["asn"] = asn
        if company is not UNSET:
            field_dict["company"] = company
        if hostname is not UNSET:
            field_dict["hostname"] = hostname
        if abuse is not UNSET:
            field_dict["abuse"] = abuse
        if user_agent is not UNSET:
            field_dict["user_agent"] = user_agent
        if cap_reached is not UNSET:
            field_dict["cap_reached"] = cap_reached

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.abuse_contact import AbuseContact
        from ..models.asn import Asn
        from ..models.bit_torrent_detail import BitTorrentDetail
        from ..models.bot_detail import BotDetail
        from ..models.carrier_detail import CarrierDetail
        from ..models.class_detail import ClassDetail
        from ..models.company import Company
        from ..models.dns_resolver_detail import DnsResolverDetail
        from ..models.ispproxy_detail import IspproxyDetail
        from ..models.location import Location
        from ..models.proxy_detail import ProxyDetail
        from ..models.pubproxy_detail import PubproxyDetail
        from ..models.satellite_detail import SatelliteDetail
        from ..models.smtp_detail import SmtpDetail
        from ..models.ssh_detail import SshDetail
        from ..models.user_agent_verdict import UserAgentVerdict
        from ..models.vpn_detail import VpnDetail
        from ..models.web_detail import WebDetail

        d = dict(src_dict)
        ip = d.pop("ip")

        is_bogon = d.pop("is_bogon", UNSET)

        is_vpn = d.pop("is_vpn", UNSET)

        is_hosting = d.pop("is_hosting", UNSET)

        is_relay = d.pop("is_relay", UNSET)

        is_tor = d.pop("is_tor", UNSET)

        is_cdn = d.pop("is_cdn", UNSET)

        is_bot = d.pop("is_bot", UNSET)

        is_resproxy = d.pop("is_resproxy", UNSET)

        is_dcproxy = d.pop("is_dcproxy", UNSET)

        is_mobproxy = d.pop("is_mobproxy", UNSET)

        is_ispproxy = d.pop("is_ispproxy", UNSET)

        is_pubproxy = d.pop("is_pubproxy", UNSET)

        is_anycast = d.pop("is_anycast", UNSET)

        is_carrier = d.pop("is_carrier", UNSET)

        is_satellite = d.pop("is_satellite", UNSET)

        is_ssh = d.pop("is_ssh", UNSET)

        is_smtp = d.pop("is_smtp", UNSET)

        is_web = d.pop("is_web", UNSET)

        is_dns_resolver = d.pop("is_dns_resolver", UNSET)

        is_bittorrent = d.pop("is_bittorrent", UNSET)

        _vpn = d.pop("vpn", UNSET)
        vpn: VpnDetail | Unset
        if isinstance(_vpn, Unset):
            vpn = UNSET
        else:
            vpn = VpnDetail.from_dict(_vpn)

        _hosting = d.pop("hosting", UNSET)
        hosting: ClassDetail | Unset
        if isinstance(_hosting, Unset):
            hosting = UNSET
        else:
            hosting = ClassDetail.from_dict(_hosting)

        _relay = d.pop("relay", UNSET)
        relay: ClassDetail | Unset
        if isinstance(_relay, Unset):
            relay = UNSET
        else:
            relay = ClassDetail.from_dict(_relay)

        _tor = d.pop("tor", UNSET)
        tor: ClassDetail | Unset
        if isinstance(_tor, Unset):
            tor = UNSET
        else:
            tor = ClassDetail.from_dict(_tor)

        _cdn = d.pop("cdn", UNSET)
        cdn: ClassDetail | Unset
        if isinstance(_cdn, Unset):
            cdn = UNSET
        else:
            cdn = ClassDetail.from_dict(_cdn)

        _bot = d.pop("bot", UNSET)
        bot: BotDetail | Unset
        if isinstance(_bot, Unset):
            bot = UNSET
        else:
            bot = BotDetail.from_dict(_bot)

        _resproxy = d.pop("resproxy", UNSET)
        resproxy: ProxyDetail | Unset
        if isinstance(_resproxy, Unset):
            resproxy = UNSET
        else:
            resproxy = ProxyDetail.from_dict(_resproxy)

        _dcproxy = d.pop("dcproxy", UNSET)
        dcproxy: ProxyDetail | Unset
        if isinstance(_dcproxy, Unset):
            dcproxy = UNSET
        else:
            dcproxy = ProxyDetail.from_dict(_dcproxy)

        _mobproxy = d.pop("mobproxy", UNSET)
        mobproxy: ProxyDetail | Unset
        if isinstance(_mobproxy, Unset):
            mobproxy = UNSET
        else:
            mobproxy = ProxyDetail.from_dict(_mobproxy)

        _ispproxy = d.pop("ispproxy", UNSET)
        ispproxy: IspproxyDetail | Unset
        if isinstance(_ispproxy, Unset):
            ispproxy = UNSET
        else:
            ispproxy = IspproxyDetail.from_dict(_ispproxy)

        _pubproxy = d.pop("pubproxy", UNSET)
        pubproxy: PubproxyDetail | Unset
        if isinstance(_pubproxy, Unset):
            pubproxy = UNSET
        else:
            pubproxy = PubproxyDetail.from_dict(_pubproxy)

        _carrier = d.pop("carrier", UNSET)
        carrier: CarrierDetail | Unset
        if isinstance(_carrier, Unset):
            carrier = UNSET
        else:
            carrier = CarrierDetail.from_dict(_carrier)

        _satellite = d.pop("satellite", UNSET)
        satellite: SatelliteDetail | Unset
        if isinstance(_satellite, Unset):
            satellite = UNSET
        else:
            satellite = SatelliteDetail.from_dict(_satellite)

        _ssh = d.pop("ssh", UNSET)
        ssh: SshDetail | Unset
        if isinstance(_ssh, Unset):
            ssh = UNSET
        else:
            ssh = SshDetail.from_dict(_ssh)

        _smtp = d.pop("smtp", UNSET)
        smtp: SmtpDetail | Unset
        if isinstance(_smtp, Unset):
            smtp = UNSET
        else:
            smtp = SmtpDetail.from_dict(_smtp)

        _web = d.pop("web", UNSET)
        web: list[WebDetail] | Unset = UNSET
        if _web is not UNSET:
            web = []
            for web_item_data in _web:
                web_item = WebDetail.from_dict(web_item_data)

                web.append(web_item)

        _dns_resolver = d.pop("dns_resolver", UNSET)
        dns_resolver: DnsResolverDetail | Unset
        if isinstance(_dns_resolver, Unset):
            dns_resolver = UNSET
        else:
            dns_resolver = DnsResolverDetail.from_dict(_dns_resolver)

        _bittorrent = d.pop("bittorrent", UNSET)
        bittorrent: BitTorrentDetail | Unset
        if isinstance(_bittorrent, Unset):
            bittorrent = UNSET
        else:
            bittorrent = BitTorrentDetail.from_dict(_bittorrent)

        _location = d.pop("location", UNSET)
        location: Location | Unset
        if isinstance(_location, Unset):
            location = UNSET
        else:
            location = Location.from_dict(_location)

        _asn = d.pop("asn", UNSET)
        asn: Asn | Unset
        if isinstance(_asn, Unset):
            asn = UNSET
        else:
            asn = Asn.from_dict(_asn)

        _company = d.pop("company", UNSET)
        company: Company | Unset
        if isinstance(_company, Unset):
            company = UNSET
        else:
            company = Company.from_dict(_company)

        hostname = d.pop("hostname", UNSET)

        _abuse = d.pop("abuse", UNSET)
        abuse: AbuseContact | Unset
        if isinstance(_abuse, Unset):
            abuse = UNSET
        else:
            abuse = AbuseContact.from_dict(_abuse)

        _user_agent = d.pop("user_agent", UNSET)
        user_agent: UserAgentVerdict | Unset
        if isinstance(_user_agent, Unset):
            user_agent = UNSET
        else:
            user_agent = UserAgentVerdict.from_dict(_user_agent)

        cap_reached = d.pop("cap_reached", UNSET)

        lookup_response = cls(
            ip=ip,
            is_bogon=is_bogon,
            is_vpn=is_vpn,
            is_hosting=is_hosting,
            is_relay=is_relay,
            is_tor=is_tor,
            is_cdn=is_cdn,
            is_bot=is_bot,
            is_resproxy=is_resproxy,
            is_dcproxy=is_dcproxy,
            is_mobproxy=is_mobproxy,
            is_ispproxy=is_ispproxy,
            is_pubproxy=is_pubproxy,
            is_anycast=is_anycast,
            is_carrier=is_carrier,
            is_satellite=is_satellite,
            is_ssh=is_ssh,
            is_smtp=is_smtp,
            is_web=is_web,
            is_dns_resolver=is_dns_resolver,
            is_bittorrent=is_bittorrent,
            vpn=vpn,
            hosting=hosting,
            relay=relay,
            tor=tor,
            cdn=cdn,
            bot=bot,
            resproxy=resproxy,
            dcproxy=dcproxy,
            mobproxy=mobproxy,
            ispproxy=ispproxy,
            pubproxy=pubproxy,
            carrier=carrier,
            satellite=satellite,
            ssh=ssh,
            smtp=smtp,
            web=web,
            dns_resolver=dns_resolver,
            bittorrent=bittorrent,
            location=location,
            asn=asn,
            company=company,
            hostname=hostname,
            abuse=abuse,
            user_agent=user_agent,
            cap_reached=cap_reached,
        )

        lookup_response.additional_properties = d
        return lookup_response

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
