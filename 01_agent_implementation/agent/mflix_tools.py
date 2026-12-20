from langchain.tools import ToolRuntime, tool

from models.session_entities import UserSessionContext
from providers.mongo_handler import mongo_handler

@tool
async def get_movies_about(
    plaintext_topic_description: str,
    runtime: ToolRuntime[UserSessionContext],
):
    """Uses semantic search to find the movies in the catalog about the requested topic.

    Results are already limited to movies that include at least one of the current session's preferred genres.

    Args:
        plaintext_topic_description: A plaintext description of the movie plot, or the subject the user is interested about.
    """
    return await mongo_handler.get_movies_about(
        plaintext_topic_description,
        runtime.context.preferred_genres,
    )
