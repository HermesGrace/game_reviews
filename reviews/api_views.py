from django.http import HttpResponse, JsonResponse

from .models import Review
from .serializers import ReadReviewSerializer


def review_detail(request, review_id):
    try:
        review = Review.objects.select_related("author", "game").get(pk=review_id)
    except Review.DoesNotExist:
        return HttpResponse(status=404)

    if request.method == "GET":
        serializer = ReadReviewSerializer(review)
        return JsonResponse(serializer.data)
