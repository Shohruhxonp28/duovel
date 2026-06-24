"""Review models for DUOVEL."""
from django.contrib.auth import get_user_model
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.places.models import Place

User = get_user_model()


class Review(models.Model):
    """User review of a place with rating and optional text."""

    place = models.ForeignKey(
        Place,
        on_delete=models.CASCADE,
        related_name="reviews",
        verbose_name=_("Place"),
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="reviews",
        verbose_name=_("User"),
    )
    rating = models.PositiveSmallIntegerField(
        _("Rating"),
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    text = models.TextField(_("Review Text"), blank=True)
    is_approved = models.BooleanField(_("Approved"), default=True, db_index=True)
    is_edited = models.BooleanField(_("Edited"), default=False)

    # Business owner response
    owner_response = models.TextField(_("Owner Response"), blank=True)
    owner_response_at = models.DateTimeField(_("Owner Response At"), null=True, blank=True)

    # Helpful votes
    helpful_count = models.PositiveIntegerField(_("Helpful Count"), default=0)

    created_at = models.DateTimeField(_("Created At"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Updated At"), auto_now=True)

    class Meta:
        db_table = "reviews"
        verbose_name = _("Review")
        verbose_name_plural = _("Reviews")
        ordering = ["-created_at"]
        unique_together = [("place", "user")]
        indexes = [
            models.Index(fields=["place", "is_approved"]),
            models.Index(fields=["user", "created_at"]),
            models.Index(fields=["rating"]),
        ]
        constraints = [
            models.CheckConstraint(
                check=models.Q(rating__gte=1) & models.Q(rating__lte=5),
                name="review_rating_range",
            )
        ]

    def __str__(self) -> str:
        return f"{self.user} → {self.place} ({self.rating}★)"

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        # Update place rating after save
        self.place.update_rating()

    def delete(self, *args, **kwargs):
        place = self.place
        super().delete(*args, **kwargs)
        place.update_rating()


class ReviewImage(models.Model):
    """Images attached to a review."""

    review = models.ForeignKey(
        Review,
        on_delete=models.CASCADE,
        related_name="images",
        verbose_name=_("Review"),
    )
    image = models.ImageField(_("Image"), upload_to="reviews/images/")
    created_at = models.DateTimeField(_("Created At"), auto_now_add=True)

    class Meta:
        db_table = "review_images"
        verbose_name = _("Review Image")
        verbose_name_plural = _("Review Images")

    def __str__(self) -> str:
        return f"Image for review #{self.review_id}"


class ReviewHelpful(models.Model):
    """Track which users found a review helpful."""

    review = models.ForeignKey(
        Review,
        on_delete=models.CASCADE,
        related_name="helpful_votes",
        verbose_name=_("Review"),
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="helpful_votes",
        verbose_name=_("User"),
    )
    created_at = models.DateTimeField(_("Created At"), auto_now_add=True)

    class Meta:
        db_table = "review_helpful"
        verbose_name = _("Review Helpful Vote")
        verbose_name_plural = _("Review Helpful Votes")
        unique_together = [("review", "user")]
