"""Serializers for categories app."""
from rest_framework import serializers

from .models import Category


class CategorySerializer(serializers.ModelSerializer):
    """Category serializer with localization support."""

    localized_name = serializers.SerializerMethodField()
    localized_description = serializers.SerializerMethodField()
    subcategories = serializers.SerializerMethodField()
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = [
            "id", "name", "name_uz", "name_ru", "slug",
            "description", "description_uz", "description_ru",
            "icon", "image", "image_url", "color",
            "parent", "order", "is_active", "is_featured",
            "place_count", "localized_name", "localized_description",
            "subcategories",
        ]
        read_only_fields = ["id", "slug", "place_count"]

    def get_localized_name(self, obj) -> str:
        request = self.context.get("request")
        lang = getattr(request, "LANGUAGE_CODE", "en") if request else "en"
        return obj.get_name(lang)

    def get_localized_description(self, obj) -> str:
        request = self.context.get("request")
        lang = getattr(request, "LANGUAGE_CODE", "en") if request else "en"
        return obj.get_description(lang)

    def get_subcategories(self, obj):
        if obj.subcategories.exists():
            return CategorySerializer(
                obj.subcategories.filter(is_active=True).order_by("order"),
                many=True,
                context=self.context,
            ).data
        return []

    def get_image_url(self, obj) -> str | None:
        if obj.image:
            request = self.context.get("request")
            if request:
                return request.build_absolute_uri(obj.image.url)
            return obj.image.url
        return None
