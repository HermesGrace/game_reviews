from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication

from users.serializers.auth import ChangePasswordSerializer, UserRegisterSerializer
from users.services.tokens import create_tokens, revoke_all_tokens

User = get_user_model()


class UserRegister(APIView):
    """Receive JSON with email, username and password, create user after validation
    and return access and refresh tokens."""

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

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def delete(self, request):
        user = request.user
        revoke_all_tokens(user)
        user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ChangePassword(APIView):
    """Change user password to new one."""

    authentication_classes = [JWTAuthentication]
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
