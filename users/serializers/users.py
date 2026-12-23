from django.contrib.auth import get_user_model
from rest_framework import serializers

User = get_user_model()


class CurrentUserProfileReadSerializer(serializers.ModelSerializer):
    """Retrieve the authenticated user's account data in read-only mode."""

    role = serializers.CharField(source="role.name", read_only=True)

    class Meta:
        model = User
        fields = [
            "email",
            "username",
            "role",
        ]
        read_only_fields = fields


class PublicUserProfileReadSerializer(serializers.ModelSerializer):
    """Retrieve another user's public account data in read-only mode."""

    role = serializers.CharField(source="role.name", read_only=True)

    class Meta:
        model = User
        fields = ["username", "role"]
        read_only_fields = fields
