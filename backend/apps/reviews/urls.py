"""URL patterns for the reviews app."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AdminReviewViewSet, MyReviewsViewSet, PlaceReviewViewSet

router = DefaultRouter()
router.register("mine", MyReviewsViewSet, basename="my-reviews")
router.register("admin", AdminReviewViewSet, basename="admin-reviews")

# Place-nested reviews: /places/{place_pk}/reviews/
place_reviews_router = DefaultRouter()
place_reviews_router.register("", PlaceReviewViewSet, basename="place-reviews")

urlpatterns = [
    path("", include(router.urls)),
]

# This is imported in places/urls.py for nested routing
place_reviews_urlpatterns = [
    path("", include(place_reviews_router.urls)),
]
