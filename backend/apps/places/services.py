"""Service layer for the places app."""
import logging
import math
from typing import Any

from django.contrib.postgres.search import SearchQuery, SearchRank, SearchVector
from django.db.models import DecimalField, ExpressionWrapper, F, FloatField, Q, QuerySet, Value
from django.db.models.functions import Power, Sqrt

from utils.helpers import calculate_bounding_box

from .models import Place, PlaceStatus, SearchHistory

logger = logging.getLogger(__name__)


class PlaceService:
    """Business logic for places."""

    @staticmethod
    def get_public_queryset() -> QuerySet:
        """Return the base queryset for public-facing place queries."""
        return (
            Place.objects.select_related("category", "owner")
            .prefetch_related("images")
            .filter(status=PlaceStatus.APPROVED, is_active=True)
        )

    @staticmethod
    def get_nearby(
        lat: float,
        lon: float,
        radius_km: float = 5.0,
        queryset: QuerySet | None = None,
    ) -> QuerySet:
        """
        Return places within radius_km of the given coordinates,
        annotated with distance_km, ordered by distance.

        Uses bounding-box pre-filter for performance, then precise Haversine distance.
        """
        if queryset is None:
            queryset = PlaceService.get_public_queryset()

        # Fast bounding-box pre-filter
        min_lat, max_lat, min_lon, max_lon = calculate_bounding_box(lat, lon, radius_km)
        queryset = queryset.filter(
            latitude__range=(min_lat, max_lat),
            longitude__range=(min_lon, max_lon),
        )

        # Precise Haversine distance annotation (SQL approximation)
        # Formula: 6371 * 2 * ASIN(SQRT(
        #   POWER(SIN((lat2-lat1)/2*pi/180), 2) +
        #   COS(lat1*pi/180) * COS(lat2*pi/180) * POWER(SIN((lon2-lon1)/2*pi/180), 2)
        # ))
        # Django doesn't have ASIN natively, so we use a close polynomial approximation
        # via annotated fields and Python-side distance filtering for accuracy.
        from django.db.models import Func

        class Radians(Func):
            function = "RADIANS"

        class Sin(Func):
            function = "SIN"

        class Cos(Func):
            function = "COS"

        class Asin(Func):
            function = "ASIN"

        lat_rad = Radians(F("latitude"), output_field=FloatField())
        lon_rad = Radians(F("longitude"), output_field=FloatField())
        lat_diff = Radians(
            ExpressionWrapper(F("latitude") - Value(lat), output_field=DecimalField()),
            output_field=FloatField(),
        )
        lon_diff = Radians(
            ExpressionWrapper(F("longitude") - Value(lon), output_field=DecimalField()),
            output_field=FloatField(),
        )

        a = ExpressionWrapper(
            Power(Sin(ExpressionWrapper(lat_diff / Value(2), output_field=FloatField())), 2, output_field=FloatField())
            + Cos(Radians(Value(lat), output_field=FloatField()))
            * Cos(lat_rad)
            * Power(Sin(ExpressionWrapper(lon_diff / Value(2), output_field=FloatField())), 2, output_field=FloatField()),
            output_field=FloatField(),
        )

        distance = ExpressionWrapper(
            Value(6371.0) * Value(2.0) * Asin(Sqrt(a, output_field=FloatField()), output_field=FloatField()),
            output_field=FloatField(),
        )

        queryset = queryset.annotate(distance_km=distance).filter(
            distance_km__lte=radius_km
        ).order_by("distance_km")

        return queryset

    @staticmethod
    def full_text_search(
        query: str,
        queryset: QuerySet | None = None,
        language: str = "en",
    ) -> QuerySet:
        """
        Perform full-text search using PostgreSQL SearchVector.

        Falls back to icontains if no FTS index exists.
        """
        if queryset is None:
            queryset = PlaceService.get_public_queryset()

        if not query or not query.strip():
            return queryset

        search_query = SearchQuery(query, config="simple", search_type="websearch")

        try:
            queryset = (
                queryset.annotate(rank=SearchRank(F("search_vector"), search_query))
                .filter(
                    Q(search_vector=search_query)
                    | Q(name__icontains=query)
                    | Q(name_uz__icontains=query)
                    | Q(name_ru__icontains=query)
                    | Q(address__icontains=query)
                    | Q(city__icontains=query)
                )
                .order_by("-rank", "-rating")
            )
        except Exception:
            # Fallback to simple icontains
            queryset = queryset.filter(
                Q(name__icontains=query)
                | Q(name_uz__icontains=query)
                | Q(name_ru__icontains=query)
                | Q(address__icontains=query)
                | Q(city__icontains=query)
                | Q(description__icontains=query)
            )

        return queryset

    @staticmethod
    def record_search(
        query: str,
        results_count: int,
        user=None,
        category=None,
        ip_address: str | None = None,
    ) -> None:
        """Record a search query for analytics."""
        try:
            SearchHistory.objects.create(
                user=user,
                query=query[:500],
                results_count=results_count,
                category=category,
                ip_address=ip_address,
            )
        except Exception as e:
            logger.error("Error recording search: %s", e)

    @staticmethod
    def approve_place(place: Place, admin_user) -> None:
        """Approve a place for public listing."""
        from django.utils import timezone
        place.status = PlaceStatus.APPROVED
        place.reviewed_by = admin_user
        place.reviewed_at = timezone.now()
        place.save(update_fields=["status", "reviewed_by", "reviewed_at"])

    @staticmethod
    def reject_place(place: Place, admin_user, reason: str = "") -> None:
        """Reject a place."""
        from django.utils import timezone
        place.status = PlaceStatus.REJECTED
        place.rejection_reason = reason
        place.reviewed_by = admin_user
        place.reviewed_at = timezone.now()
        place.save(update_fields=["status", "rejection_reason", "reviewed_by", "reviewed_at"])

    @staticmethod
    def get_popular_searches(limit: int = 10) -> list[dict]:
        """Get most popular search terms."""
        from django.db.models import Count
        return list(
            SearchHistory.objects.values("query")
            .annotate(count=Count("id"))
            .order_by("-count")[:limit]
        )

    @staticmethod
    def get_featured_places(limit: int = 10) -> QuerySet:
        """Get featured places for homepage."""
        return PlaceService.get_public_queryset().filter(
            is_featured=True
        ).order_by("-rating", "-review_count")[:limit]

    @staticmethod
    def get_trending_places(limit: int = 10) -> QuerySet:
        """Get trending places based on recent view counts."""
        return PlaceService.get_public_queryset().order_by(
            "-view_count", "-rating"
        )[:limit]
