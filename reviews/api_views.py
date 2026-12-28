from django.http import Http404
from rest_framework import status
from rest_framework.exceptions import PermissionDenied
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView

from users.services.permissions import check_user_is_verified

from .models import Review
from .serializers import ReviewReadSerializer, ReviewWriteSerializer


class AllReviews(APIView):
    """Provide GET and POST methods to retrieve a collection of reviews
    and create a new review instance."""

    permission_classes = [IsAuthenticatedOrReadOnly]

    def get(self, request):
        reviews = (
            Review.objects.select_related("author", "game").all().order_by("created_at")
        )

        paginator = PageNumberPagination()
        page = paginator.paginate_queryset(reviews, request)

        serializer = ReviewReadSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    def post(self, request):
        if not check_user_is_verified(request.user):
            raise PermissionDenied(
                detail="Only verified users can perform this action."
            )

        serializer = ReviewWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        review = serializer.save(author=request.user)
        return Response(
            ReviewReadSerializer(review).data, status=status.HTTP_201_CREATED
        )


class ReviewDetail(APIView):
    """Provide GET, PUT/PATCH and DELETE methods to retrieve,
    update, or delete a review instance."""

    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_object(self, review_id: int):
        try:
            return Review.objects.select_related("author", "game").get(pk=review_id)
        except Review.DoesNotExist:
            raise Http404

    def get(self, request, review_id: int):
        review = self.get_object(review_id)
        serializer = ReviewReadSerializer(review)
        return Response(serializer.data, status.HTTP_200_OK)

    def put(self, request, review_id: int):
        if not check_user_is_verified(request.user):
            raise PermissionDenied(
                detail="Only verified users can perform this action."
            )
        review = self.get_object(review_id)
        serializer = ReviewWriteSerializer(review, data=request.data)
        serializer.is_valid(raise_exception=True)
        updated_review = serializer.save()
        return Response(ReviewReadSerializer(updated_review).data, status.HTTP_200_OK)

    def patch(self, request, review_id: int):
        if not check_user_is_verified(request.user):
            raise PermissionDenied(
                detail="Only verified users can perform this action."
            )
        review = self.get_object(review_id)
        serializer = ReviewWriteSerializer(review, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated_review = serializer.save()
        return Response(ReviewReadSerializer(updated_review).data, status.HTTP_200_OK)

    def delete(self, request, review_id: int):
        if not check_user_is_verified(request.user):
            raise PermissionDenied(
                detail="Only verified users can perform this action."
            )

        review = self.get_object(review_id)
        if request.user.id != review.author.id:
            raise PermissionDenied(detail="Users can only delete their own reviews.")

        review.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class CurrentUserReviews(APIView):
    """Return all reviews created by current user."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        reviews = (
            Review.objects.select_related("author", "game")
            .filter(author=request.user)
            .order_by("created_at")
        )
        paginator = PageNumberPagination()
        page = paginator.paginate_queryset(reviews, request)
        serializer = ReviewReadSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)
