from django.urls import path

from . import api_views

app_name = "api_reviews"
urlpatterns = [
    path("<int:review_id>/", api_views.review_detail, name="test_simple_api"),
]
