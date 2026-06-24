"""Serializers for the favorites app."""
from rest_framework import serializers

from apps.places.serializers import PlaceListSerializer

from .models import Favorite


class FavoriteSerializer(serializers.ModelSerializer):
    """Favorite with nested place data."""

    place = PlaceListSerializer(read_only=True)

    class Meta:
        model = Favorite
        fields = ["id", "place", "created_at"]
        read_only_fields = ["id", "created_at"]


class FavoriteToggleSerializer(serializers.Serializer):
    """Toggle a favorite by place id."""

    place_id = serializers.IntegerField()
