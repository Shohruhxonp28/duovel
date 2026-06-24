"""Places app configuration."""
from django.apps import AppConfig


class PlacesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.places"
    verbose_name = "Places"

    def ready(self):
        import apps.places.signals  # noqa: F401
