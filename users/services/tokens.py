from rest_framework_simplejwt.token_blacklist.models import (
    BlacklistedToken,
    OutstandingToken,
)
from rest_framework_simplejwt.tokens import RefreshToken

__all__ = [
    "create_tokens",
    "revoke_all_tokens",
]


def create_tokens(user) -> dict:
    """Return refresh and access tokens for user."""
    refresh = RefreshToken.for_user(user)
    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }


def revoke_all_tokens(user) -> None:
    """Blacklist all user refresh tokens."""
    tokens = OutstandingToken.objects.filter(user=user)
    for token in tokens:
        BlacklistedToken.objects.get_or_create(token=token)
