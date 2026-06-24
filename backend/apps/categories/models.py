"""Category models for DUOVEL."""
from django.db import models
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _


class Category(models.Model):
    """Place category (e.g., Restaurants, Hotels, Parks)."""

    name = models.CharField(_("Name"), max_length=100)
    name_uz = models.CharField(_("Name (Uzbek)"), max_length=100, blank=True)
    name_ru = models.CharField(_("Name (Russian)"), max_length=100, blank=True)

    slug = models.SlugField(_("Slug"), max_length=120, unique=True, db_index=True)

    description = models.TextField(_("Description"), blank=True)
    description_uz = models.TextField(_("Description (Uzbek)"), blank=True)
    description_ru = models.TextField(_("Description (Russian)"), blank=True)

    icon = models.CharField(
        _("Icon"),
        max_length=100,
        blank=True,
        help_text=_("Emoji or icon class name"),
    )
    image = models.ImageField(
        _("Image"), upload_to="categories/", blank=True, null=True
    )
    color = models.CharField(
        _("Color"),
        max_length=7,
        blank=True,
        default="#6366f1",
        help_text=_("Hex color code"),
    )

    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="subcategories",
        verbose_name=_("Parent Category"),
    )

    order = models.PositiveIntegerField(_("Order"), default=0)
    is_active = models.BooleanField(_("Active"), default=True)
    is_featured = models.BooleanField(_("Featured"), default=False)

    place_count = models.PositiveIntegerField(_("Place Count"), default=0)

    created_at = models.DateTimeField(_("Created At"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Updated At"), auto_now=True)

    class Meta:
        db_table = "categories"
        verbose_name = _("Category")
        verbose_name_plural = _("Categories")
        ordering = ["order", "name"]
        indexes = [
            models.Index(fields=["slug"]),
            models.Index(fields=["is_active", "order"]),
            models.Index(fields=["parent"]),
        ]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_name(self, language: str = "en") -> str:
        """Get category name in the specified language."""
        field = f"name_{language}"
        return getattr(self, field, None) or self.name

    def get_description(self, language: str = "en") -> str:
        """Get category description in the specified language."""
        field = f"description_{language}"
        return getattr(self, field, None) or self.description

    @property
    def is_root(self) -> bool:
        return self.parent is None

    def update_place_count(self) -> None:
        """Update the cached place count."""
        self.place_count = self.places.filter(is_active=True).count()
        self.save(update_fields=["place_count"])
