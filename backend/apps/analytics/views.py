"""Analytics views."""
from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.db.models import Avg, Count, Sum
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from utils.permissions import IsAdmin

from apps.places.models import Place
from apps.reviews.models import Review

from .models import DailyPlaceStat, PlatformStat, PlaceView

User = get_user_model()


@extend_schema(tags=["analytics"])
class AdminAnalyticsView(APIView):
    """Platform-wide analytics for admins."""

    permission_classes = [IsAuthenticated, IsAdmin]

    @extend_schema(
        summary="Platform overview stats",
        parameters=[
            OpenApiParameter("days", int, description="Number of days to look back (default 30)")
        ],
    )
    def get(self, request):
        days = int(request.query_params.get("days", 30))
        since = date.today() - timedelta(days=days)

        total_users = User.objects.filter(is_active=True).count()
        new_users = User.objects.filter(created_at__date__gte=since).count()
        total_places = Place.objects.filter(status="approved", is_active=True).count()
        pending_places = Place.objects.filter(status="pending").count()
        total_reviews = Review.objects.filter(is_approved=True).count()

        # Daily stats
        daily = list(
            PlatformStat.objects.filter(date__gte=since)
            .order_by("date")
            .values("date", "new_users", "new_places", "new_reviews", "total_searches", "active_users")
        )

        # Top places by views
        top_places = list(
            Place.objects.filter(is_active=True)
            .order_by("-view_count")[:10]
            .values("id", "name", "view_count", "rating", "review_count")
        )

        # Category distribution
        category_dist = list(
            Place.objects.filter(is_active=True, status="approved")
            .values("category__name")
            .annotate(count=Count("id"))
            .order_by("-count")[:10]
        )

        return Response({
            "overview": {
                "total_users": total_users,
                "new_users_period": new_users,
                "total_places": total_places,
                "pending_places": pending_places,
                "total_reviews": total_reviews,
                "days": days,
            },
            "daily_stats": daily,
            "top_places": top_places,
            "category_distribution": category_dist,
        })


@extend_schema(tags=["analytics"])
class BusinessAnalyticsView(APIView):
    """Analytics for business owners."""

    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Business owner analytics",
        parameters=[
            OpenApiParameter("days", int, description="Number of days (default 30)"),
            OpenApiParameter("place_id", int, description="Specific place ID"),
        ],
    )
    def get(self, request):
        days = int(request.query_params.get("days", 30))
        place_id = request.query_params.get("place_id")
        since = date.today() - timedelta(days=days)

        places_qs = Place.objects.filter(owner=request.user, is_active=True)
        if place_id:
            places_qs = places_qs.filter(pk=place_id)

        place_ids = list(places_qs.values_list("id", flat=True))

        # Views over time
        daily_views = list(
            DailyPlaceStat.objects.filter(place_id__in=place_ids, date__gte=since)
            .order_by("date")
            .values("date", "views", "unique_views", "reviews_added", "avg_rating")
        )

        # Totals
        totals = places_qs.aggregate(
            total_views=Sum("view_count"),
            total_reviews=Sum("review_count"),
            total_favorites=Sum("favorite_count"),
            avg_rating=Avg("rating"),
        )

        # Per-place stats
        per_place = list(
            places_qs.values("id", "name", "view_count", "review_count", "favorite_count", "rating")
        )

        # Recent reviews
        recent_reviews = list(
            Review.objects.filter(place_id__in=place_ids, is_approved=True)
            .order_by("-created_at")[:5]
            .values("id", "rating", "text", "user__first_name", "created_at", "place__name")
        )

        return Response({
            "summary": totals,
            "daily_stats": daily_views,
            "places": per_place,
            "recent_reviews": recent_reviews,
            "days": days,
        })
