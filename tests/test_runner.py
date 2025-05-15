"""Tests for ADK Runner functions."""

from unittest.mock import MagicMock, patch

import pytest

from src.runner import run_agent, run_agent_streaming


@pytest.fixture
def mock_agent() -> MagicMock:
    """Return a mock ADK agent."""
    return MagicMock(name="mock_agent")


@pytest.fixture
def mock_session_service() -> MagicMock:
    """Return a mock session service."""
    return MagicMock(name="mock_session_service")


def _make_event(text: str | None = None) -> MagicMock:
    """Create a mock event with optional text content."""
    event = MagicMock()
    if text is not None:
        part = MagicMock()
        part.text = text
        event.content.parts = [part]
    else:
        event.content = None
    return event


class TestRunAgent:
    """Tests for run_agent function."""

    async def test_returns_concatenated_text(
        self, mock_agent: MagicMock, mock_session_service: MagicMock
    ) -> None:
        """run_agent returns concatenated text from multiple events."""

        async def mock_run_async(**kwargs):  # type: ignore[no-untyped-def]
            yield _make_event("Hello ")
            yield _make_event("World!")

        with patch("src.runner.Runner") as mock_runner_cls:
            mock_runner = MagicMock()
            mock_runner.run_async = mock_run_async
            mock_runner_cls.return_value = mock_runner

            result = await run_agent(
                agent=mock_agent,
                session_service=mock_session_service,
                user_message="Hi",
                app_name="test-app",
                user_id="test-user",
                session_id="test-session",
            )

            assert result == "Hello World!"

    async def test_returns_empty_string_for_no_content(
        self, mock_agent: MagicMock, mock_session_service: MagicMock
    ) -> None:
        """run_agent returns empty string when events have no content."""

        async def mock_run_async(**kwargs):  # type: ignore[no-untyped-def]
            yield _make_event(None)

        with patch("src.runner.Runner") as mock_runner_cls:
            mock_runner = MagicMock()
            mock_runner.run_async = mock_run_async
            mock_runner_cls.return_value = mock_runner

            result = await run_agent(
                agent=mock_agent,
                session_service=mock_session_service,
                user_message="Hi",
                app_name="test-app",
                user_id="test-user",
                session_id="test-session",
            )

            assert result == ""

    async def test_returns_empty_string_for_no_events(
        self, mock_agent: MagicMock, mock_session_service: MagicMock
    ) -> None:
        """run_agent returns empty string when no events are yielded."""

        async def mock_run_async(**kwargs):  # type: ignore[no-untyped-def]
            return
            yield  # type: ignore[misc]  # make this an async generator

        with patch("src.runner.Runner") as mock_runner_cls:
            mock_runner = MagicMock()
            mock_runner.run_async = mock_run_async
            mock_runner_cls.return_value = mock_runner

            result = await run_agent(
                agent=mock_agent,
                session_service=mock_session_service,
                user_message="Hi",
                app_name="test-app",
                user_id="test-user",
                session_id="test-session",
            )

            assert result == ""

    async def test_skips_events_with_no_text_parts(
        self, mock_agent: MagicMock, mock_session_service: MagicMock
    ) -> None:
        """run_agent skips event parts that have no text."""
        event = MagicMock()
        part = MagicMock()
        part.text = None
        event.content.parts = [part]

        async def mock_run_async(**kwargs):  # type: ignore[no-untyped-def]
            yield event

        with patch("src.runner.Runner") as mock_runner_cls:
            mock_runner = MagicMock()
            mock_runner.run_async = mock_run_async
            mock_runner_cls.return_value = mock_runner

            result = await run_agent(
                agent=mock_agent,
                session_service=mock_session_service,
                user_message="Hi",
                app_name="test-app",
                user_id="test-user",
                session_id="test-session",
            )

            assert result == ""

    async def test_multiple_events_with_multiple_parts(
        self, mock_agent: MagicMock, mock_session_service: MagicMock
    ) -> None:
        """run_agent handles events with multiple text parts."""
        event = MagicMock()
        part1 = MagicMock()
        part1.text = "A"
        part2 = MagicMock()
        part2.text = "B"
        event.content.parts = [part1, part2]

        async def mock_run_async(**kwargs):  # type: ignore[no-untyped-def]
            yield event
            yield _make_event("C")

        with patch("src.runner.Runner") as mock_runner_cls:
            mock_runner = MagicMock()
            mock_runner.run_async = mock_run_async
            mock_runner_cls.return_value = mock_runner

            result = await run_agent(
                agent=mock_agent,
                session_service=mock_session_service,
                user_message="Hi",
                app_name="test-app",
                user_id="test-user",
                session_id="test-session",
            )

            assert result == "ABC"


class TestRunAgentStreaming:
    """Tests for run_agent_streaming function."""

    async def test_yields_text_chunks(
        self, mock_agent: MagicMock, mock_session_service: MagicMock
    ) -> None:
        """run_agent_streaming yields text chunks from events."""

        async def mock_run_async(**kwargs):  # type: ignore[no-untyped-def]
            yield _make_event("Hello ")
            yield _make_event("World!")

        with patch("src.runner.Runner") as mock_runner_cls:
            mock_runner = MagicMock()
            mock_runner.run_async = mock_run_async
            mock_runner_cls.return_value = mock_runner

            chunks = []
            async for chunk in run_agent_streaming(
                agent=mock_agent,
                session_service=mock_session_service,
                user_message="Hi",
                app_name="test-app",
                user_id="test-user",
                session_id="test-session",
            ):
                chunks.append(chunk)

            assert chunks == ["Hello ", "World!"]

    async def test_yields_nothing_for_empty_response(
        self, mock_agent: MagicMock, mock_session_service: MagicMock
    ) -> None:
        """run_agent_streaming yields nothing when events have no content."""

        async def mock_run_async(**kwargs):  # type: ignore[no-untyped-def]
            yield _make_event(None)

        with patch("src.runner.Runner") as mock_runner_cls:
            mock_runner = MagicMock()
            mock_runner.run_async = mock_run_async
            mock_runner_cls.return_value = mock_runner

            chunks = []
            async for chunk in run_agent_streaming(
                agent=mock_agent,
                session_service=mock_session_service,
                user_message="Hi",
                app_name="test-app",
                user_id="test-user",
                session_id="test-session",
            ):
                chunks.append(chunk)

            assert chunks == []

    async def test_yields_nothing_for_no_events(
        self, mock_agent: MagicMock, mock_session_service: MagicMock
    ) -> None:
        """run_agent_streaming yields nothing when no events are produced."""

        async def mock_run_async(**kwargs):  # type: ignore[no-untyped-def]
            return
            yield  # type: ignore[misc]  # make this an async generator

        with patch("src.runner.Runner") as mock_runner_cls:
            mock_runner = MagicMock()
            mock_runner.run_async = mock_run_async
            mock_runner_cls.return_value = mock_runner

            chunks = []
            async for chunk in run_agent_streaming(
                agent=mock_agent,
                session_service=mock_session_service,
                user_message="Hi",
                app_name="test-app",
                user_id="test-user",
                session_id="test-session",
            ):
                chunks.append(chunk)

            assert chunks == []

    async def test_skips_parts_with_no_text(
        self, mock_agent: MagicMock, mock_session_service: MagicMock
    ) -> None:
        """run_agent_streaming skips parts where text is None."""
        event = MagicMock()
        part = MagicMock()
        part.text = None
        event.content.parts = [part]

        async def mock_run_async(**kwargs):  # type: ignore[no-untyped-def]
            yield event

        with patch("src.runner.Runner") as mock_runner_cls:
            mock_runner = MagicMock()
            mock_runner.run_async = mock_run_async
            mock_runner_cls.return_value = mock_runner

            chunks = []
            async for chunk in run_agent_streaming(
                agent=mock_agent,
                session_service=mock_session_service,
                user_message="Hi",
                app_name="test-app",
                user_id="test-user",
                session_id="test-session",
            ):
                chunks.append(chunk)

            assert chunks == []

    async def test_multiple_events_with_multiple_parts(
        self, mock_agent: MagicMock, mock_session_service: MagicMock
    ) -> None:
        """run_agent_streaming yields from multiple parts within events."""
        event = MagicMock()
        part1 = MagicMock()
        part1.text = "A"
        part2 = MagicMock()
        part2.text = "B"
        event.content.parts = [part1, part2]

        async def mock_run_async(**kwargs):  # type: ignore[no-untyped-def]
            yield event
            yield _make_event("C")

        with patch("src.runner.Runner") as mock_runner_cls:
            mock_runner = MagicMock()
            mock_runner.run_async = mock_run_async
            mock_runner_cls.return_value = mock_runner

            chunks = []
            async for chunk in run_agent_streaming(
                agent=mock_agent,
                session_service=mock_session_service,
                user_message="Hi",
                app_name="test-app",
                user_id="test-user",
                session_id="test-session",
            ):
                chunks.append(chunk)

            assert chunks == ["A", "B", "C"]
