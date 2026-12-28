from django.urls import path
from rest_framework_simplejwt.views import (
    TokenBlacklistView,
    TokenObtainPairView,
    TokenRefreshView,
)

from .api_views.auth import (
    ChangePassword,
    PasswordResetConfirm,
    PasswordResetRequest,
    UserDeleteAccount,
    UserRegister,
)

app_name = "api_auth"

urlpatterns = [
    path("register/", UserRegister.as_view(), name="register"),
    path("token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("logout/", TokenBlacklistView.as_view(), name="logout"),
    path("delete-account/", UserDeleteAccount.as_view(), name="delete_account"),
    path("password/change/", ChangePassword.as_view(), name="change_password"),
    path("password/reset/", PasswordResetRequest.as_view(), name="password_reset"),
    path(
        "password/reset/confirm/",
        PasswordResetConfirm.as_view(),
        name="password_reset_confirm",
    ),
]
