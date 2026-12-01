from graphql import GraphQLError
from graphene import Boolean, Mutation, String

from flask_jwt_extended import get_jwt_identity
from src.services.user_service import UserService
from src.services.article_service import ArticleService
from src.services.youtube_video_service import YoutubeVideoService
from src.utils.graphql_errors import graphql_jwt_required


def _resolve_highlight(highlight_id):
    """Return a highlight and the canonical ID used for bookmarks."""
    video = YoutubeVideoService.get_video_by_id(highlight_id)
    if video:
        return video, str(video.id)

    article = ArticleService.get_article_by_id(highlight_id)
    if article:
        return article, str(article.id)

    return None, None


class AddBookmarkedHighlight(Mutation):
    class Arguments:
        highlight_id = String(
            required=True,
            description="ID of the highlight to bookmark.",
        )

    success = Boolean()

    @graphql_jwt_required()
    def mutate(self, info, highlight_id):
        user_id = get_jwt_identity()
        if not UserService.require_user(user_id):
            raise GraphQLError("User not found.")
        if not highlight_id.strip():
            raise GraphQLError("Highlight ID is required.")
        highlight_id = highlight_id.strip()
        _, canonical_id = _resolve_highlight(highlight_id)
        if canonical_id is None:
            raise GraphQLError("Highlight not found.")
        if not UserService.add_bookmarked_highlight(user_id, canonical_id):
            raise GraphQLError("Could not bookmark highlight.")
        return AddBookmarkedHighlight(success=True)


class RemoveBookmarkedHighlight(Mutation):
    class Arguments:
        highlight_id = String(
            required=True,
            description="ID of the highlight to remove from bookmarks.",
        )

    success = Boolean()

    @graphql_jwt_required()
    def mutate(self, info, highlight_id):
        user_id = get_jwt_identity()
        if not UserService.require_user(user_id):
            raise GraphQLError("User not found.")
        if not highlight_id.strip():
            raise GraphQLError("Highlight ID is required.")
        highlight_id = highlight_id.strip()
        _, canonical_id = _resolve_highlight(highlight_id)
        bookmark_id = canonical_id or highlight_id
        if not UserService.remove_bookmarked_highlight(user_id, bookmark_id):
            raise GraphQLError("Could not remove highlight bookmark.")
        return RemoveBookmarkedHighlight(success=True)
