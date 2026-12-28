from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

User = get_user_model()


def normalize_email(value: str) -> str:
    """Make email to unified form"""
    return value.strip().lower()


def validate_user_password(value: str, user=None) -> str:
    """Validate password using Django's validators,
    user is optional argument needed for some validators.
    """
    try:
        validate_password(value, user=None)
    except DjangoValidationError as e:
        raise serializers.ValidationError(e.messages)
    return value


class UserRegisterSerializer(serializers.ModelSerializer):
    """Serialize and validate email, username and password field for user creation."""

    class Meta:
        model = User
        fields = [
            "email",
            "username",
            "password",
        ]
        extra_kwargs = {
            "password": {"write_only": True},
            "email": {"validators": []},
            "username": {"validators": []},
        }

    def validate_email(self, value: str) -> str:
        return normalize_email(value)

    def validate_password(self, value: str) -> str:
        return validate_user_password(value)

    def validate(self, attrs):
        email = attrs.get("email")
        username = attrs.get("username")

        errors = {}

        if User.objects.filter(email__iexact=email).exists():
            errors["email"] = ["custom user with this email already exists."]

        if User.objects.filter(username__iexact=username).exists():
            errors["username"] = ["custom user with this username already exists."]

        if errors:
            raise ValidationError(errors)

        return attrs


class ChangePasswordSerializer(serializers.Serializer):
    """Serialize old and new password pair and validate them."""

    old_password = serializers.CharField(write_only=True, max_length=128)
    new_password = serializers.CharField(write_only=True, max_length=128)

    def validate_old_password(self, value: str) -> str:
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Old password don't match.")

        return value

    def validate_new_password(self, value: str) -> str:
        user = self.context["request"].user
        return validate_user_password(value, user=user)


class PasswordResetRequestEmailSerializer(serializers.ModelSerializer):
    """Serialize and validate email field."""

    class Meta:
        model = User
        fields = ["email"]

    def validate_email(self, value: str) -> str:
        return normalize_email(value)


class PasswordResetConfirmSerializer(serializers.Serializer):
    """Serialize and validate without decodede uid"""

    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, max_length=128)

    def validate_new_password(self, value: str) -> str:
        return validate_user_password(value)
