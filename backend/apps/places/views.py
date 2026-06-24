"""Views for the places app."""
import logging

from django.db.models import Q
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from utils.pagination import StandardPagination
from utils.permissions import IsAdmin, IsOwnerOrReadOnly, IsPlaceOwner

from .filters import PlaceFilter
from .models import Place, PlaceImage, PlaceStatus
from .serializers import (
    PlaceCreateUpdateSerializer,
    PlaceDetailSerializer,
    PlaceImageSerializer,
    PlaceListSerializer,
)
from .services import PlaceService

logger = logging.getLogger(__name__)


@extend_schema(tags=["places"])
class PlaceViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Public place discovery API.
    Supports listing, searching, filtering, nearby search.
    """

    pagination_class = StandardPagination
    filterset_class = PlaceFilter
    search_fields = ["name", "name_uz", "name_ru", "address", "city", "description"]
    ordering_fields = ["rating", "review_count", "created_at", "view_count", "name"]
    ordering = ["-rating"]

    def get_serializer_class(self):
        if self.action in ("retrieve",):
            return PlaceDetailSerializer
        return PlaceListSerializer

    def get_queryset(self):
        return PlaceService.get_public_queryset()

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx["request"] = self.request
        return ctx

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.increment_view_count()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    @extend_schema(
        summary="Get nearby places",
        parameters=[
            OpenApiParameter("lat", float, description="Latitude"),
            OpenApiParameter("lon", float, description="Longitude"),
            OpenApiParameter("radius", float, description="Radius in km (default: 5)"),
        ],
    )
    @action(detail=False, methods=["get"], url_path="nearby")
    def nearby(self, request):
        try:
            lat = float(request.query_params.get("lat", 0))
            lon = float(request.query_params.get("lon", 0))
            radius = min(float(request.query_params.get("radius", 5.0)), 50.0)
        except (ValueError, TypeError):
            return Response(
                {"error": "Invalid lat/lon/radius parameters."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not lat or not lon:
            return Response(
                {"error": "lat and lon are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        queryset = PlaceService.get_nearby(lat, lon, radius)
        # Apply additional filters
        queryset = self.filter_queryset(queryset)

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = PlaceListSerializer(page, many=True, context=self.get_serializer_context())
            return self.get_paginated_response(serializer.data)

        serializer = PlaceListSerializer(queryset, many=True, context=self.get_serializer_context())
        return Response(serializer.data)

    @extend_schema(summary="Get featured places")
    @action(detail=False, methods=["get"], url_path="featured")
    def featured(self, request):
        queryset = PlaceService.get_featured_places(limit=20)
        serializer = PlaceListSerializer(queryset, many=True, context=self.get_serializer_context())
        return Response(serializer.data)

    @extend_schema(summary="Get trending places")
    @action(detail=False, methods=["get"], url_path="trending")
    def trending(self, request):
        queryset = PlaceService.get_trending_places(limit=20)
        serializer = PlaceListSerializer(queryset, many=True, context=self.get_serializer_context())
        return Response(serializer.data)

    @extend_schema(summary="Get similar places by category")
    @action(detail=True, methods=["get"], url_path="similar")
    def similar(self, request, pk=None):
        place = self.get_object()
        similar = PlaceService.get_public_queryset().filter(
            category=place.category
        ).exclude(pk=place.pk).order_by("-rating")[:6]
        serializer = PlaceListSerializer(similar, many=True, context=self.get_serializer_context())
        return Response(serializer.data)


@extend_schema(tags=["business"])
class BusinessPlaceViewSet(viewsets.ModelViewSet):
    """
    Business owner place management API.
    Allows business owners to create and manage their places.
    """

    permission_classes = [IsAuthenticated]
    pagination_class = StandardPagination
    parser_classes = [MultiPartParser, FormParser]

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return PlaceCreateUpdateSerializer
        elif self.action == "retrieve":
            return PlaceDetailSerializer
        return PlaceListSerializer

    def get_queryset(self):
        """Business owner sees only their own places."""
        return (
            Place.objects.select_related("category", "owner")
            .prefetch_related("images")
            .filter(owner=self.request.user)
            .order_by("-created_at")
        )

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user, status=PlaceStatus.PENDING)

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx["request"] = self.request
        return ctx

    @extend_schema(summary="Upload images to a place")
    @action(
        detail=True,
        methods=["post"],
        url_path="images",
        parser_classes=[MultiPartParser, FormParser],
    )
    def upload_images(self, request, pk=None):
        place = self.get_object()
        images = request.FILES.getlist("images")

        if not images:
            return Response(
                {"error": "No images provided."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        from django.conf import settings
        max_images = getattr(settings, "MAX_PLACE_IMAGES", 20)
        existing_count = place.images.count()
        if existing_count + len(images) > max_images:
            return Response(
                {"error": f"Maximum {max_images} images allowed. Currently have {existing_count}."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        created = []
        for i, image_file in enumerate(images):
            img = PlaceImage.objects.create(
                place=place,
                image=image_file,
                is_primary=(i == 0 and existing_count == 0),
                order=existing_count + i,
                uploaded_by=request.user,
            )
            created.append(img)

        serializer = PlaceImageSerializer(created, many=True, context={"request": request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @extend_schema(summary="Delete a place image")
    @action(
        detail=True,
        methods=["delete"],
        url_path="images/(?P<image_pk>[^/.]+)",
    )
    def delete_image(self, request, pk=None, image_pk=None):
        place = self.get_object()
        try:
            image = place.images.get(pk=image_pk)
            image.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except PlaceImage.DoesNotExist:
            return Response(
                {"error": "Image not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

    @extend_schema(summary="Set primary image for a place")
    @action(
        detail=True,
        methods=["post"],
        url_path="images/(?P<image_pk>[^/.]+)/set-primary",
    )
    def set_primary_image(self, request, pk=None, image_pk=None):
        place = self.get_object()
        try:
            image = place.images.get(pk=image_pk)
            image.is_primary = True
            image.save()
            return Response({"status": "primary image updated"})
        except PlaceImage.DoesNotExist:
            return Response(
                {"error": "Image not found."},
                status=status.HTTP_404_NOT_FOUND,
            )


@extend_schema(tags=["admin"])
class AdminPlaceViewSet(viewsets.ModelViewSet):
    """
    Admin place management API.
    Full CRUD + approve/reject actions.
    """

    permission_classes = [IsAuthenticated, IsAdmin]
    pagination_class = StandardPagination
    filterset_class = PlaceFilter
    search_fields = ["name", "name_uz", "name_ru", "address", "city"]
    ordering_fields = ["rating", "review_count", "created_at", "status"]

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return PlaceCreateUpdateSerializer
        return PlaceDetailSerializer

    def get_queryset(self):
        return (
            Place.objects.select_related("category", "owner", "reviewed_by")
            .prefetch_related("images")
            .order_by("-created_at")
        )

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx["request"] = self.request
        return ctx

    @extend_schema(summary="Approve a place")
    @action(detail=True, methods=["post"], url_path="approve")
    def approve(self, request, pk=None):
        place = self.get_object()
        PlaceService.approve_place(place, request.user)
        return Response({"status": "approved", "place_id": place.pk})

    @extend_schema(summary="Reject a place")
    @action(detail=True, methods=["post"], url_path="reject")
    def reject(self, request, pk=None):
        place = self.get_object()
        reason = request.data.get("reason", "")
        PlaceService.reject_place(place, request.user, reason)
        return Response({"status": "rejected", "place_id": place.pk})

    @extend_schema(summary="Toggle featured status")
    @action(detail=True, methods=["post"], url_path="toggle-featured")
    def toggle_featured(self, request, pk=None):
        place = self.get_object()
        place.is_featured = not place.is_featured
        place.save(update_fields=["is_featured"])
        return Response({"is_featured": place.is_featured})

    @extend_schema(summary="Toggle premium status")
    @action(detail=True, methods=["post"], url_path="toggle-premium")
    def toggle_premium(self, request, pk=None):
        place = self.get_object()
        place.is_premium = not place.is_premium
        place.save(update_fields=["is_premium"])
        return Response({"is_premium": place.is_premium})
