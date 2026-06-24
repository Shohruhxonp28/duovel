"""Users URL patterns."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from ..views.users import AdminUserViewSet, UserProfileViewSet

router = DefaultRouter()
router.register("", UserProfileViewSet, basename="user-profile")
router.register("admin", AdminUserViewSet, basename="admin-users")

urlpatterns = [
    path("", include(router.urls)),
]
