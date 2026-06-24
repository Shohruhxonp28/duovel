"""URL patterns for analytics app."""
from django.urls import path

from .views import AdminAnalyticsView, BusinessAnalyticsView

urlpatterns = [
    path("admin/", AdminAnalyticsView.as_view(), name="admin-analytics"),
    path("business/", BusinessAnalyticsView.as_view(), name="business-analytics"),
]
