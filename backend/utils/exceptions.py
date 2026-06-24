"""Custom exception handling for DUOVEL API."""
import logging
from typing import Any

from django.core.exceptions import ValidationError as DjangoValidationError
from django.http import Http404
from rest_framework import status
from rest_framework.exceptions import (
    AuthenticationFailed,
    NotAuthenticated,
    NotFound,
    PermissionDenied,
    ValidationError,
)
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


def custom_exception_handler(exc: Exception, context: dict[str, Any]) -> Response | None:
    """
    Custom exception handler that returns consistent error responses.

    Returns a structured error response for all exceptions.
    """
    # Convert Django validation error to DRF ValidationError
    if isinstance(exc, DjangoValidationError):
        exc = ValidationError(detail=exc.message_dict if hasattr(exc, "message_dict") else exc.messages)

    # Call DRF's default exception handler first
    response = exception_handler(exc, context)

    if response is not None:
        error_data = {
            "success": False,
            "error": {
                "status_code": response.status_code,
                "message": _get_error_message(exc),
                "details": response.data,
            },
        }
        response.data = error_data

        # Log server errors
        if response.status_code >= 500:
            logger.error(
                "Server error: %s - %s",
                exc.__class__.__name__,
                str(exc),
                exc_info=True,
            )
    else:
        # Handle unhandled exceptions
        logger.exception("Unhandled exception: %s", str(exc))
        response = Response(
            {
                "success": False,
                "error": {
                    "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "message": "An internal server error occurred.",
                    "details": {},
                },
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return response


def _get_error_message(exc: Exception) -> str:
    """Get a human-readable error message from exception."""
    if isinstance(exc, NotAuthenticated):
        return "Authentication credentials were not provided."
    elif isinstance(exc, AuthenticationFailed):
        return "Invalid authentication credentials."
    elif isinstance(exc, PermissionDenied):
        return "You do not have permission to perform this action."
    elif isinstance(exc, NotFound | Http404):
        return "The requested resource was not found."
    elif isinstance(exc, ValidationError):
        return "Invalid input data."
    else:
        return str(exc) or "An error occurred."
