"""Django admin registration for users app."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _

from .models import BusinessProfile, User, UserActivityLog


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = [
        "id", "telegram_id", "telegram_username", "first_name", "last_name",
        "role", "language", "is_active", "is_blocked", "is_verified", "created_at"
    ]
    list_filter = ["role", "is_active", "is_blocked", "is_verified", "language"]
    search_fields = ["telegram_id", "telegram_username", "first_name", "last_name", "email"]
    ordering = ["-created_at"]
    readonly_fields = ["created_at", "updated_at", "last_seen"]

    fieldsets = (
        (None, {"fields": ("telegram_id", "telegram_username", "password")}),
        (_("Personal info"), {"fields": ("first_name", "last_name", "email", "phone", "photo_url")}),
        (_("Role & Language"), {"fields": ("role", "language")}),
        (_("Status"), {"fields": ("is_active", "is_blocked", "is_verified", "is_staff")}),
        (_("Permissions"), {"fields": ("groups", "user_permissions")}),
        (_("Timestamps"), {"fields": ("created_at", "updated_at", "last_seen")}),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("telegram_id", "first_name", "last_name", "role", "password1", "password2"),
        }),
    )


@admin.register(BusinessProfile)
class BusinessProfileAdmin(admin.ModelAdmin):
    list_display = [
        "business_name", "user", "is_verified", "is_active", "created_at"
    ]
    list_filter = ["is_verified", "is_active"]
    search_fields = ["business_name", "user__telegram_username", "user__first_name"]
    ordering = ["-created_at"]
    readonly_fields = ["created_at", "updated_at", "verified_at"]

    actions = ["approve_businesses"]

    def approve_businesses(self, request, queryset):
        from django.utils import timezone
        queryset.update(
            is_verified=True,
            verified_at=timezone.now(),
            verified_by=request.user,
        )
    approve_businesses.short_description = _("Approve selected business profiles")


@admin.register(UserActivityLog)
class UserActivityLogAdmin(admin.ModelAdmin):
    list_display = ["user", "action", "ip_address", "created_at"]
    list_filter = ["action", "created_at"]
    search_fields = ["user__telegram_username", "ip_address"]
    readonly_fields = ["user", "action", "metadata", "ip_address", "user_agent", "created_at"]
    ordering = ["-created_at"]
