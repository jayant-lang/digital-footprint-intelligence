import ipaddress
import re
import socket
from datetime import datetime, timedelta, timezone
from typing import Optional
from urllib.parse import urlparse
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except JWTError:
        return None

# ------------------------------------------------------------------------------
# SSRF & Network Egress Shield
# ------------------------------------------------------------------------------
BLOCKED_NETWORKS = [ipaddress.ip_network(cidr) for cidr in settings.SSRF_BLOCKED_CIDRS]

def validate_outbound_url(url: str) -> bool:
    """
    Validates outbound URLs to prevent Server-Side Request Forgery (SSRF).
    Blocks loopback, private RFC 1918, link-local (169.254.169.254), and non-http(s) protocols.
    """
    if not settings.SSRF_PROTECTION_ENABLED:
        return True

    try:
        parsed = urlparse(url)
        if parsed.scheme.lower() not in settings.SSRF_ALLOWED_PROTOCOLS:
            return False

        hostname = parsed.hostname
        if not hostname:
            return False

        # Resolve hostname to IP
        try:
            addr_info = socket.getaddrinfo(hostname, None)
        except socket.gaierror:
            return False

        for item in addr_info:
            ip_str = item[4][0]
            ip_obj = ipaddress.ip_address(ip_str)

            # Check if IP falls in any blocked CIDR
            for net in BLOCKED_NETWORKS:
                if ip_obj in net:
                    return False

            # Also check built-in properties
            if (
                ip_obj.is_private
                or ip_obj.is_loopback
                or ip_obj.is_link_local
                or ip_obj.is_reserved
                or ip_obj.is_multicast
            ):
                return False

        return True
    except Exception:
        return False

# ------------------------------------------------------------------------------
# Prompt Injection Defense: Delimiter Isolation
# ------------------------------------------------------------------------------
def sanitize_untrusted_content_for_prompt(raw_text: str, delimiter_token: str = "UNTRUSTED_EXTERNAL_PAGE_DATA") -> str:
    """
    Wraps external untrusted text inside strict XML-like isolation tags.
    Strips dangerous control characters and instructions that attempt to break system prompts.
    """
    if not raw_text:
        return ""

    # Neutralize any attempts by the scraped text to close the delimiter
    safe_text = raw_text.replace(f"</{delimiter_token}>", "[ESCAPED_DELIMITER]")
    safe_text = safe_text.replace(f"<{delimiter_token}>", "[ESCAPED_DELIMITER]")

    # Filter control characters except newline and tab
    safe_text = re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]", "", safe_text)

    return f"<{delimiter_token}>\n{safe_text.strip()}\n</{delimiter_token}>"
