"""Signals for the places app."""
import logging

from django.contrib.postgres.search import SearchVector
from django.db.models.signals import post_delete, post_save, pre_save
from django.dispatch import receiver

from .models import Place, PlaceImage

logger = logging.getLogger(__name__)


@receiver(post_save, sender=Place)
def update_place_search_vector(sender, instance: Place, **kwargs) -> None:
    """Update full-text search vector when a place is saved."""
    try:
        Place.objects.filter(pk=instance.pk).update(
            search_vector=(
                SearchVector("name", weight="A", config="simple")
                + SearchVector("name_uz", weight="A", config="simple")
                + SearchVector("name_ru", weight="A", config="simple")
                + SearchVector("description", weight="B", config="simple")
                + SearchVector("address", weight="C", config="simple")
                + SearchVector("city", weight="C", config="simple")
            )
        )
    except Exception as e:
        logger.error("Error updating search vector for place %s: %s", instance.pk, e)


@receiver(post_save, sender=Place)
def update_category_place_count(sender, instance: Place, **kwargs) -> None:
    """Update category place count when a place is saved."""
    if instance.category:
        try:
            instance.category.update_place_count()
        except Exception as e:
            logger.error("Error updating category place count: %s", e)


@receiver(post_delete, sender=Place)
def update_category_count_on_delete(sender, instance: Place, **kwargs) -> None:
    """Update category count when a place is deleted."""
    if instance.category:
        try:
            instance.category.update_place_count()
        except Exception as e:
            logger.error("Error updating category count on delete: %s", e)
