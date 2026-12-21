from django.urls import path

from . import api_views

app_name = "api_reviews"
urlpatterns = [
    path("", api_views.AllReviews.as_view(), name="api_all_reviews"),
    path(
        "<int:review_id>/", api_views.ReviewDetail.as_view(), name="api_reviews_detail"
    ),
]
