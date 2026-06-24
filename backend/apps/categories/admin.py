"""Admin registration for categories app."""
from django.contrib import admin

from .models import Category


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "parent", "order", "is_active", "is_featured", "place_count"]
    list_filter = ["is_active", "is_featured", "parent"]
    search_fields = ["name", "name_uz", "name_ru", "slug"]
    prepopulated_fields = {"slug": ("name",)}
    ordering = ["order", "name"]
    list_editable = ["order", "is_active", "is_featured"]

    fieldsets = (
        (None, {"fields": ("name", "name_uz", "name_ru", "slug")}),
        ("Description", {"fields": ("description", "description_uz", "description_ru")}),
        ("Display", {"fields": ("icon", "image", "color", "parent", "order")}),
        ("Status", {"fields": ("is_active", "is_featured")}),
    )
