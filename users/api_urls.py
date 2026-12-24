from django.urls import path

from .api_views.users import (
    CurrentUserProfileRead,
    PublicUserProfileRead,
    SimpleVerifyUserAccount,
)

app_name = "api_urls"

urlpatterns = [
    path("me/", CurrentUserProfileRead.as_view(), name="my_profile"),
    path("<int:user_id>/", PublicUserProfileRead.as_view(), name="other_profile"),
    path("verify/", SimpleVerifyUserAccount.as_view(), name="verify_account"),
]
