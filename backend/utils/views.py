"""Utility views for DUOVEL."""
import time

from django.conf import settings
from django.db import connection
from django.db.utils import OperationalError
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

try:
    from django.core.cache import cache
    REDIS_AVAILABLE = True
except Exception:
    REDIS_AVAILABLE = False


class HealthCheckView(APIView):
    """Health check endpoint for monitoring."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """Return service health status."""
        start = time.time()
        checks = {}

        # Database check
        try:
            connection.ensure_connection()
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
            checks["database"] = {"status": "ok"}
        except OperationalError as e:
            checks["database"] = {"status": "error", "detail": str(e)}

        # Redis / cache check
        try:
            cache_key = "health_check_ping"
            cache.set(cache_key, "pong", 10)
            result = cache.get(cache_key)
            checks["cache"] = {"status": "ok" if result == "pong" else "error"}
        except Exception as e:
            checks["cache"] = {"status": "error", "detail": str(e)}

        overall_status = "healthy" if all(
            v.get("status") == "ok" for v in checks.values()
        ) else "degraded"

        response_data = {
            "status": overall_status,
            "version": "1.0.0",
            "service": "DUOVEL API",
            "response_time_ms": round((time.time() - start) * 1000, 2),
            "checks": checks,
        }

        http_status = (
            status.HTTP_200_OK
            if overall_status == "healthy"
            else status.HTTP_503_SERVICE_UNAVAILABLE
        )
        return Response(response_data, status=http_status)
