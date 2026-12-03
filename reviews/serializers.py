from rest_framework import serializers

from .models import Review


class ReadReviewSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source="author.username", read_only=True)
    game = serializers.CharField(source="game.title", read_only=True)

    class Meta:
        model = Review
        fields = ["author", "title", "game", "content", "created_at"]
