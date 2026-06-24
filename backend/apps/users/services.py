"""Service layer for the users app."""
import logging
from typing import Any

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken

from .models import BusinessProfile, UserActivityLog

User = get_user_model()
logger = logging.getLogger(__name__)


class UserService:
    """Service for user-related business logic."""

    @staticmethod
    def get_or_create_from_telegram(
        telegram_data: dict[str, Any], language: str = "en"
    ) -> tuple:
        """
        Get or create a user from Telegram data.

        Returns (user, created) tuple.
        """
        telegram_id = telegram_data.get("id")
        if not telegram_id:
            raise ValueError("Telegram ID is required")

        user, created = User.objects.get_or_create(
            telegram_id=telegram_id,
            defaults={
                "first_name": telegram_data.get("first_name", ""),
                "last_name": telegram_data.get("last_name", ""),
                "telegram_username": telegram_data.get("username", ""),
                "photo_url": telegram_data.get("photo_url", ""),
                "language": language,
                "is_active": True,
            },
        )

        if not created:
            # Update user data from Telegram
            updated_fields = []
            for field, tg_field in [
                ("first_name", "first_name"),
                ("last_name", "last_name"),
                ("telegram_username", "username"),
                ("photo_url", "photo_url"),
            ]:
                tg_value = telegram_data.get(tg_field, "")
                if tg_value and getattr(user, field) != tg_value:
                    setattr(user, field, tg_value)
                    updated_fields.append(field)

            if updated_fields:
                user.save(update_fields=updated_fields + ["updated_at"])

        user.update_last_seen()
        return user, created

    @staticmethod
    def generate_tokens(user: User) -> dict[str, str]:
        """Generate JWT access and refresh tokens for a user."""
        refresh = RefreshToken.for_user(user)
        return {
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        }

    @staticmethod
    def log_activity(
        user: User,
        action: str,
        metadata: dict | None = None,
        request=None,
    ) -> None:
        """Log user activity."""
        try:
            log_data = {
                "user": user,
                "action": action,
                "metadata": metadata or {},
            }
            if request:
                log_data["ip_address"] = _get_client_ip(request)
                log_data["user_agent"] = request.META.get("HTTP_USER_AGENT", "")

            UserActivityLog.objects.create(**log_data)
        except Exception as e:
            logger.error("Error logging activity: %s", e)

    @staticmethod
    def create_business_profile(user: User, data: dict[str, Any]) -> BusinessProfile:
        """Create or update a business profile for a user."""
        profile, _ = BusinessProfile.objects.update_or_create(
            user=user,
            defaults=data,
        )
        # Upgrade user role to business
        User.objects.filter(pk=user.pk).update(role="business")
        user.role = "business"
        return profile

    @staticmethod
    def approve_business(business_profile: BusinessProfile, admin_user: User) -> None:
        """Approve a business profile."""
        business_profile.is_verified = True
        business_profile.verified_at = timezone.now()
        business_profile.verified_by = admin_user
        business_profile.save(update_fields=["is_verified", "verified_at", "verified_by"])


def _get_client_ip(request) -> str | None:
    """Extract client IP from request."""
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")
