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
            "is_verified",
            "bio",
            "role",
        ]
        read_only_fields = fields


class PublicUserProfileReadSerializer(serializers.ModelSerializer):
    """Retrieve another user's public account data in read-only mode."""

    role = serializers.CharField(source="role.name", read_only=True)

    class Meta:
        model = User
        fields = ["username", "is_verified", "bio", "role"]
        read_only_fields = fields


class UserProfileMinorUpdateSerializer(serializers.ModelSerializer):
    """Serialize and update minor fields of a user's profile."""

    class Meta:
        model = User
        fields = ["username", "bio"]


class VerifyAccountConfirmSerializer(serializers.Serializer):
    """Serialize uid and token fields."""

    uid = serializers.CharField(write_only=True)
    token = serializers.CharField(write_only=True)
