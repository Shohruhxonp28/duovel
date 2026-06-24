"""Views for the reviews app."""
import logging

from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from utils.pagination import StandardPagination
from utils.permissions import IsAdmin, IsOwnerOrReadOnly

from apps.places.models import Place

from .models import Review, ReviewHelpful, ReviewImage
from .serializers import (
    OwnerResponseSerializer,
    ReviewCreateSerializer,
    ReviewImageSerializer,
    ReviewSerializer,
    ReviewUpdateSerializer,
)

logger = logging.getLogger(__name__)


@extend_schema(tags=["reviews"])
class PlaceReviewViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    """Reviews for a specific place."""

    pagination_class = StandardPagination
    ordering_fields = ["created_at", "rating", "helpful_count"]
    ordering = ["-created_at"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return []
        return [IsAuthenticated()]

    def get_serializer_class(self):
        if self.action == "create":
            return ReviewCreateSerializer
        if self.action in ("update", "partial_update"):
            return ReviewUpdateSerializer
        return ReviewSerializer

    def get_queryset(self):
        place_pk = self.kwargs.get("place_pk")
        qs = Review.objects.select_related("user").prefetch_related("images", "helpful_votes")
        if place_pk:
            qs = qs.filter(place_id=place_pk, is_approved=True)
        return qs.order_by("-created_at")

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx["request"] = self.request
        return ctx

    def create(self, request, place_pk=None):
        try:
            place = Place.objects.get(pk=place_pk, is_active=True)
        except Place.DoesNotExist:
            return Response({"error": "Place not found."}, status=status.HTTP_404_NOT_FOUND)

        # Check if user already reviewed this place
        if Review.objects.filter(place=place, user=request.user).exists():
            return Response(
                {"error": "You have already reviewed this place."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = ReviewCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        review = serializer.save(place=place, user=request.user)

        return Response(
            ReviewSerializer(review, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )

    def update(self, request, *args, **kwargs):
        review = self.get_object()
        if review.user != request.user and not request.user.is_admin_user:
            return Response(
                {"error": "You can only edit your own reviews."},
                status=status.HTTP_403_FORBIDDEN,
            )
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        review = self.get_object()
        if review.user != request.user and not request.user.is_admin_user:
            return Response(
                {"error": "You can only delete your own reviews."},
                status=status.HTTP_403_FORBIDDEN,
            )
        return super().destroy(request, *args, **kwargs)

    @extend_schema(summary="Mark review as helpful")
    @action(detail=True, methods=["post"], url_path="helpful")
    def mark_helpful(self, request, place_pk=None, pk=None):
        if not request.user.is_authenticated:
            return Response(
                {"error": "Authentication required."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        review = self.get_object()
        if review.user == request.user:
            return Response(
                {"error": "You cannot mark your own review as helpful."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        vote, created = ReviewHelpful.objects.get_or_create(
            review=review, user=request.user
        )
        if not created:
            vote.delete()
            Review.objects.filter(pk=review.pk).update(
                helpful_count=max(0, review.helpful_count - 1)
            )
            return Response({"helpful": False, "helpful_count": review.helpful_count - 1})

        Review.objects.filter(pk=review.pk).update(helpful_count=review.helpful_count + 1)
        return Response({"helpful": True, "helpful_count": review.helpful_count + 1})

    @extend_schema(
        summary="Owner responds to a review",
        request=OwnerResponseSerializer,
    )
    @action(detail=True, methods=["post"], url_path="respond")
    def owner_respond(self, request, place_pk=None, pk=None):
        review = self.get_object()

        # Verify requester is the place owner
        if review.place.owner != request.user and not request.user.is_admin_user:
            return Response(
                {"error": "Only the place owner can respond to reviews."},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = OwnerResponseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        review.owner_response = serializer.validated_data["response"]
        review.owner_response_at = timezone.now()
        review.save(update_fields=["owner_response", "owner_response_at"])

        return Response(ReviewSerializer(review, context={"request": request}).data)

    @extend_schema(summary="Upload images to a review")
    @action(
        detail=True,
        methods=["post"],
        url_path="images",
        parser_classes=[MultiPartParser, FormParser],
    )
    def upload_images(self, request, place_pk=None, pk=None):
        review = self.get_object()
        if review.user != request.user:
            return Response(
                {"error": "You can only upload images to your own reviews."},
                status=status.HTTP_403_FORBIDDEN,
            )

        from django.conf import settings
        max_imgs = getattr(settings, "MAX_REVIEW_IMAGES", 5)
        existing = review.images.count()
        images = request.FILES.getlist("images")

        if existing + len(images) > max_imgs:
            return Response(
                {"error": f"Maximum {max_imgs} images per review."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        created = [
            ReviewImage.objects.create(review=review, image=img)
            for img in images
        ]
        serializer = ReviewImageSerializer(created, many=True, context={"request": request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@extend_schema(tags=["reviews"])
class MyReviewsViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    """List all reviews written by the current user."""

    permission_classes = [IsAuthenticated]
    serializer_class = ReviewSerializer
    pagination_class = StandardPagination

    def get_queryset(self):
        return (
            Review.objects.filter(user=self.request.user)
            .select_related("place", "place__category")
            .prefetch_related("images")
            .order_by("-created_at")
        )

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx["request"] = self.request
        return ctx


@extend_schema(tags=["admin"])
class AdminReviewViewSet(viewsets.ModelViewSet):
    """Admin review management."""

    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = ReviewSerializer
    pagination_class = StandardPagination
    filterset_fields = ["is_approved", "rating", "place"]
    search_fields = ["text", "user__telegram_username", "place__name"]

    def get_queryset(self):
        return (
            Review.objects.select_related("user", "place")
            .prefetch_related("images")
            .order_by("-created_at")
        )

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx["request"] = self.request
        return ctx

    @extend_schema(summary="Approve a review")
    @action(detail=True, methods=["post"], url_path="approve")
    def approve(self, request, pk=None):
        review = self.get_object()
        review.is_approved = True
        review.save(update_fields=["is_approved"])
        review.place.update_rating()
        return Response({"status": "approved"})

    @extend_schema(summary="Reject/hide a review")
    @action(detail=True, methods=["post"], url_path="reject")
    def reject(self, request, pk=None):
        review = self.get_object()
        review.is_approved = False
        review.save(update_fields=["is_approved"])
        review.place.update_rating()
        return Response({"status": "rejected"})
