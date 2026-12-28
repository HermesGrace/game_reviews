from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from users.serializers.auth import (
    ChangePasswordSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestEmailSerializer,
    UserRegisterSerializer,
)
from users.services.mails import send_password_reset_email
from users.services.tokens import create_tokens, revoke_all_tokens

User = get_user_model()


class UserRegister(APIView):
    """Receive JSON with email, username and password, create user after validation
    and return access and refresh tokens."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        password = serializer.validated_data.pop("password")
        user = User.objects.create_user(  # ty: ignore[missing-attribute] Django ORM dynamic manager magic
            **serializer.validated_data,
            password=password,
        )
        tokens = create_tokens(user=user)

        return Response(tokens, status=status.HTTP_201_CREATED)


class UserDeleteAccount(APIView):
    """Extract user from request and delete him from database."""

    permission_classes = [IsAuthenticated]

    def delete(self, request):
        user = request.user
        revoke_all_tokens(user)
        user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ChangePassword(APIView):
    """Change user password to new one."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)

        user = request.user
        user.set_password(serializer.validated_data["new_password"])
        user.save(update_fields=["password"])
        revoke_all_tokens(user)

        return Response(status=status.HTTP_200_OK)


class PasswordResetRequest(APIView):
    """Receive POST method, and send mail to correct adress.
    Always return 200 code."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestEmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        send_password_reset_email(email=serializer.validated_data["email"])

        return Response(status=status.HTTP_200_OK)


class PasswordResetConfirm(APIView):
    """Receive POST method with uid and token,
    check token and set validated password."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        uid = serializer.validated_data["uid"]
        token = serializer.validated_data["token"]
        new_password = serializer.validated_data["new_password"]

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

        user.set_password(new_password)
        user.save(update_fields=["password"])
        revoke_all_tokens(user)

        return Response(status=status.HTTP_200_OK)
