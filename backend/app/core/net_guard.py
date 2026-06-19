"""
SSRF protection for outbound enrichment fetches.

The enrichment worker fetches URLs derived from *untrusted* scanned-card data
(website field, email domain). Without validation, an attacker could point us at
internal services (e.g. http://169.254.169.254/ cloud metadata, http://localhost,
private RFC1918 ranges). This module validates that a URL uses http(s) and resolves
only to public, routable IP addresses.
"""
import ipaddress
import logging
import socket
from urllib.parse import urlsplit

logger = logging.getLogger(__name__)

ALLOWED_SCHEMES = {"http", "https"}


def _is_public_ip(ip_str: str) -> bool:
    try:
        ip = ipaddress.ip_address(ip_str)
    except ValueError:
        return False
    return not (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
    )


def is_safe_public_url(url: str) -> bool:
    """Return True only if the URL is http(s) and every resolved IP is public."""
    if not url:
        return False
    parsed = urlsplit(url)
    if parsed.scheme.lower() not in ALLOWED_SCHEMES:
        return False
    host = parsed.hostname
    if not host:
        return False

    # Reject literal internal hostnames outright.
    if host.lower() in {"localhost", "localhost.localdomain"}:
        return False

    # If the host is already an IP literal, validate it directly.
    try:
        ipaddress.ip_address(host)
        return _is_public_ip(host)
    except ValueError:
        pass

    # Resolve DNS and ensure no resolved address is private (blocks DNS rebinding
    # to internal ranges at resolution time).
    try:
        infos = socket.getaddrinfo(host, parsed.port or (443 if parsed.scheme == "https" else 80))
    except (socket.gaierror, UnicodeError) as exc:
        logger.info("SSRF guard: DNS resolution failed for %s: %s", host, exc)
        return False

    resolved = {info[4][0] for info in infos}
    if not resolved:
        return False
    for ip_str in resolved:
        if not _is_public_ip(ip_str):
            logger.warning("SSRF guard: blocked %s (resolves to non-public %s)", host, ip_str)
            return False
    return True
