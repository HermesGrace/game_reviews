from django.urls import path

from .api_views import AllReviews, CurrentUserReviews, ReviewDetail

app_name = "api_reviews"
urlpatterns = [
    path("", AllReviews.as_view(), name="api_all_reviews"),
    path("<int:review_id>/", ReviewDetail.as_view(), name="api_reviews_detail"),
    path("me/", CurrentUserReviews.as_view(), name="my_reviews"),
]
