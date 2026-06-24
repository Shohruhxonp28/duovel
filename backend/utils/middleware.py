"""Custom middleware for DUOVEL."""
import logging
import time
from typing import Callable

from django.conf import settings
from django.http import HttpRequest, HttpResponse
from django.utils import translation
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger(__name__)

SUPPORTED_LANGUAGES = {"uz", "ru", "en"}
DEFAULT_LANGUAGE = "en"


class RequestLoggingMiddleware(MiddlewareMixin):
    """Middleware to log all API requests."""

    def process_request(self, request: HttpRequest) -> None:
        request._start_time = time.time()

    def process_response(
        self, request: HttpRequest, response: HttpResponse
    ) -> HttpResponse:
        if hasattr(request, "_start_time"):
            duration = time.time() - request._start_time
            logger.info(
                "%s %s %s %.3fms",
                request.method,
                request.path,
                response.status_code,
                duration * 1000,
            )
        return response


class LanguageMiddleware:
    """
    Middleware to handle language detection from multiple sources.

    Priority order:
    1. X-Language header
    2. User preference (if authenticated)
    3. Accept-Language header
    4. Default language
    """

    def __init__(self, get_response: Callable) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        language = self._get_language(request)
        translation.activate(language)
        request.LANGUAGE_CODE = language
        response = self.get_response(request)
        response["Content-Language"] = language
        return response

    def _get_language(self, request: HttpRequest) -> str:
        # 1. X-Language header
        header_lang = request.headers.get("X-Language", "").lower()
        if header_lang in SUPPORTED_LANGUAGES:
            return header_lang

        # 2. User preference
        if hasattr(request, "user") and request.user.is_authenticated:
            user_lang = getattr(request.user, "language", "").lower()
            if user_lang in SUPPORTED_LANGUAGES:
                return user_lang

        # 3. Accept-Language header
        accept_lang = request.META.get("HTTP_ACCEPT_LANGUAGE", "")
        for lang in accept_lang.split(","):
            lang_code = lang.split(";")[0].strip().split("-")[0].lower()
            if lang_code in SUPPORTED_LANGUAGES:
                return lang_code

        return DEFAULT_LANGUAGE
