"""Serializers for the places app."""
from django.contrib.auth import get_user_model
from rest_framework import serializers

from apps.categories.serializers import CategorySerializer
from apps.users.serializers import UserPublicSerializer

from .models import Place, PlaceImage, SearchHistory

User = get_user_model()


class PlaceImageSerializer(serializers.ModelSerializer):
    """Place image serializer."""

    image_url = serializers.SerializerMethodField()

    class Meta:
        model = PlaceImage
        fields = ["id", "image", "image_url", "caption", "is_primary", "order", "created_at"]
        read_only_fields = ["id", "created_at"]

    def get_image_url(self, obj) -> str | None:
        if obj.image:
            request = self.context.get("request")
            return request.build_absolute_uri(obj.image.url) if request else obj.image.url
        return None


class PlaceListSerializer(serializers.ModelSerializer):
    """Compact place serializer for list views."""

    primary_image = serializers.SerializerMethodField()
    category_name = serializers.SerializerMethodField()
    localized_name = serializers.SerializerMethodField()
    localized_address = serializers.SerializerMethodField()
    distance_km = serializers.SerializerMethodField()
    is_open_now = serializers.SerializerMethodField()

    class Meta:
        model = Place
        fields = [
            "id", "name", "slug", "localized_name", "localized_address",
            "category", "category_name", "city",
            "address", "latitude", "longitude",
            "rating", "review_count", "view_count",
            "is_verified", "is_featured", "is_premium",
            "price_range", "phone", "telegram", "instagram",
            "primary_image", "distance_km", "is_open_now",
            "created_at",
        ]
        read_only_fields = fields

    def get_primary_image(self, obj) -> str | None:
        # Use prefetched images if available
        images = getattr(obj, "_prefetched_objects_cache", {}).get("images")
        if images is not None:
            primary = next((img for img in images if img.is_primary), None)
            if not primary and images:
                primary = images[0] if hasattr(images, "__iter__") else None
        else:
            primary = obj.images.filter(is_primary=True).first() or obj.images.first()

        if primary and primary.image:
            request = self.context.get("request")
            return request.build_absolute_uri(primary.image.url) if request else primary.image.url
        return None

    def get_category_name(self, obj) -> str | None:
        if obj.category:
            request = self.context.get("request")
            lang = getattr(request, "LANGUAGE_CODE", "en") if request else "en"
            return obj.category.get_name(lang)
        return None

    def get_localized_name(self, obj) -> str:
        request = self.context.get("request")
        lang = getattr(request, "LANGUAGE_CODE", "en") if request else "en"
        return obj.get_name(lang)

    def get_localized_address(self, obj) -> str:
        request = self.context.get("request")
        lang = getattr(request, "LANGUAGE_CODE", "en") if request else "en"
        return obj.get_address(lang)

    def get_distance_km(self, obj) -> float | None:
        return getattr(obj, "distance_km", None)

    def get_is_open_now(self, obj) -> bool | None:
        return obj.is_open_now


class PlaceDetailSerializer(serializers.ModelSerializer):
    """Full place detail serializer."""

    images = PlaceImageSerializer(many=True, read_only=True)
    category = CategorySerializer(read_only=True)
    owner = UserPublicSerializer(read_only=True)
    localized_name = serializers.SerializerMethodField()
    localized_description = serializers.SerializerMethodField()
    localized_address = serializers.SerializerMethodField()
    is_open_now = serializers.SerializerMethodField()
    is_favorited = serializers.SerializerMethodField()
    distance_km = serializers.SerializerMethodField()

    class Meta:
        model = Place
        fields = [
            "id", "name", "name_uz", "name_ru", "slug",
            "description", "description_uz", "description_ru",
            "localized_name", "localized_description", "localized_address",
            "category", "owner",
            "address", "address_uz", "address_ru", "city", "region",
            "latitude", "longitude",
            "phone", "phone_secondary", "email",
            "website", "telegram", "instagram",
            "working_hours",
            "rating", "review_count", "view_count", "favorite_count",
            "status", "is_verified", "is_active", "is_featured", "is_premium",
            "price_range", "tags",
            "images",
            "is_open_now", "is_favorited", "distance_km",
            "created_at", "updated_at",
        ]
        read_only_fields = [
            "id", "slug", "rating", "review_count", "view_count", "favorite_count",
            "status", "is_verified", "created_at", "updated_at",
        ]

    def get_localized_name(self, obj) -> str:
        request = self.context.get("request")
        lang = getattr(request, "LANGUAGE_CODE", "en") if request else "en"
        return obj.get_name(lang)

    def get_localized_description(self, obj) -> str:
        request = self.context.get("request")
        lang = getattr(request, "LANGUAGE_CODE", "en") if request else "en"
        return obj.get_description(lang)

    def get_localized_address(self, obj) -> str:
        request = self.context.get("request")
        lang = getattr(request, "LANGUAGE_CODE", "en") if request else "en"
        return obj.get_address(lang)

    def get_is_open_now(self, obj) -> bool | None:
        return obj.is_open_now

    def get_is_favorited(self, obj) -> bool:
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return obj.favorites.filter(user=request.user).exists()
        return False

    def get_distance_km(self, obj) -> float | None:
        return getattr(obj, "distance_km", None)


class PlaceCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for creating/updating places."""

    class Meta:
        model = Place
        fields = [
            "name", "name_uz", "name_ru",
            "description", "description_uz", "description_ru",
            "category",
            "address", "address_uz", "address_ru", "city", "region",
            "latitude", "longitude",
            "phone", "phone_secondary", "email",
            "website", "telegram", "instagram",
            "working_hours", "price_range", "tags",
        ]

    def validate_latitude(self, value):
        if value is not None and not (-90 <= float(value) <= 90):
            raise serializers.ValidationError("Latitude must be between -90 and 90.")
        return value

    def validate_longitude(self, value):
        if value is not None and not (-180 <= float(value) <= 180):
            raise serializers.ValidationError("Longitude must be between -180 and 180.")
        return value

    def validate_working_hours(self, value):
        valid_days = {"mon", "tue", "wed", "thu", "fri", "sat", "sun"}
        for day, hours in value.items():
            if day not in valid_days:
                raise serializers.ValidationError(f"Invalid day key: {day}")
            if not isinstance(hours, dict):
                raise serializers.ValidationError(f"Hours for {day} must be an object.")
        return value
