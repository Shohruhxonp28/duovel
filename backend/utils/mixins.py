"""Reusable mixins for DUOVEL views."""
from typing import Any

from django.utils import timezone
from rest_framework.response import Response


class SuccessResponseMixin:
    """Mixin to wrap responses in success envelope."""

    def get_success_response(self, data: Any, status: int = 200, message: str = "") -> Response:
        return Response(
            {
                "success": True,
                "message": message,
                "data": data,
            },
            status=status,
        )


class TimestampMixin:
    """Mixin to add created_at and updated_at to serializers."""

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if hasattr(instance, "created_at") and instance.created_at:
            data["created_at"] = instance.created_at.isoformat()
        if hasattr(instance, "updated_at") and instance.updated_at:
            data["updated_at"] = instance.updated_at.isoformat()
        return data


class MultilingualModelMixin:
    """Mixin for models that support multiple languages."""

    def get_name_in_language(self, language: str = "en") -> str:
        field = f"name_{language}"
        return getattr(self, field, None) or self.name

    def get_description_in_language(self, language: str = "en") -> str:
        field = f"description_{language}"
        return getattr(self, field, None) or getattr(self, "description", "")
