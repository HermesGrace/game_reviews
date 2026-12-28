from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.http import Http404
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from users.serializers.users import (
    CurrentUserProfileReadSerializer,
    PublicUserProfileReadSerializer,
    UserProfileMinorUpdateSerializer,
    VerifyAccountConfirmSerializer,
)
from users.services.mails import send_verification_email
from users.services.permissions import verify_user_account

User = get_user_model()


# TODO: Split to 2 views with email confirmation
class SimpleVerifyUserAccount(APIView):
    """Vetify user account without any permissions check."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        verify_user_account(request.user.id)

        return Response(status=status.HTTP_200_OK)


class VerifyAccountRequest(APIView):
    """Check user and send email for verification."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        if request.user.is_verified:
            return Response(status=status.HTTP_200_OK)

        send_verification_email(user=request.user)
        return Response(status=status.HTTP_200_OK)


class VerifyAccountConfirm(APIView):
    """Check token and set is_verified field to True."""

    permission_clases = [AllowAny]

    def post(self, request):
        serializer = VerifyAccountConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        uid = serializer.validated_data["uid"]
        token = serializer.validated_data["token"]

        try:
            user_id = force_str(urlsafe_base64_decode(uid))
            user = User.objects.get(pk=user_id)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return Response(
                {"uid": "Invalid uid."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not default_token_generator.check_token(user=user, token=token):
            return Response(
                {"token": "Invalid or expired token."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.is_verified = True  # ty: ignore[missing-attribute] Django ORM dynamic manager magic
        user.save(update_fields=["is_verified"])

        return Response(status=status.HTTP_200_OK)


class CurrentUserProfile(APIView):
    """Read and partially update the authenticated user's profile."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = User.objects.select_related("role").get(pk=request.user.id)

        return Response(
            CurrentUserProfileReadSerializer(user).data, status=status.HTTP_200_OK
        )

    def patch(self, request):
        user = request.user
        serializer = UserProfileMinorUpdateSerializer(
            user, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        updated_user = serializer.save()

        return Response(CurrentUserProfileReadSerializer(updated_user).data)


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
