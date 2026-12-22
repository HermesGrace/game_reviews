from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    # Default SSR admin panel
    path("admin/", admin.site.urls),
    # New REST API urls
    path("api/reviews/", include("reviews.api_urls")),
    path("api/auth/", include("users.auth_urls")),
    path("api/users/", include("users.api_urls")),
    # Old SSR urls
    path("accounts/", include("users.urls")),
    path("", include("reviews.urls")),
]
