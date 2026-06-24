"""Serializers for the users app."""
import logging
from typing import Any

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from utils.helpers import verify_telegram_auth, verify_telegram_init_data

from .models import BusinessProfile, UserActivityLog

User = get_user_model()
logger = logging.getLogger(__name__)


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Custom JWT token serializer with extra claims."""

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["role"] = user.role
        token["language"] = user.language
        token["telegram_id"] = user.telegram_id
        return token


class UserPublicSerializer(serializers.ModelSerializer):
    """Public user profile (limited fields)."""

    display_name = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "display_name",
            "first_name",
            "last_name",
            "photo_url",
            "telegram_username",
        ]
        read_only_fields = fields


class UserProfileSerializer(serializers.ModelSerializer):
    """Full user profile serializer."""

    display_name = serializers.CharField(read_only=True)
    full_name = serializers.CharField(read_only=True)
    has_business_profile = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "telegram_id",
            "telegram_username",
            "first_name",
            "last_name",
            "photo_url",
            "email",
            "phone",
            "role",
            "language",
            "is_verified",
            "is_blocked",
            "display_name",
            "full_name",
            "has_business_profile",
            "created_at",
            "last_seen",
        ]
        read_only_fields = [
            "id",
            "telegram_id",
            "telegram_username",
            "role",
            "is_verified",
            "is_blocked",
            "created_at",
            "last_seen",
        ]

    def get_has_business_profile(self, obj) -> bool:
        return hasattr(obj, "business_profile")


class UserUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating user profile."""

    class Meta:
        model = User
        fields = ["first_name", "last_name", "language", "phone", "email"]

    def validate_language(self, value: str) -> str:
        if value not in ("uz", "ru", "en"):
            raise serializers.ValidationError("Language must be 'uz', 'ru', or 'en'.")
        return value


class TelegramLoginSerializer(serializers.Serializer):
    """Serializer for Telegram Login Widget authentication."""

    id = serializers.IntegerField()
    first_name = serializers.CharField(required=False, allow_blank=True)
    last_name = serializers.CharField(required=False, allow_blank=True, default="")
    username = serializers.CharField(required=False, allow_blank=True, default="")
    photo_url = serializers.URLField(required=False, allow_blank=True, default="")
    auth_date = serializers.IntegerField()
    hash = serializers.CharField()

    def validate(self, data: dict[str, Any]) -> dict[str, Any]:
        # Verify Telegram signature
        auth_data = dict(data)
        if not verify_telegram_auth(auth_data):
            raise serializers.ValidationError("Invalid Telegram authentication data.")

        # Check auth_date freshness (86400 seconds = 24 hours)
        import time
        if time.time() - data["auth_date"] > 86400:
            raise serializers.ValidationError("Telegram authentication data is too old.")

        return data


class TelegramMiniAppLoginSerializer(serializers.Serializer):
    """Serializer for Telegram Mini App authentication via initData."""

    init_data = serializers.CharField()
    language = serializers.ChoiceField(choices=["uz", "ru", "en"], default="en")

    def validate_init_data(self, value: str) -> str:
        user_data = verify_telegram_init_data(value)
        if user_data is None:
            raise serializers.ValidationError("Invalid Telegram Mini App init data.")
        self.context["telegram_user"] = user_data
        return value


class BusinessProfileSerializer(serializers.ModelSerializer):
    """Business profile serializer."""

    user = UserPublicSerializer(read_only=True)
    logo_url = serializers.SerializerMethodField()
    cover_url = serializers.SerializerMethodField()

    class Meta:
        model = BusinessProfile
        fields = [
            "id",
            "user",
            "business_name",
            "business_name_uz",
            "business_name_ru",
            "description",
            "description_uz",
            "description_ru",
            "logo",
            "logo_url",
            "cover_image",
            "cover_url",
            "phone",
            "email",
            "website",
            "telegram",
            "instagram",
            "is_verified",
            "is_active",
            "verified_at",
            "created_at",
        ]
        read_only_fields = ["id", "user", "is_verified", "verified_at", "created_at"]

    def get_logo_url(self, obj) -> str | None:
        if obj.logo:
            request = self.context.get("request")
            if request:
                return request.build_absolute_uri(obj.logo.url)
            return obj.logo.url
        return None

    def get_cover_url(self, obj) -> str | None:
        if obj.cover_image:
            request = self.context.get("request")
            if request:
                return request.build_absolute_uri(obj.cover_image.url)
            return obj.cover_image.url
        return None


class AuthResponseSerializer(serializers.Serializer):
    """Response serializer for authentication endpoints."""

    access = serializers.CharField()
    refresh = serializers.CharField()
    user = UserProfileSerializer()
    is_new_user = serializers.BooleanField(default=False)
