"""Admin for analytics app."""
from django.contrib import admin

from .models import DailyPlaceStat, PlatformStat, PlaceView


@admin.register(PlaceView)
class PlaceViewAdmin(admin.ModelAdmin):
    list_display = ["place", "user", "ip_address", "created_at"]
    list_filter = ["created_at"]
    readonly_fields = list_display


@admin.register(DailyPlaceStat)
class DailyPlaceStatAdmin(admin.ModelAdmin):
    list_display = ["place", "date", "views", "unique_views", "reviews_added", "avg_rating"]
    list_filter = ["date"]
    readonly_fields = list_display


@admin.register(PlatformStat)
class PlatformStatAdmin(admin.ModelAdmin):
    list_display = [
        "date", "total_users", "new_users", "active_users",
        "total_places", "new_places", "total_reviews", "new_reviews", "total_searches"
    ]
    list_filter = ["date"]
    readonly_fields = list_display
