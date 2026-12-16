from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import hmac
import ipaddress
import json
import logging
import math

from fastapi import HTTPException, Request
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError, PyMongoError

from app.core.config import settings
from app.database.mongodb import db

logger = logging.getLogger("cowsmo.rate_limit")

# Fixed windows are intentionally conservative defaults. Operators can override each
# window and dimension limit through RATE_LIMIT_POLICIES_JSON after observing traffic.
DEFAULT_POLICIES = {
    "login": {"window_seconds": 900, "limits": {"ip": 120, "account": 10}},
    "register": {"window_seconds": 3600, "limits": {"ip": 20}},
    "refresh": {"window_seconds": 3600, "limits": {"ip": 120, "session": 60}},
    "recovery": {"window_seconds": 3600, "limits": {"ip": 30, "account": 5}},
    "verification_resend": {"window_seconds": 3600, "limits": {"ip": 30, "account": 4}},
    "verification": {"window_seconds": 900, "limits": {"ip": 60, "token": 10}},
    "password_reset": {"window_seconds": 900, "limits": {"ip": 30, "token": 10}},
    "password_change": {"window_seconds": 900, "limits": {"ip": 60, "account": 10}},
    "logout": {"window_seconds": 3600, "limits": {"ip": 120, "session": 120}},
    "websocket_auth": {"window_seconds": 900, "limits": {"ip": 60}},
    "websocket_public": {"window_seconds": 900, "limits": {"ip": 120}},
}


@lru_cache(maxsize=1)
def _policies() -> dict:
    if not settings.rate_limit_policies_json:
        return DEFAULT_POLICIES
    try:
        overrides = json.loads(settings.rate_limit_policies_json)
    except (TypeError, json.JSONDecodeError) as error:
        raise RuntimeError("Invalid rate limit policy configuration") from error
    if not isinstance(overrides, dict):
        raise RuntimeError("Rate limit policies must be a JSON object")

    policies = json.loads(json.dumps(DEFAULT_POLICIES))
    for operation, override in overrides.items():
        if operation not in policies or not isinstance(override, dict):
            raise RuntimeError("Unknown or invalid rate limit operation")
        if set(override) - {"window_seconds", "limits"}:
            raise RuntimeError("Unknown rate limit policy field")
        window = override.get("window_seconds", policies[operation]["window_seconds"])
        limits = override.get("limits", {})
        if isinstance(window, bool) or not isinstance(window, int) or not 1 <= window <= 86400:
            raise RuntimeError("Rate limit window must be between 1 and 86400 seconds")
        if not isinstance(limits, dict) or set(limits) - set(policies[operation]["limits"]):
            raise RuntimeError("Invalid rate limit dimensions")
        policies[operation]["window_seconds"] = window
        for dimension, limit in limits.items():
            if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
                raise RuntimeError("Rate limit values must be positive integers")
            policies[operation]["limits"][dimension] = limit
    return policies


@lru_cache(maxsize=1)
def _trusted_networks():
    try:
        return tuple(
            ipaddress.ip_network(value.strip(), strict=False)
            for value in settings.trusted_proxy_cidrs.split(",") if value.strip()
        )
    except ValueError as error:
        raise RuntimeError("Invalid trusted proxy CIDR configuration") from error


def _canonical_ip(value: str) -> str | None:
    try:
        return ipaddress.ip_address(value.strip()).compressed
    except (ValueError, AttributeError):
        return None


def _ip_bucket_value(value: str) -> str:
    address = ipaddress.ip_address(value)
    prefix = 64 if address.version == 6 else address.max_prefixlen
    return str(ipaddress.ip_network(f"{address}/{prefix}", strict=False))


def client_ip(request: Request) -> str:
    peer = _canonical_ip(request.client.host) if request.client else None
    if peer is None:
        raise HTTPException(503, "No se puede determinar una direccion de cliente segura.")

    networks = _trusted_networks()
    peer_address = ipaddress.ip_address(peer)
    if not any(peer_address.version == network.version and peer_address in network for network in networks):
        return _ip_bucket_value(peer)

    forwarded = request.headers.get("x-forwarded-for", "")
    chain = [_canonical_ip(item) for item in forwarded.split(",")]
    if not forwarded or not chain or any(item is None for item in chain):
        return _ip_bucket_value(peer)

    current = peer
    for candidate in reversed(chain):
        current_address = ipaddress.ip_address(current)
        if not any(current_address.version == network.version and current_address in network for network in networks):
            break
        current = candidate
    return _ip_bucket_value(current)


def _opaque_identifier(operation: str, dimension: str, value: str) -> str:
    key = settings.rate_limit_hmac_key
    if not key or len(key.encode("utf-8")) < 32:
        raise HTTPException(503, "El control de solicitudes no esta configurado.")
    message = f"{operation}\0{dimension}\0{value}".encode("utf-8")
    return hmac.new(key.encode("utf-8"), message, hashlib.sha256).hexdigest()


def _increment_bucket(bucket_id: str, expires_at: datetime) -> int:
    collection = db.rate_limit_buckets
    try:
        record = collection.find_one_and_update(
            {"_id": bucket_id},
            {"$inc": {"count": 1}, "$setOnInsert": {"expires_at": expires_at}},
            upsert=True,
            return_document=ReturnDocument.AFTER,
            maxTimeMS=2000,
        )
    except DuplicateKeyError:
        # Concurrent upserts may race to create the same _id; retry as an update.
        record = collection.find_one_and_update(
            {"_id": bucket_id}, {"$inc": {"count": 1}},
            return_document=ReturnDocument.AFTER,
            maxTimeMS=2000,
        )
    return int(record["count"])


def enforce_rate_limit(
    request: Request,
    operation: str,
    identities: dict[str, str] | None = None,
    *,
    include_ip: bool = True,
) -> None:
    try:
        policies = _policies()
        policy = policies[operation]
        window_seconds = policy["window_seconds"]
        now = datetime.now(timezone.utc)
        epoch = int(now.timestamp())
        window_id = epoch // window_seconds
        expires_at = datetime.fromtimestamp((window_id + 1) * window_seconds, timezone.utc)
        values = {"ip": client_ip(request)} if include_ip else {}
        values.update({key: value for key, value in (identities or {}).items() if value})
        for dimension, value in values.items():
            limit = policy["limits"].get(dimension)
            if limit is None:
                continue
            digest = _opaque_identifier(operation, dimension, value)
            bucket_id = f"{operation}:{dimension}:{window_id}:{digest}"
            count = _increment_bucket(bucket_id, expires_at)
            if count > limit:
                retry_after = math.ceil(expires_at.timestamp() - now.timestamp())
                logger.warning("rate limit exceeded operation=%s dimension=%s", operation, dimension)
                raise HTTPException(
                    status_code=429,
                    detail="Demasiadas solicitudes. Intentalo de nuevo mas tarde.",
                    headers={"Retry-After": str(max(1, retry_after))},
                )
    except HTTPException:
        raise
    except (PyMongoError, RuntimeError, KeyError, TypeError, ValueError) as error:
        # Authentication throttling fails closed if shared state or its configuration
        # is unavailable. Do not expose MongoDB or configuration details to clients.
        logger.warning("rate limiter unavailable error_type=%s", type(error).__name__)
        raise HTTPException(503, "El control de solicitudes no esta disponible.") from error
