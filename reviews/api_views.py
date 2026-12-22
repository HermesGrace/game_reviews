from django.contrib.auth import get_user_model  #
from django.http import Http404
from rest_framework import status
from rest_framework.permissions import (  #
    IsAuthenticatedOrReadOnly,
)
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication

from .models import Review
from .serializers import ReviewReadSerializer, ReviewWriteSerializer

User = get_user_model()  #


class AllReviews(APIView):
    """Provide GET and POST methods to retrieve a collection of reviews
    and create a new review instance."""

    # TODO: Disable auth for testing
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get(self, request):
        reviews = Review.objects.select_related("author", "game").all()
        serializer = ReviewReadSerializer(reviews, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = ReviewWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # TODO: Disable auth for testing
        # review = serializer.save(author=request.user.id)
        temp_user = User.objects.first()  #
        review = serializer.save(author=temp_user)  #
        return Response(
            ReviewReadSerializer(review).data, status=status.HTTP_201_CREATED
        )


class ReviewDetail(APIView):
    """Provide GET, PUT/PATCH and DELETE methods to retrieve,
    update, or delete a review instance."""

    # TODO: Disable auth for testing
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_object(self, review_id):
        try:
            return Review.objects.select_related("author", "game").get(pk=review_id)
        except Review.DoesNotExist:
            raise Http404

    def get(self, request, review_id):
        review = self.get_object(review_id)
        serializer = ReviewReadSerializer(review)
        return Response(serializer.data)

    def put(self, request, review_id):
        review = self.get_object(review_id)
        serializer = ReviewWriteSerializer(review, data=request.data)
        serializer.is_valid(raise_exception=True)
        updated_review = serializer.save()
        return Response(ReviewReadSerializer(updated_review).data)

    def patch(self, request, review_id):
        review = self.get_object(review_id)
        serializer = ReviewWriteSerializer(review, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated_review = serializer.save()
        return Response(ReviewReadSerializer(updated_review).data)

    def delete(self, request, review_id):
        review = self.get_object(review_id)
        review.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
