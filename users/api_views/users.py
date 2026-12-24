from django.contrib.auth import get_user_model
from django.http import Http404
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from users.serializers.users import (
    CurrentUserProfileReadSerializer,
    PublicUserProfileReadSerializer,
)
from users.services.permissions import verify_user_account

User = get_user_model()


# TODO: Split to 2 views with email confirmation
class SimpleVerifyUserAccount(APIView):
    """Vetify user account without any permissions check."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        verify_user_account(request.user.id)

        return Response(status=status.HTTP_200_OK)


class CurrentUserProfileRead(APIView):
    """Return the authenticated user's account data."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = User.objects.select_related("role").get(pk=request.user.id)

        return Response(
            CurrentUserProfileReadSerializer(user).data, status=status.HTTP_200_OK
        )


class PublicUserProfileRead(APIView):
    """Return another user's public ccount data."""

    permission_classes = [AllowAny]

    def get(self, request, user_id: int):
        try:
            user = User.objects.select_related("role").get(pk=user_id)
        except User.DoesNotExist:
            raise Http404

        return Response(
            PublicUserProfileReadSerializer(user).data, status=status.HTTP_200_OK
        )
