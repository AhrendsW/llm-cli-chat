"""Tests for session management."""

import pytest

from src.config import Settings
from src.session import create_session_service, get_or_create_session


@pytest.fixture
def session_settings() -> Settings:
    """Return settings for session tests."""
    return Settings(
        google_api_key="test-key",
        session_backend="memory",
        app_name="test-app",
        user_id="test-user",
    )


def test_create_session_service_memory(session_settings: Settings) -> None:
    """Test creating an in-memory session service."""
    service = create_session_service(session_settings)
    assert service is not None


@pytest.mark.asyncio
async def test_get_or_create_session_new(session_settings: Settings) -> None:
    """Test creating a new session."""
    service = create_session_service(session_settings)
    session = await get_or_create_session(
        session_service=service,
        app_name="test-app",
        user_id="test-user",
    )
    assert session is not None
    assert session.id is not None


@pytest.mark.asyncio
async def test_get_or_create_session_existing(session_settings: Settings) -> None:
    """Test retrieving an existing session."""
    service = create_session_service(session_settings)
    session1 = await get_or_create_session(
        session_service=service,
        app_name="test-app",
        user_id="test-user",
    )
    session2 = await get_or_create_session(
        session_service=service,
        app_name="test-app",
        user_id="test-user",
        session_id=session1.id,
    )
    assert session1.id == session2.id


@pytest.mark.asyncio
async def test_get_or_create_session_invalid_id(session_settings: Settings) -> None:
    """Test that an invalid session ID creates a new session."""
    service = create_session_service(session_settings)
    session = await get_or_create_session(
        session_service=service,
        app_name="test-app",
        user_id="test-user",
        session_id="nonexistent-id",
    )
    assert session is not None
    assert session.id != "nonexistent-id"
