"""Views for categories app."""
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from drf_spectacular.utils import extend_schema
from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from utils.permissions import IsAdminOrReadOnly

from .models import Category
from .serializers import CategorySerializer


@extend_schema(tags=["categories"])
class CategoryViewSet(viewsets.ModelViewSet):
    """Category CRUD API."""

    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]
    lookup_field = "slug"
    filterset_fields = ["is_active", "is_featured", "parent"]
    search_fields = ["name", "name_uz", "name_ru"]

    def get_queryset(self):
        qs = Category.objects.prefetch_related("subcategories")
        # Public only sees active, admin sees all
        if not (self.request.user.is_authenticated and self.request.user.role in ("admin", "super_admin")):
            qs = qs.filter(is_active=True)
        # Only show root categories by default
        if self.action == "list":
            qs = qs.filter(parent__isnull=True)
        return qs.order_by("order", "name")

    @method_decorator(cache_page(60 * 15))  # 15 min cache
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
