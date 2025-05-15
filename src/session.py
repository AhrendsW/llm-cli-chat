"""Session management for chat history."""

from google.adk.sessions import InMemorySessionService, Session

from src.config import Settings


def create_session_service(settings: Settings) -> InMemorySessionService:
    """Create a session service based on configuration.

    Args:
        settings: Application settings.

    Returns:
        A session service instance.
    """
    return InMemorySessionService()


async def get_or_create_session(
    session_service: InMemorySessionService,
    app_name: str,
    user_id: str,
    session_id: str | None = None,
) -> Session:
    """Get an existing session or create a new one.

    Args:
        session_service: The session service to use.
        app_name: Application name for the session.
        user_id: User identifier.
        session_id: Optional existing session ID.

    Returns:
        A session object.
    """
    if session_id:
        session = await session_service.get_session(
            app_name=app_name, user_id=user_id, session_id=session_id
        )
        if session:
            return session

    session = await session_service.create_session(
        app_name=app_name,
        user_id=user_id,
    )
    return session
