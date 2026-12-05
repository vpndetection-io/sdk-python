"""The official Python client library for the VPNDetection API.

    import os

    from vpndetection import VPNDetection

    with VPNDetection(os.environ["VPNDETECTION_API_KEY"]) as client:
        print(client.lookup("45.83.91.1").is_vpn)

Create a free API key in the console at https://app.vpndetection.io. See
https://vpndetection.io for the API, and the README for batching, caching and the
licensed dataset downloads.
"""

from ._core import DEFAULT_BASE_URL
from ._generated.models.database import Database
from ._generated.models.database_format_size import DatabaseFormatSize
from ._generated.models.database_metadata import DatabaseMetadata
from ._generated.models.database_metadata_column import DatabaseMetadataColumn
from ._generated.models.database_version import DatabaseVersion
from ._generated.models.download import Download
from ._generated.models.entitlement import Entitlement
from ._generated.models.entitlement_apikey import EntitlementApikey
from ._generated.models.entitlement_plan import EntitlementPlan
from ._generated.models.entitlement_plan_tier import EntitlementPlanTier
from ._generated.models.entitlement_usage import EntitlementUsage
from .aio import AsyncDatabaseApi, AsyncOauthApi, AsyncVPNDetection
from .bogon import is_bogon
from .client import DatabaseApi, OauthApi, VPNDetection
from .errors import (
    CappedAnswerError,
    ErrorKind,
    OauthAccessDeniedError,
    OauthError,
    OauthExpiredTokenError,
    VPNDetectionError,
)
from .models import (
    DATABASE_FORMATS,
    LICENSE_TYPES,
    STANDINGS,
    AbuseContact,
    Asn,
    BitTorrentDetail,
    BotDetail,
    CarrierDetail,
    ClassDetail,
    ClientRegistration,
    Company,
    DeviceAuthorization,
    DnsResolverDetail,
    Flag,
    Format,
    IspproxyDetail,
    Location,
    OauthMetadata,
    Pkce,
    ProxyDetail,
    PubproxyDetail,
    Result,
    SatelliteDetail,
    SmtpDetail,
    SshDetail,
    TokenResponse,
    UserAgent,
    VpnDetail,
    WebDetail,
)

__version__ = "6.2.3"

__all__ = [
    "DATABASE_FORMATS",
    "DEFAULT_BASE_URL",
    "LICENSE_TYPES",
    "STANDINGS",
    "AbuseContact",
    "Asn",
    "AsyncDatabaseApi",
    "AsyncOauthApi",
    "AsyncVPNDetection",
    "BitTorrentDetail",
    "BotDetail",
    "CappedAnswerError",
    "CarrierDetail",
    "ClassDetail",
    "ClientRegistration",
    "Company",
    "Database",
    "DatabaseApi",
    "DatabaseFormatSize",
    "DatabaseMetadata",
    "DatabaseMetadataColumn",
    "DatabaseVersion",
    "DeviceAuthorization",
    "DnsResolverDetail",
    "Download",
    "Entitlement",
    "EntitlementApikey",
    "EntitlementPlan",
    "EntitlementPlanTier",
    "EntitlementUsage",
    "ErrorKind",
    "Flag",
    "Format",
    "IspproxyDetail",
    "Location",
    "OauthAccessDeniedError",
    "OauthApi",
    "OauthError",
    "OauthExpiredTokenError",
    "OauthMetadata",
    "Pkce",
    "ProxyDetail",
    "PubproxyDetail",
    "Result",
    "SatelliteDetail",
    "SmtpDetail",
    "SshDetail",
    "TokenResponse",
    "UserAgent",
    "VPNDetection",
    "VPNDetectionError",
    "VpnDetail",
    "WebDetail",
    "__version__",
    "is_bogon",
]
