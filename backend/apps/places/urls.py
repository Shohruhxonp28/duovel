"""URL patterns for the places app."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AdminPlaceViewSet, BusinessPlaceViewSet, PlaceViewSet

router = DefaultRouter()
router.register("", PlaceViewSet, basename="place")
router.register("business/manage", BusinessPlaceViewSet, basename="business-place")
router.register("admin/manage", AdminPlaceViewSet, basename="admin-place")

# Import nested reviews URL patterns
from apps.reviews.urls import place_reviews_urlpatterns  # noqa: E402

urlpatterns = [
    path("", include(router.urls)),
    # Nested: /places/{place_pk}/reviews/
    path("<int:place_pk>/reviews/", include(place_reviews_urlpatterns)),
]
