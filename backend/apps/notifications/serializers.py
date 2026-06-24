"""Serializers for notifications app."""
from rest_framework import serializers

from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    localized_title = serializers.SerializerMethodField()
    localized_message = serializers.SerializerMethodField()

    class Meta:
        model = Notification
        fields = [
            "id", "type", "title", "message",
            "localized_title", "localized_message",
            "related_place_id", "related_review_id", "metadata",
            "is_read", "read_at", "created_at",
        ]
        read_only_fields = fields

    def get_localized_title(self, obj) -> str:
        request = self.context.get("request")
        lang = getattr(request, "LANGUAGE_CODE", "en") if request else "en"
        return obj.get_title(lang)

    def get_localized_message(self, obj) -> str:
        request = self.context.get("request")
        lang = getattr(request, "LANGUAGE_CODE", "en") if request else "en"
        return obj.get_message(lang)
