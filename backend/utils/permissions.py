"""Custom DRF permissions for DUOVEL."""
from rest_framework.permissions import BasePermission, IsAuthenticated


class IsOwnerOrReadOnly(BasePermission):
    """Allow write access only to object owner."""

    def has_object_permission(self, request, view, obj):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        owner = getattr(obj, "owner", None) or getattr(obj, "user", None)
        return owner == request.user


class IsBusinessOwner(IsAuthenticated):
    """Allow access only to users with business profiles."""

    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        return (
            request.user.role in ("business", "admin", "super_admin")
            and hasattr(request.user, "business_profile")
        )


class IsAdminOrReadOnly(BasePermission):
    """Allow write access only to admin users."""

    def has_permission(self, request, view):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        return (
            request.user.is_authenticated
            and request.user.role in ("admin", "super_admin")
        )


class IsAdmin(IsAuthenticated):
    """Allow access only to admin users."""

    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        return request.user.role in ("admin", "super_admin")


class IsSuperAdmin(IsAuthenticated):
    """Allow access only to super admin users."""

    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        return request.user.role == "super_admin"


class IsVerifiedBusiness(IsAuthenticated):
    """Allow access only to verified business owners."""

    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        if request.user.role not in ("business", "admin", "super_admin"):
            return False
        business = getattr(request.user, "business_profile", None)
        return business is not None and business.is_verified


class IsPlaceOwner(IsAuthenticated):
    """Allow access only to the place owner."""

    def has_object_permission(self, request, view, obj):
        if not self.has_permission(request, view):
            return False
        # Check if user is admin
        if request.user.role in ("admin", "super_admin"):
            return True
        # Check place owner
        return obj.owner == request.user
