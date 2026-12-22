from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from users.serializers.auth import UserRegisterSerializer
from users.services.tokens import create_tokens


class UserRegister(APIView):
    """Receive JSON with email, username and password, create user after validation
    and return access and refresh tokens."""

    def post(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        tokens = create_tokens(user=user)

        return Response(tokens, status=status.HTTP_201_CREATED)
