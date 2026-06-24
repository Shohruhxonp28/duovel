"""Search URL patterns."""
from django.urls import path

from .search_views import PlaceSearchView, SearchSuggestionsView

urlpatterns = [
    path("", PlaceSearchView.as_view(), name="place-search"),
    path("suggestions/", SearchSuggestionsView.as_view(), name="search-suggestions"),
]
