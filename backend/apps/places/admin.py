"""Admin registration for places app."""
from django.contrib import admin
from django.utils import timezone
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import Place, PlaceImage, PlaceStatus, SearchHistory


class PlaceImageInline(admin.TabularInline):
    model = PlaceImage
    extra = 0
    readonly_fields = ["created_at", "image_preview"]
    fields = ["image", "image_preview", "caption", "is_primary", "order", "created_at"]

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="max-height:60px;"/>', obj.image.url)
        return "-"
    image_preview.short_description = _("Preview")


@admin.register(Place)
class PlaceAdmin(admin.ModelAdmin):
    list_display = [
        "name", "category", "city", "owner", "status",
        "rating", "review_count", "is_verified", "is_featured", "is_active", "created_at",
    ]
    list_filter = ["status", "is_verified", "is_featured", "is_active", "is_premium", "category", "city"]
    search_fields = ["name", "name_uz", "name_ru", "address", "city", "owner__telegram_username"]
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = [
        "slug", "rating", "review_count", "view_count", "favorite_count",
        "created_at", "updated_at", "reviewed_at", "search_vector",
    ]
    ordering = ["-created_at"]
    inlines = [PlaceImageInline]
    actions = ["approve_places", "reject_places", "feature_places"]

    fieldsets = (
        (_("Identity"), {"fields": ("name", "name_uz", "name_ru", "slug")}),
        (_("Description"), {"fields": ("description", "description_uz", "description_ru")}),
        (_("Category & Owner"), {"fields": ("category", "owner")}),
        (_("Location"), {"fields": ("address", "address_uz", "address_ru", "city", "region", "latitude", "longitude")}),
        (_("Contact"), {"fields": ("phone", "phone_secondary", "email", "website", "telegram", "instagram")}),
        (_("Hours & Info"), {"fields": ("working_hours", "price_range", "tags")}),
        (_("Stats"), {"fields": ("rating", "review_count", "view_count", "favorite_count")}),
        (_("Status"), {"fields": ("status", "is_verified", "is_active", "is_featured", "is_premium",
                                   "rejection_reason", "reviewed_by", "reviewed_at")}),
        (_("Timestamps"), {"fields": ("created_at", "updated_at")}),
    )

    def approve_places(self, request, queryset):
        queryset.update(
            status=PlaceStatus.APPROVED,
            reviewed_by=request.user,
            reviewed_at=timezone.now(),
        )
    approve_places.short_description = _("Approve selected places")

    def reject_places(self, request, queryset):
        queryset.update(
            status=PlaceStatus.REJECTED,
            reviewed_by=request.user,
            reviewed_at=timezone.now(),
        )
    reject_places.short_description = _("Reject selected places")

    def feature_places(self, request, queryset):
        queryset.update(is_featured=True)
    feature_places.short_description = _("Mark as featured")


@admin.register(PlaceImage)
class PlaceImageAdmin(admin.ModelAdmin):
    list_display = ["place", "is_primary", "order", "created_at"]
    list_filter = ["is_primary"]
    search_fields = ["place__name"]
    readonly_fields = ["created_at"]


@admin.register(SearchHistory)
class SearchHistoryAdmin(admin.ModelAdmin):
    list_display = ["query", "user", "results_count", "ip_address", "created_at"]
    list_filter = ["created_at"]
    search_fields = ["query", "user__telegram_username"]
    readonly_fields = ["user", "query", "results_count", "category", "ip_address", "created_at"]
