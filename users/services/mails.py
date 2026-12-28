from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

User = get_user_model()


__all__ = [
    "send_password_reset_email",
    "send_verification_email",
]


def send_password_reset_email(email: str):
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return

    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user=user)

    reset_url = f"http://localhost:3000/reset-password?uid={uid}&token={token}"

    send_mail(
        subject="Password reset",
        message=f"Перейдите по ссылке: {reset_url}",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
        fail_silently=False,
    )


def send_verification_email(user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user=user)

    verify_url = f"http://localhost:3000/me/verify?uid={uid}&token={token}"

    send_mail(
        subject="Verify account",
        message=f"Чтобы подтвердить аккаунт перейдите по ссылке: {verify_url}",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )
