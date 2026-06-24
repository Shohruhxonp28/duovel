"""Authentication views for DUOVEL."""
import logging

from drf_spectacular.utils import OpenApiExample, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from .serializers import (
    AuthResponseSerializer,
    TelegramLoginSerializer,
    TelegramMiniAppLoginSerializer,
    UserProfileSerializer,
)
from .services import UserService

logger = logging.getLogger(__name__)


@extend_schema(tags=["auth"])
class TelegramLoginView(APIView):
    """Authenticate via Telegram Login Widget."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        request=TelegramLoginSerializer,
        responses={200: AuthResponseSerializer},
        summary="Telegram Login Widget authentication",
    )
    def post(self, request):
        serializer = TelegramLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        telegram_data = {
            "id": data["id"],
            "first_name": data.get("first_name", ""),
            "last_name": data.get("last_name", ""),
            "username": data.get("username", ""),
            "photo_url": data.get("photo_url", ""),
        }

        language = request.headers.get("X-Language", "en")
        user, is_new = UserService.get_or_create_from_telegram(telegram_data, language)

        if user.is_blocked:
            return Response(
                {"error": "Your account has been blocked."},
                status=status.HTTP_403_FORBIDDEN,
            )

        tokens = UserService.generate_tokens(user)
        UserService.log_activity(user, "login", {"method": "telegram_widget"}, request)

        return Response({
            **tokens,
            "user": UserProfileSerializer(user, context={"request": request}).data,
            "is_new_user": is_new,
        })


@extend_schema(tags=["auth"])
class TelegramMiniAppLoginView(APIView):
    """Authenticate via Telegram Mini App init data."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        request=TelegramMiniAppLoginSerializer,
        responses={200: AuthResponseSerializer},
        summary="Telegram Mini App authentication",
    )
    def post(self, request):
        serializer = TelegramMiniAppLoginSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        telegram_user = serializer.context.get("telegram_user", {})

        if not telegram_user:
            return Response(
                {"error": "Could not extract user from init data."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        language = data.get("language", "en")
        user, is_new = UserService.get_or_create_from_telegram(telegram_user, language)

        if user.is_blocked:
            return Response(
                {"error": "Your account has been blocked."},
                status=status.HTTP_403_FORBIDDEN,
            )

        tokens = UserService.generate_tokens(user)
        UserService.log_activity(user, "login", {"method": "mini_app"}, request)

        return Response({
            **tokens,
            "user": UserProfileSerializer(user, context={"request": request}).data,
            "is_new_user": is_new,
        })


@extend_schema(tags=["auth"])
class LogoutView(APIView):
    """Logout and blacklist refresh token."""

    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Logout user",
        responses={204: None},
    )
    def post(self, request):
        try:
            refresh_token = request.data.get("refresh")
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            UserService.log_activity(request.user, "logout", {}, request)
        except Exception as e:
            logger.warning("Error during logout: %s", e)

        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema(tags=["auth"])
class TokenRefreshViewExtended(TokenRefreshView):
    """Extended token refresh view."""
    pass
