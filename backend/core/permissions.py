from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """Permission class for admin users only."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == 'admin'
        )


class IsCustomer(BasePermission):
    """Permission class for customer users."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == 'customer'
        )


class IsNotBlockedForBidding(BasePermission):
    """Permission to check if user is not blocked from bidding."""

    message = "You have been blocked from bidding."

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and not request.user.is_blocked
        )


class IsOwnerOrAdmin(BasePermission):
    """Permission to allow owners or admins."""

    def has_object_permission(self, request, view, obj):
        if request.user.role == 'admin':
            return True
        return obj.user == request.user
