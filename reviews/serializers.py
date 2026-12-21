from rest_framework import serializers

from .models import Review


class ReviewReadSerializer(serializers.ModelSerializer):
    """Provide all review data required for client display in read-only mode."""

    author_name = serializers.CharField(
        source="author.username",
        read_only=True,
    )
    game_title = serializers.CharField(
        source="game.title",
        read_only=True,
    )

    class Meta:
        model = Review
        fields = [
            "id",
            "title",
            "author_id",
            "author_name",
            "game_id",
            "game_title",
            "content",
            "created_at",
        ]
        read_only_fields = fields


class ReviewWriteSerializer(serializers.ModelSerializer):
    """Deserialize and validate the required JSON fields
    to create a new review instance."""

    class Meta:
        model = Review
        fields = ["title", "game", "content"]
