"""DRF filters for the places app."""
import django_filters
from django.db.models import QuerySet

from .models import Place, PlaceStatus


class PlaceFilter(django_filters.FilterSet):
    """Filter set for Place model."""

    category = django_filters.CharFilter(field_name="category__slug")
    city = django_filters.CharFilter(field_name="city", lookup_expr="iexact")
    min_rating = django_filters.NumberFilter(field_name="rating", lookup_expr="gte")
    max_rating = django_filters.NumberFilter(field_name="rating", lookup_expr="lte")
    price_range = django_filters.NumberFilter(field_name="price_range")
    is_verified = django_filters.BooleanFilter(field_name="is_verified")
    is_featured = django_filters.BooleanFilter(field_name="is_featured")
    is_open = django_filters.BooleanFilter(method="filter_is_open")
    tags = django_filters.CharFilter(method="filter_tags")
    status = django_filters.ChoiceFilter(choices=PlaceStatus.choices)
    owner = django_filters.NumberFilter(field_name="owner__id")

    class Meta:
        model = Place
        fields = [
            "category", "city", "min_rating", "max_rating",
            "price_range", "is_verified", "is_featured",
        ]

    def filter_is_open(self, queryset: QuerySet, name: str, value: bool) -> QuerySet:
        """Filter by open status — this is done in Python after DB query."""
        if value is None:
            return queryset
        # Tag instances for Python filtering
        result = [p for p in queryset if p.is_open_now == value]
        return queryset.filter(pk__in=[p.pk for p in result])

    def filter_tags(self, queryset: QuerySet, name: str, value: str) -> QuerySet:
        """Filter by tags (comma-separated)."""
        tags = [t.strip().lower() for t in value.split(",") if t.strip()]
        if not tags:
            return queryset
        q = queryset.none()
        for tag in tags:
            q |= queryset.filter(tags__contains=[tag])
        return q.distinct()
