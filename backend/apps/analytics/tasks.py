"""Celery tasks for analytics."""
import logging
from datetime import date, timedelta

from celery import shared_task

logger = logging.getLogger(__name__)


@shared_task(queue="analytics")
def aggregate_daily_place_stats(target_date: str | None = None) -> None:
    """Aggregate place stats for a given date (defaults to yesterday)."""
    from datetime import datetime
    from django.db.models import Avg, Count
    from apps.places.models import Place
    from apps.reviews.models import Review
    from .models import DailyPlaceStat, PlaceView

    if target_date:
        d = datetime.strptime(target_date, "%Y-%m-%d").date()
    else:
        d = date.today() - timedelta(days=1)

    logger.info("Aggregating daily place stats for %s", d)

    places = Place.objects.filter(is_active=True)
    for place in places:
        views = PlaceView.objects.filter(place=place, created_at__date=d)
        reviews = Review.objects.filter(place=place, created_at__date=d, is_approved=True)
        avg_rating = reviews.aggregate(avg=Avg("rating"))["avg"] or 0

        DailyPlaceStat.objects.update_or_create(
            place=place,
            date=d,
            defaults={
                "views": views.count(),
                "unique_views": views.values("ip_address").distinct().count(),
                "reviews_added": reviews.count(),
                "avg_rating": round(avg_rating, 2),
            },
        )

    logger.info("Done aggregating stats for %s", d)


@shared_task(queue="analytics")
def aggregate_platform_stats(target_date: str | None = None) -> None:
    """Aggregate platform-wide stats."""
    from datetime import datetime
    from django.contrib.auth import get_user_model
    from apps.places.models import Place
    from apps.reviews.models import Review
    from apps.places.models import SearchHistory
    from .models import PlatformStat

    User = get_user_model()

    if target_date:
        d = datetime.strptime(target_date, "%Y-%m-%d").date()
    else:
        d = date.today() - timedelta(days=1)

    PlatformStat.objects.update_or_create(
        date=d,
        defaults={
            "total_users": User.objects.filter(is_active=True).count(),
            "new_users": User.objects.filter(created_at__date=d).count(),
            "active_users": User.objects.filter(last_seen__date=d).count(),
            "total_places": Place.objects.filter(is_active=True).count(),
            "new_places": Place.objects.filter(created_at__date=d).count(),
            "total_reviews": Review.objects.filter(is_approved=True).count(),
            "new_reviews": Review.objects.filter(created_at__date=d).count(),
            "total_searches": SearchHistory.objects.filter(created_at__date=d).count(),
        },
    )
    logger.info("Platform stats aggregated for %s", d)
