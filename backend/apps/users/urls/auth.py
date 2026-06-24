"""Auth URL patterns."""
from django.urls import path

from ..views.auth import (
    LogoutView,
    TelegramLoginView,
    TelegramMiniAppLoginView,
    TokenRefreshViewExtended,
)

urlpatterns = [
    path("telegram/", TelegramLoginView.as_view(), name="auth-telegram"),
    path("telegram/mini-app/", TelegramMiniAppLoginView.as_view(), name="auth-mini-app"),
    path("token/refresh/", TokenRefreshViewExtended.as_view(), name="token-refresh"),
    path("logout/", LogoutView.as_view(), name="auth-logout"),
]
