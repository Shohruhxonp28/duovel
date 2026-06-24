"""Serializers for the reviews app."""
from django.conf import settings
from rest_framework import serializers

from apps.users.serializers import UserPublicSerializer

from .models import Review, ReviewImage


class ReviewImageSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = ReviewImage
        fields = ["id", "image", "image_url", "created_at"]
        read_only_fields = ["id", "created_at"]

    def get_image_url(self, obj) -> str | None:
        if obj.image:
            request = self.context.get("request")
            return request.build_absolute_uri(obj.image.url) if request else obj.image.url
        return None


class ReviewSerializer(serializers.ModelSerializer):
    """Full review serializer."""

    user = UserPublicSerializer(read_only=True)
    images = ReviewImageSerializer(many=True, read_only=True)
    is_mine = serializers.SerializerMethodField()
    is_helpful = serializers.SerializerMethodField()

    class Meta:
        model = Review
        fields = [
            "id", "place", "user", "rating", "text",
            "is_approved", "is_edited",
            "owner_response", "owner_response_at",
            "helpful_count", "images",
            "is_mine", "is_helpful",
            "created_at", "updated_at",
        ]
        read_only_fields = [
            "id", "user", "place", "is_approved", "is_edited",
            "owner_response", "owner_response_at", "helpful_count",
            "created_at", "updated_at",
        ]

    def get_is_mine(self, obj) -> bool:
        request = self.context.get("request")
        return bool(request and request.user.is_authenticated and obj.user == request.user)

    def get_is_helpful(self, obj) -> bool:
        request = self.context.get("request")
        if not (request and request.user.is_authenticated):
            return False
        return obj.helpful_votes.filter(user=request.user).exists()


class ReviewCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a review."""

    class Meta:
        model = Review
        fields = ["rating", "text"]

    def validate_text(self, value: str) -> str:
        min_len = getattr(settings, "MIN_REVIEW_LENGTH", 10)
        max_len = getattr(settings, "MAX_REVIEW_LENGTH", 2000)
        if value and len(value) < min_len:
            raise serializers.ValidationError(
                f"Review text must be at least {min_len} characters."
            )
        if len(value) > max_len:
            raise serializers.ValidationError(
                f"Review text cannot exceed {max_len} characters."
            )
        return value


class ReviewUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating a review."""

    class Meta:
        model = Review
        fields = ["rating", "text"]

    def update(self, instance, validated_data):
        instance.is_edited = True
        return super().update(instance, validated_data)


class OwnerResponseSerializer(serializers.Serializer):
    """Serializer for business owner responding to a review."""

    response = serializers.CharField(min_length=10, max_length=2000)
