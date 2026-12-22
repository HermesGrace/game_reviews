from django.contrib.auth import get_user_model
from rest_framework import serializers

User = get_user_model()


class UserRegisterSerializer(serializers.ModelSerializer):
    """Receive email, username and password field for user creation."""

    class Meta:
        model = User
        fields = [
            "email",
            "username",
            "password",
        ]
