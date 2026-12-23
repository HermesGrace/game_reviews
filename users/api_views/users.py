from django.contrib.auth import get_user_model
from django.http import Http404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication

from users.serializers.users import (
    CurrentUserProfileReadSerializer,
    PublicUserProfileReadSerializer,
)

User = get_user_model()


class CurrentUserProfileRead(APIView):
    """Return the authenticated user's account data."""

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = User.objects.select_related("role").get(pk=request.user.id)

        return Response(CurrentUserProfileReadSerializer(user).data)


class PublicUserProfileRead(APIView):
    """Return another user's public ccount data."""

    def get(self, request, user_id: int):
        try:
            user = User.objects.select_related("role").get(pk=user_id)
        except User.DoesNotExist:
            raise Http404

        return Response(PublicUserProfileReadSerializer(user).data)
