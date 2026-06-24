"""Place models for DUOVEL."""
from django.contrib.auth import get_user_model
from django.contrib.postgres.indexes import GinIndex
from django.contrib.postgres.search import SearchVectorField
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

from apps.categories.models import Category

User = get_user_model()


class PlaceStatus(models.TextChoices):
    PENDING = "pending", _("Pending Review")
    APPROVED = "approved", _("Approved")
    REJECTED = "rejected", _("Rejected")
    SUSPENDED = "suspended", _("Suspended")


class Place(models.Model):
    """
    Core Place model — the central entity of DUOVEL.

    Represents any physical location: restaurant, hotel, park, attraction, etc.
    """

    # Identity
    name = models.CharField(_("Name"), max_length=255, db_index=True)
    name_uz = models.CharField(_("Name (Uzbek)"), max_length=255, blank=True)
    name_ru = models.CharField(_("Name (Russian)"), max_length=255, blank=True)
    slug = models.SlugField(_("Slug"), max_length=300, unique=True, db_index=True)

    # Description
    description = models.TextField(_("Description"), blank=True)
    description_uz = models.TextField(_("Description (Uzbek)"), blank=True)
    description_ru = models.TextField(_("Description (Russian)"), blank=True)

    # Category & Owner
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="places",
        verbose_name=_("Category"),
    )
    owner = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="owned_places",
        verbose_name=_("Owner"),
    )

    # Location
    address = models.CharField(_("Address"), max_length=500, blank=True)
    address_uz = models.CharField(_("Address (Uzbek)"), max_length=500, blank=True)
    address_ru = models.CharField(_("Address (Russian)"), max_length=500, blank=True)
    city = models.CharField(_("City"), max_length=100, default="Tashkent", db_index=True)
    region = models.CharField(_("Region"), max_length=100, blank=True)
    latitude = models.DecimalField(
        _("Latitude"),
        max_digits=10,
        decimal_places=7,
        null=True,
        blank=True,
    )
    longitude = models.DecimalField(
        _("Longitude"),
        max_digits=10,
        decimal_places=7,
        null=True,
        blank=True,
    )

    # Contact
    phone = models.CharField(_("Phone"), max_length=30, blank=True)
    phone_secondary = models.CharField(_("Secondary Phone"), max_length=30, blank=True)
    email = models.EmailField(_("Email"), blank=True)
    website = models.URLField(_("Website"), blank=True)
    telegram = models.CharField(_("Telegram"), max_length=100, blank=True)
    instagram = models.CharField(_("Instagram"), max_length=100, blank=True)

    # Working hours (JSON)
    # Format: {"mon": {"open": "09:00", "close": "22:00", "closed": false}, ...}
    working_hours = models.JSONField(
        _("Working Hours"),
        default=dict,
        blank=True,
    )

    # Stats (denormalized for performance)
    rating = models.DecimalField(
        _("Rating"),
        max_digits=3,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        db_index=True,
    )
    review_count = models.PositiveIntegerField(_("Review Count"), default=0)
    view_count = models.PositiveIntegerField(_("View Count"), default=0)
    favorite_count = models.PositiveIntegerField(_("Favorite Count"), default=0)

    # Status & Verification
    status = models.CharField(
        _("Status"),
        max_length=20,
        choices=PlaceStatus.choices,
        default=PlaceStatus.PENDING,
        db_index=True,
    )
    is_verified = models.BooleanField(_("Verified"), default=False)
    is_active = models.BooleanField(_("Active"), default=True, db_index=True)
    is_featured = models.BooleanField(_("Featured"), default=False, db_index=True)
    is_premium = models.BooleanField(_("Premium"), default=False)

    # Rejection reason
    rejection_reason = models.TextField(_("Rejection Reason"), blank=True)
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_places",
        verbose_name=_("Reviewed By"),
    )
    reviewed_at = models.DateTimeField(_("Reviewed At"), null=True, blank=True)

    # Full-text search vector (auto-updated via signal)
    search_vector = SearchVectorField(null=True, blank=True)

    # Price range
    PRICE_RANGES = [
        (1, "₽ Budget"),
        (2, "₽₽ Mid-range"),
        (3, "₽₽₽ Upscale"),
        (4, "₽₽₽₽ Fine dining"),
    ]
    price_range = models.PositiveSmallIntegerField(
        _("Price Range"),
        choices=PRICE_RANGES,
        null=True,
        blank=True,
    )

    # Tags (comma-separated or JSON array)
    tags = models.JSONField(_("Tags"), default=list, blank=True)

    # Timestamps
    created_at = models.DateTimeField(_("Created At"), auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(_("Updated At"), auto_now=True)

    class Meta:
        db_table = "places"
        verbose_name = _("Place")
        verbose_name_plural = _("Places")
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["slug"]),
            models.Index(fields=["status", "is_active"]),
            models.Index(fields=["category"]),
            models.Index(fields=["owner"]),
            models.Index(fields=["latitude", "longitude"]),
            models.Index(fields=["rating"]),
            models.Index(fields=["is_featured", "is_active"]),
            models.Index(fields=["city"]),
            GinIndex(fields=["search_vector"], name="place_search_vector_idx"),
            GinIndex(fields=["tags"], name="place_tags_idx"),
        ]
        constraints = [
            models.CheckConstraint(
                check=models.Q(rating__gte=0) & models.Q(rating__lte=5),
                name="place_rating_range",
            )
        ]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._generate_slug()
        super().save(*args, **kwargs)

    def _generate_slug(self) -> str:
        base = slugify(self.name) or "place"
        slug = base
        counter = 1
        while Place.objects.filter(slug=slug).exclude(pk=self.pk).exists():
            slug = f"{base}-{counter}"
            counter += 1
        return slug

    def get_name(self, language: str = "en") -> str:
        return getattr(self, f"name_{language}", None) or self.name

    def get_description(self, language: str = "en") -> str:
        return getattr(self, f"description_{language}", None) or self.description

    def get_address(self, language: str = "en") -> str:
        return getattr(self, f"address_{language}", None) or self.address

    @property
    def coordinates(self) -> tuple[float, float] | None:
        if self.latitude and self.longitude:
            return float(self.latitude), float(self.longitude)
        return None

    @property
    def is_open_now(self) -> bool | None:
        """Check if place is currently open based on working hours."""
        if not self.working_hours:
            return None
        from datetime import datetime
        import pytz

        tz = pytz.timezone("Asia/Tashkent")
        now = datetime.now(tz)
        day_map = {0: "mon", 1: "tue", 2: "wed", 3: "thu", 4: "fri", 5: "sat", 6: "sun"}
        day_key = day_map[now.weekday()]

        hours = self.working_hours.get(day_key, {})
        if not hours or hours.get("closed", False):
            return False

        try:
            open_time = datetime.strptime(hours["open"], "%H:%M").time()
            close_time = datetime.strptime(hours["close"], "%H:%M").time()
            current_time = now.time().replace(second=0, microsecond=0)
            return open_time <= current_time <= close_time
        except (KeyError, ValueError):
            return None

    def increment_view_count(self) -> None:
        Place.objects.filter(pk=self.pk).update(view_count=models.F("view_count") + 1)

    def update_rating(self) -> None:
        """Recalculate and save rating from reviews."""
        from apps.reviews.models import Review
        from django.db.models import Avg, Count

        stats = Review.objects.filter(
            place=self, is_approved=True
        ).aggregate(avg=Avg("rating"), cnt=Count("id"))

        Place.objects.filter(pk=self.pk).update(
            rating=round(stats["avg"] or 0, 2),
            review_count=stats["cnt"] or 0,
        )


class PlaceImage(models.Model):
    """Images associated with a place."""

    place = models.ForeignKey(
        Place,
        on_delete=models.CASCADE,
        related_name="images",
        verbose_name=_("Place"),
    )
    image = models.ImageField(_("Image"), upload_to="places/images/")
    caption = models.CharField(_("Caption"), max_length=255, blank=True)
    is_primary = models.BooleanField(_("Primary"), default=False)
    order = models.PositiveIntegerField(_("Order"), default=0)
    uploaded_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="uploaded_images",
        verbose_name=_("Uploaded By"),
    )
    created_at = models.DateTimeField(_("Created At"), auto_now_add=True)

    class Meta:
        db_table = "place_images"
        verbose_name = _("Place Image")
        verbose_name_plural = _("Place Images")
        ordering = ["order", "-is_primary", "-created_at"]
        indexes = [
            models.Index(fields=["place", "is_primary"]),
        ]

    def __str__(self) -> str:
        return f"Image for {self.place.name}"

    def save(self, *args, **kwargs):
        # If this is set as primary, unset others
        if self.is_primary:
            PlaceImage.objects.filter(
                place=self.place, is_primary=True
            ).exclude(pk=self.pk).update(is_primary=False)
        super().save(*args, **kwargs)


class SearchHistory(models.Model):
    """User search history for analytics and suggestions."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="search_history",
        verbose_name=_("User"),
    )
    query = models.CharField(_("Query"), max_length=500)
    results_count = models.PositiveIntegerField(_("Results Count"), default=0)
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="search_history",
        verbose_name=_("Category"),
    )
    ip_address = models.GenericIPAddressField(_("IP Address"), null=True, blank=True)
    created_at = models.DateTimeField(_("Created At"), auto_now_add=True)

    class Meta:
        db_table = "search_history"
        verbose_name = _("Search History")
        verbose_name_plural = _("Search History")
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "created_at"]),
            models.Index(fields=["query"]),
        ]

    def __str__(self) -> str:
        return f'"{self.query}" by {self.user or "anonymous"}'
