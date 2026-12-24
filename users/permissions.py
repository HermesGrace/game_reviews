from rest_framework.permissions import BasePermission

from users.services.permissions import check_user_is_verified


class IsVerified(BasePermission):
    message = "Only verified users can perform this action."

    def has_permission(self, request, view) -> bool:
        return check_user_is_verified(request.user)
