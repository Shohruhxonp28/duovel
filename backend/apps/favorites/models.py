"""Favorite models for DUOVEL."""
from django.contrib.auth import get_user_model
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.places.models import Place

User = get_user_model()


class Favorite(models.Model):
    """A user's saved/favorite place."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="favorites",
        verbose_name=_("User"),
    )
    place = models.ForeignKey(
        Place,
        on_delete=models.CASCADE,
        related_name="favorites",
        verbose_name=_("Place"),
    )
    created_at = models.DateTimeField(_("Created At"), auto_now_add=True)

    class Meta:
        db_table = "favorites"
        verbose_name = _("Favorite")
        verbose_name_plural = _("Favorites")
        unique_together = [("user", "place")]
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "created_at"]),
            models.Index(fields=["place"]),
        ]

    def __str__(self) -> str:
        return f"{self.user} ♥ {self.place}"

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            Place.objects.filter(pk=self.place_id).update(
                favorite_count=models.F("favorite_count") + 1
            )

    def delete(self, *args, **kwargs):
        place_id = self.place_id
        super().delete(*args, **kwargs)
        Place.objects.filter(pk=place_id).update(
            favorite_count=models.F("favorite_count") - 1
        )
