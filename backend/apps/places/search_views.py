"""Search views for the places app."""
import logging

from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from utils.pagination import StandardPagination

from .serializers import PlaceListSerializer
from .services import PlaceService

logger = logging.getLogger(__name__)


@extend_schema(tags=["search"])
class PlaceSearchView(APIView):
    """Full-text and geo search for places."""

    permission_classes = [AllowAny]
    pagination_class = StandardPagination

    @extend_schema(
        summary="Search places",
        parameters=[
            OpenApiParameter("q", str, description="Search query"),
            OpenApiParameter("lat", float, description="Latitude for geo search"),
            OpenApiParameter("lon", float, description="Longitude for geo search"),
            OpenApiParameter("radius", float, description="Radius in km"),
            OpenApiParameter("category", str, description="Category slug"),
            OpenApiParameter("city", str, description="City name"),
            OpenApiParameter("page", int, description="Page number"),
            OpenApiParameter("page_size", int, description="Page size"),
        ],
    )
    def get(self, request):
        query = request.query_params.get("q", "").strip()
        lat = request.query_params.get("lat")
        lon = request.query_params.get("lon")
        radius = request.query_params.get("radius", 5.0)
        category_slug = request.query_params.get("category", "")
        city = request.query_params.get("city", "")

        queryset = PlaceService.get_public_queryset()

        # Full-text search
        if query:
            queryset = PlaceService.full_text_search(
                query, queryset, language=getattr(request, "LANGUAGE_CODE", "en")
            )

        # Geo search
        if lat and lon:
            try:
                lat_f = float(lat)
                lon_f = float(lon)
                radius_f = min(float(radius), 50.0)
                queryset = PlaceService.get_nearby(lat_f, lon_f, radius_f, queryset)
            except (ValueError, TypeError):
                pass

        # Category filter
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)

        # City filter
        if city:
            queryset = queryset.filter(city__iexact=city)

        results_count = queryset.count()

        # Record search for analytics
        if query:
            user = request.user if request.user.is_authenticated else None
            ip = _get_client_ip(request)
            PlaceService.record_search(query, results_count, user=user, ip_address=ip)

        # Paginate
        paginator = StandardPagination()
        page = paginator.paginate_queryset(queryset, request)
        if page is not None:
            serializer = PlaceListSerializer(page, many=True, context={"request": request})
            return paginator.get_paginated_response(serializer.data)

        serializer = PlaceListSerializer(queryset, many=True, context={"request": request})
        return Response({"count": results_count, "results": serializer.data})


@extend_schema(tags=["search"])
class SearchSuggestionsView(APIView):
    """Return search suggestions (popular searches + autocomplete)."""

    permission_classes = [AllowAny]

    @extend_schema(
        summary="Get search suggestions",
        parameters=[OpenApiParameter("q", str, description="Partial query for autocomplete")],
    )
    def get(self, request):
        query = request.query_params.get("q", "").strip()

        suggestions = []
        if query and len(query) >= 2:
            # Autocomplete from place names
            places = (
                PlaceService.get_public_queryset()
                .filter(name__icontains=query)
                .values("name", "slug", "city")[:5]
            )
            suggestions.extend([
                {"type": "place", "text": p["name"], "slug": p["slug"], "city": p["city"]}
                for p in places
            ])

        # Popular searches
        popular = PlaceService.get_popular_searches(limit=5)
        popular_list = [
            {"type": "popular", "text": p["query"], "count": p["count"]}
            for p in popular
        ]

        return Response({"suggestions": suggestions, "popular": popular_list})


def _get_client_ip(request) -> str | None:
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")
