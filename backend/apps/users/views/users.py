"""User management views."""
import logging

from django.contrib.auth import get_user_model
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from utils.pagination import StandardPagination
from utils.permissions import IsAdmin

from ..models import BusinessProfile
from ..serializers import (
    BusinessProfileSerializer,
    UserProfileSerializer,
    UserPublicSerializer,
    UserUpdateSerializer,
)
from ..services import UserService

User = get_user_model()
logger = logging.getLogger(__name__)


@extend_schema(tags=["users"])
class UserProfileViewSet(viewsets.GenericViewSet):
    """User profile management."""

    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action == "update_profile":
            return UserUpdateSerializer
        return UserProfileSerializer

    @extend_schema(summary="Get current user profile")
    @action(detail=False, methods=["get"], url_path="me")
    def me(self, request):
        serializer = UserProfileSerializer(request.user, context={"request": request})
        return Response(serializer.data)

    @extend_schema(summary="Update current user profile", request=UserUpdateSerializer)
    @action(detail=False, methods=["patch"], url_path="me/update")
    def update_profile(self, request):
        serializer = UserUpdateSerializer(
            request.user, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        UserService.log_activity(request.user, "profile_update", {}, request)
        return Response(
            UserProfileSerializer(request.user, context={"request": request}).data
        )

    @extend_schema(summary="Get current user's business profile")
    @action(detail=False, methods=["get"], url_path="me/business")
    def my_business(self, request):
        try:
            profile = request.user.business_profile
            serializer = BusinessProfileSerializer(profile, context={"request": request})
            return Response(serializer.data)
        except BusinessProfile.DoesNotExist:
            return Response(
                {"detail": "No business profile found."},
                status=status.HTTP_404_NOT_FOUND,
            )

    @extend_schema(
        summary="Create or update business profile",
        request=BusinessProfileSerializer,
    )
    @action(detail=False, methods=["post", "put", "patch"], url_path="me/business/update")
    def update_business(self, request):
        try:
            profile = request.user.business_profile
            serializer = BusinessProfileSerializer(
                profile, data=request.data, partial=True, context={"request": request}
            )
        except BusinessProfile.DoesNotExist:
            serializer = BusinessProfileSerializer(
                data=request.data, context={"request": request}
            )

        serializer.is_valid(raise_exception=True)
        profile = UserService.create_business_profile(request.user, serializer.validated_data)
        return Response(
            BusinessProfileSerializer(profile, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


@extend_schema(tags=["admin"])
class AdminUserViewSet(viewsets.ModelViewSet):
    """Admin: manage all users."""

    permission_classes = [IsAuthenticated, IsAdmin]
    queryset = User.objects.select_related("business_profile").order_by("-created_at")
    serializer_class = UserProfileSerializer
    pagination_class = StandardPagination
    search_fields = ["first_name", "last_name", "telegram_username", "email"]
    filterset_fields = ["role", "is_active", "is_blocked", "is_verified"]

    @extend_schema(summary="Block/unblock a user")
    @action(detail=True, methods=["post"], url_path="toggle-block")
    def toggle_block(self, request, pk=None):
        user = self.get_object()
        user.is_blocked = not user.is_blocked
        user.save(update_fields=["is_blocked"])
        return Response({"is_blocked": user.is_blocked})

    @extend_schema(summary="Change user role")
    @action(detail=True, methods=["post"], url_path="change-role")
    def change_role(self, request, pk=None):
        user = self.get_object()
        role = request.data.get("role")
        valid_roles = [r[0] for r in User.role.field.choices]
        if role not in valid_roles:
            return Response(
                {"error": f"Invalid role. Choose from: {valid_roles}"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.role = role
        user.save(update_fields=["role"])
        return Response({"role": user.role})

    @extend_schema(summary="Verify a business profile")
    @action(detail=True, methods=["post"], url_path="approve-business")
    def approve_business(self, request, pk=None):
        user = self.get_object()
        try:
            UserService.approve_business(user.business_profile, request.user)
            return Response({"status": "approved"})
        except BusinessProfile.DoesNotExist:
            return Response(
                {"error": "User has no business profile."},
                status=status.HTTP_404_NOT_FOUND,
            )
