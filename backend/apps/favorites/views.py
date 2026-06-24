"""Views for the favorites app."""
from drf_spectacular.utils import extend_schema
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from utils.pagination import StandardPagination

from apps.places.models import Place

from .models import Favorite
from .serializers import FavoriteSerializer, FavoriteToggleSerializer


@extend_schema(tags=["favorites"])
class FavoriteViewSet(
    mixins.ListModelMixin,
    viewsets.GenericViewSet,
):
    """Manage user favorites."""

    permission_classes = [IsAuthenticated]
    serializer_class = FavoriteSerializer
    pagination_class = StandardPagination

    def get_queryset(self):
        return (
            Favorite.objects.filter(user=self.request.user)
            .select_related("place", "place__category")
            .prefetch_related("place__images")
            .order_by("-created_at")
        )

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx["request"] = self.request
        return ctx

    @extend_schema(
        summary="Toggle favorite (add if not exists, remove if exists)",
        request=FavoriteToggleSerializer,
        responses={200: {"type": "object", "properties": {
            "favorited": {"type": "boolean"},
            "favorite_count": {"type": "integer"},
        }}},
    )
    @action(detail=False, methods=["post"], url_path="toggle")
    def toggle(self, request):
        serializer = FavoriteToggleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        place_id = serializer.validated_data["place_id"]

        try:
            place = Place.objects.get(pk=place_id, is_active=True)
        except Place.DoesNotExist:
            return Response(
                {"error": "Place not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        favorite = Favorite.objects.filter(user=request.user, place=place).first()
        if favorite:
            favorite.delete()
            place.refresh_from_db(fields=["favorite_count"])
            return Response({"favorited": False, "favorite_count": place.favorite_count})

        Favorite.objects.create(user=request.user, place=place)
        place.refresh_from_db(fields=["favorite_count"])
        return Response({"favorited": True, "favorite_count": place.favorite_count})

    @extend_schema(summary="Check if a place is favorited")
    @action(detail=False, methods=["get"], url_path="check/(?P<place_id>[^/.]+)")
    def check(self, request, place_id=None):
        is_fav = Favorite.objects.filter(
            user=request.user, place_id=place_id
        ).exists()
        return Response({"favorited": is_fav})

    @extend_schema(summary="Get IDs of all favorited places")
    @action(detail=False, methods=["get"], url_path="ids")
    def ids(self, request):
        ids = list(
            Favorite.objects.filter(user=request.user).values_list("place_id", flat=True)
        )
        return Response({"ids": ids})
