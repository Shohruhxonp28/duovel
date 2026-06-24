"""Analytics models for DUOVEL."""
from django.contrib.auth import get_user_model
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.places.models import Place

User = get_user_model()


class PlaceView(models.Model):
    """Individual place view event."""

    place = models.ForeignKey(
        Place, on_delete=models.CASCADE, related_name="view_events", verbose_name=_("Place")
    )
    user = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="place_views", verbose_name=_("User")
    )
    ip_address = models.GenericIPAddressField(_("IP Address"), null=True, blank=True)
    user_agent = models.TextField(_("User Agent"), blank=True)
    referrer = models.URLField(_("Referrer"), blank=True)
    created_at = models.DateTimeField(_("Created At"), auto_now_add=True)

    class Meta:
        db_table = "place_views"
        verbose_name = _("Place View")
        verbose_name_plural = _("Place Views")
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["place", "created_at"]),
            models.Index(fields=["user", "created_at"]),
        ]


class DailyPlaceStat(models.Model):
    """Daily aggregated statistics per place."""

    place = models.ForeignKey(
        Place, on_delete=models.CASCADE, related_name="daily_stats", verbose_name=_("Place")
    )
    date = models.DateField(_("Date"), db_index=True)
    views = models.PositiveIntegerField(_("Views"), default=0)
    unique_views = models.PositiveIntegerField(_("Unique Views"), default=0)
    favorites_added = models.PositiveIntegerField(_("Favorites Added"), default=0)
    favorites_removed = models.PositiveIntegerField(_("Favorites Removed"), default=0)
    reviews_added = models.PositiveIntegerField(_("Reviews Added"), default=0)
    avg_rating = models.DecimalField(_("Avg Rating"), max_digits=3, decimal_places=2, default=0)

    class Meta:
        db_table = "daily_place_stats"
        verbose_name = _("Daily Place Stat")
        verbose_name_plural = _("Daily Place Stats")
        unique_together = [("place", "date")]
        ordering = ["-date"]


class PlatformStat(models.Model):
    """Daily platform-wide statistics."""

    date = models.DateField(_("Date"), unique=True)
    total_users = models.PositiveIntegerField(_("Total Users"), default=0)
    new_users = models.PositiveIntegerField(_("New Users"), default=0)
    active_users = models.PositiveIntegerField(_("Active Users"), default=0)
    total_places = models.PositiveIntegerField(_("Total Places"), default=0)
    new_places = models.PositiveIntegerField(_("New Places"), default=0)
    total_reviews = models.PositiveIntegerField(_("Total Reviews"), default=0)
    new_reviews = models.PositiveIntegerField(_("New Reviews"), default=0)
    total_searches = models.PositiveIntegerField(_("Total Searches"), default=0)

    class Meta:
        db_table = "platform_stats"
        verbose_name = _("Platform Stat")
        verbose_name_plural = _("Platform Stats")
        ordering = ["-date"]
