"""Utility helpers for DUOVEL."""
import hashlib
import hmac
import logging
import math
from typing import Any
from urllib.parse import parse_qs, unquote

from django.conf import settings

logger = logging.getLogger(__name__)


# ============================================================
# TELEGRAM AUTH
# ============================================================
def verify_telegram_auth(auth_data: dict[str, Any]) -> bool:
    """
    Verify Telegram Login Widget authentication data.

    https://core.telegram.org/widgets/login#checking-authorization
    """
    token = settings.TELEGRAM_LOGIN_WIDGET_TOKEN or settings.TELEGRAM_BOT_TOKEN
    if not token:
        logger.warning("TELEGRAM_BOT_TOKEN not configured")
        return False

    received_hash = auth_data.pop("hash", None)
    if not received_hash:
        return False

    # Build data-check-string
    data_check_arr = [f"{k}={v}" for k, v in sorted(auth_data.items())]
    data_check_string = "\n".join(data_check_arr)

    # Build secret key
    secret_key = hashlib.sha256(token.encode()).digest()

    # Compute hash
    computed_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()

    return hmac.compare_digest(computed_hash, received_hash)


def verify_telegram_init_data(init_data: str) -> dict[str, Any] | None:
    """
    Verify Telegram WebApp init data.

    https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app
    """
    token = settings.TELEGRAM_BOT_TOKEN
    if not token:
        return None

    try:
        parsed = parse_qs(init_data)
        hash_value = parsed.get("hash", [None])[0]
        if not hash_value:
            return None

        # Build data-check-string (excluding hash)
        data_check_arr = []
        for key, values in sorted(parsed.items()):
            if key != "hash":
                data_check_arr.append(f"{key}={values[0]}")
        data_check_string = "\n".join(data_check_arr)

        # Build secret key
        secret_key = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
        computed_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()

        if not hmac.compare_digest(computed_hash, hash_value):
            return None

        # Parse user data
        user_data = parsed.get("user", [None])[0]
        if user_data:
            import json
            return json.loads(unquote(user_data))

        return {}
    except Exception as e:
        logger.error("Error verifying Telegram init data: %s", e)
        return None


# ============================================================
# GEO UTILITIES
# ============================================================
def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the Haversine distance between two points.

    Returns distance in kilometers.
    """
    R = 6371  # Earth's radius in km

    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c


def calculate_bounding_box(
    lat: float, lon: float, radius_km: float
) -> tuple[float, float, float, float]:
    """
    Calculate bounding box for a given center point and radius.

    Returns (min_lat, max_lat, min_lon, max_lon)
    """
    lat_delta = radius_km / 111.0
    lon_delta = radius_km / (111.0 * math.cos(math.radians(lat)))

    return (
        lat - lat_delta,
        lat + lat_delta,
        lon - lon_delta,
        lon + lon_delta,
    )


# ============================================================
# SLUG UTILITIES
# ============================================================
def generate_unique_slug(model_class, name: str, instance_id: int | None = None) -> str:
    """Generate a unique slug for a model instance."""
    from django.utils.text import slugify

    base_slug = slugify(name)
    if not base_slug:
        base_slug = "item"

    slug = base_slug
    counter = 1

    qs = model_class.objects.filter(slug=slug)
    if instance_id:
        qs = qs.exclude(pk=instance_id)

    while qs.exists():
        slug = f"{base_slug}-{counter}"
        counter += 1
        qs = model_class.objects.filter(slug=slug)
        if instance_id:
            qs = qs.exclude(pk=instance_id)

    return slug
