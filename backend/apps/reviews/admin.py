"""Admin registration for reviews app."""
from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import Review, ReviewHelpful, ReviewImage


class ReviewImageInline(admin.TabularInline):
    model = ReviewImage
    extra = 0
    readonly_fields = ["created_at"]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = [
        "id", "place", "user", "rating", "is_approved",
        "is_edited", "helpful_count", "created_at",
    ]
    list_filter = ["is_approved", "rating", "is_edited", "created_at"]
    search_fields = ["text", "user__telegram_username", "user__first_name", "place__name"]
    readonly_fields = ["created_at", "updated_at", "owner_response_at"]
    ordering = ["-created_at"]
    inlines = [ReviewImageInline]
    actions = ["approve_reviews", "reject_reviews"]

    fieldsets = (
        (None, {"fields": ("place", "user", "rating", "text")}),
        (_("Status"), {"fields": ("is_approved", "is_edited")}),
        (_("Owner Response"), {"fields": ("owner_response", "owner_response_at")}),
        (_("Stats"), {"fields": ("helpful_count",)}),
        (_("Timestamps"), {"fields": ("created_at", "updated_at")}),
    )

    def approve_reviews(self, request, queryset):
        queryset.update(is_approved=True)
        for review in queryset:
            review.place.update_rating()
    approve_reviews.short_description = _("Approve selected reviews")

    def reject_reviews(self, request, queryset):
        queryset.update(is_approved=False)
        for review in queryset:
            review.place.update_rating()
    reject_reviews.short_description = _("Reject selected reviews")


@admin.register(ReviewImage)
class ReviewImageAdmin(admin.ModelAdmin):
    list_display = ["review", "created_at"]
    readonly_fields = ["created_at"]
