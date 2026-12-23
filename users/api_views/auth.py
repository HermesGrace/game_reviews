from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication

from users.serializers.auth import UserRegisterSerializer
from users.services.tokens import create_tokens, revoke_all_tokens


class UserRegister(APIView):
    """Receive JSON with email, username and password, create user after validation
    and return access and refresh tokens."""

    def post(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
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
