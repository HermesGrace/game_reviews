from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    #
    path("api/reviews/", include("reviews.api_urls")),
    path("api/users/", include("users.api_urls")),
    #
    path("accounts/", include("users.urls")),
    path("", include("reviews.urls")),
]
