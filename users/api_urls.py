from django.urls import path

from .api_views.users import (
    CurrentUserProfile,
    PublicUserProfileRead,
    SimpleVerifyUserAccount,
    VerifyAccountConfirm,
    VerifyAccountRequest,
)

app_name = "api_urls"

urlpatterns = [
    path("me/", CurrentUserProfile.as_view(), name="my_profile"),
    path("me/verify/", VerifyAccountRequest.as_view(), name="verify_account"),
    path("me/verify/confirm/", VerifyAccountConfirm.as_view(), name="verify_confirm"),
    path("<int:user_id>/", PublicUserProfileRead.as_view(), name="other_profile"),
    path("verify/", SimpleVerifyUserAccount.as_view(), name="verify_account"),
]
