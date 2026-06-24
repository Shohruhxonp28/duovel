"""DUOVEL API Router."""
from django.urls import include, path

urlpatterns = [
    # Authentication
    path("auth/", include("apps.users.urls.auth")),
    # Users
    path("users/", include("apps.users.urls.users")),
    # Categories
    path("categories/", include("apps.categories.urls")),
    # Places
    path("places/", include("apps.places.urls")),
    # Reviews
    path("reviews/", include("apps.reviews.urls")),
    # Favorites
    path("favorites/", include("apps.favorites.urls")),
    # Notifications
    path("notifications/", include("apps.notifications.urls")),
    # Analytics
    path("analytics/", include("apps.analytics.urls")),
    # Search
    path("search/", include("apps.places.search_urls")),
]
