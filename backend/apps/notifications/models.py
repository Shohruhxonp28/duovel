"""Notification models for DUOVEL."""
from django.contrib.auth import get_user_model
from django.db import models
from django.utils.translation import gettext_lazy as _

User = get_user_model()


class NotificationType(models.TextChoices):
    REVIEW = "review", _("New Review")
    REVIEW_RESPONSE = "review_response", _("Review Response")
    PLACE_APPROVED = "place_approved", _("Place Approved")
    PLACE_REJECTED = "place_rejected", _("Place Rejected")
    BUSINESS_APPROVED = "business_approved", _("Business Approved")
    SYSTEM = "system", _("System Message")
    PROMO = "promo", _("Promotion")


class Notification(models.Model):
    """In-app notification for a user."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="notifications",
        verbose_name=_("User"),
    )
    type = models.CharField(
        _("Type"),
        max_length=30,
        choices=NotificationType.choices,
        default=NotificationType.SYSTEM,
        db_index=True,
    )
    title = models.CharField(_("Title"), max_length=255)
    title_uz = models.CharField(_("Title (Uz)"), max_length=255, blank=True)
    title_ru = models.CharField(_("Title (Ru)"), max_length=255, blank=True)

    message = models.TextField(_("Message"))
    message_uz = models.TextField(_("Message (Uz)"), blank=True)
    message_ru = models.TextField(_("Message (Ru)"), blank=True)

    # Related object (optional)
    related_place_id = models.PositiveIntegerField(_("Related Place ID"), null=True, blank=True)
    related_review_id = models.PositiveIntegerField(_("Related Review ID"), null=True, blank=True)
    metadata = models.JSONField(_("Metadata"), default=dict, blank=True)

    is_read = models.BooleanField(_("Read"), default=False, db_index=True)
    read_at = models.DateTimeField(_("Read At"), null=True, blank=True)

    created_at = models.DateTimeField(_("Created At"), auto_now_add=True)

    class Meta:
        db_table = "notifications"
        verbose_name = _("Notification")
        verbose_name_plural = _("Notifications")
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "is_read"]),
            models.Index(fields=["user", "created_at"]),
        ]

    def __str__(self) -> str:
        return f"{self.user} — {self.title}"

    def get_title(self, language: str = "en") -> str:
        return getattr(self, f"title_{language}", None) or self.title

    def get_message(self, language: str = "en") -> str:
        return getattr(self, f"message_{language}", None) or self.message

    def mark_read(self) -> None:
        from django.utils import timezone
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save(update_fields=["is_read", "read_at"])
