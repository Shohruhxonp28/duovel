"""HTTP client for communicating with the DUOVEL backend API."""
import logging
from typing import Any

import httpx

from config import settings

logger = logging.getLogger(__name__)

API_BASE = settings.api_base_url
TIMEOUT = 15.0


class APIClient:
    """Async HTTP client for the DUOVEL backend."""

    def __init__(self):
        self._client = httpx.AsyncClient(base_url=API_BASE, timeout=TIMEOUT)

    async def close(self):
        await self._client.aclose()

    # ------------------------------------------------------------------ #
    # Auth
    # ------------------------------------------------------------------ #
    async def telegram_mini_app_login(
        self, init_data: str, language: str = "en"
    ) -> dict[str, Any] | None:
        """Login via Telegram Mini App init data and get JWT tokens."""
        try:
            resp = await self._client.post(
                "/auth/telegram/mini-app/",
                json={"init_data": init_data, "language": language},
            )
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            logger.error("API login error: %s", e)
            return None

    async def telegram_widget_login(
        self, auth_data: dict[str, Any], language: str = "en"
    ) -> dict[str, Any] | None:
        """Login via Telegram Login Widget data."""
        try:
            resp = await self._client.post(
                "/auth/telegram/",
                json=auth_data,
                headers={"X-Language": language},
            )
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            logger.error("API widget login error: %s", e)
            return None

    # ------------------------------------------------------------------ #
    # Users
    # ------------------------------------------------------------------ #
    async def get_profile(self, token: str) -> dict[str, Any] | None:
        try:
            resp = await self._client.get(
                "/users/me/",
                headers={"Authorization": f"Bearer {token}"},
            )
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            logger.error("API get_profile error: %s", e)
            return None

    async def update_language(self, token: str, language: str) -> bool:
        try:
            resp = await self._client.patch(
                "/users/me/update/",
                json={"language": language},
                headers={"Authorization": f"Bearer {token}"},
            )
            resp.raise_for_status()
            return True
        except Exception as e:
            logger.error("API update_language error: %s", e)
            return False

    # ------------------------------------------------------------------ #
    # Favorites
    # ------------------------------------------------------------------ #
    async def get_favorites(self, token: str) -> list[dict] | None:
        try:
            resp = await self._client.get(
                "/favorites/",
                headers={"Authorization": f"Bearer {token}"},
            )
            resp.raise_for_status()
            data = resp.json()
            return data.get("results", [])
        except Exception as e:
            logger.error("API get_favorites error: %s", e)
            return None

    # ------------------------------------------------------------------ #
    # Places
    # ------------------------------------------------------------------ #
    async def search_places(self, query: str, language: str = "en") -> list[dict]:
        try:
            resp = await self._client.get(
                "/search/",
                params={"q": query, "page_size": 5},
                headers={"X-Language": language},
            )
            resp.raise_for_status()
            return resp.json().get("results", [])
        except Exception as e:
            logger.error("API search_places error: %s", e)
            return []

    async def get_featured_places(self, language: str = "en") -> list[dict]:
        try:
            resp = await self._client.get(
                "/places/featured/",
                headers={"X-Language": language},
            )
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            logger.error("API get_featured error: %s", e)
            return []

    async def get_categories(self, language: str = "en") -> list[dict]:
        try:
            resp = await self._client.get(
                "/categories/",
                headers={"X-Language": language},
            )
            resp.raise_for_status()
            return resp.json().get("results", [])
        except Exception as e:
            logger.error("API get_categories error: %s", e)
            return []


# Global singleton
api_client = APIClient()
