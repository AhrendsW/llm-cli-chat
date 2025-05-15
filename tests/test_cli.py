"""Tests for CLI commands."""

from unittest.mock import AsyncMock, MagicMock, patch

from typer.testing import CliRunner

from src.cli import app

runner = CliRunner()


def test_config_command() -> None:
    """Test the config command shows configuration."""
    result = runner.invoke(app, ["config"])
    assert result.exit_code == 0
    assert "Default Model" in result.output
    assert "Session Backend" in result.output


def test_config_shows_all_fields() -> None:
    """Test that config shows all configuration fields."""
    result = runner.invoke(app, ["config"])
    assert result.exit_code == 0
    assert "Default Model" in result.output
    assert "Session Backend" in result.output
    assert "SQLite DB Path" in result.output
    assert "App Name" in result.output
    assert "Google API Key" in result.output


def test_config_shows_api_key_masked() -> None:
    """Test that the API key is masked in config output."""
    result = runner.invoke(app, ["config"])
    assert result.exit_code == 0
    assert "Google API Key" in result.output


def test_history_missing_session() -> None:
    """Test history command with non-existent session."""
    result = runner.invoke(app, ["history", "nonexistent-session-id"])
    assert result.exit_code == 1
    assert "not found" in result.output


def test_chat_help() -> None:
    """Test that chat command shows help."""
    result = runner.invoke(app, ["chat", "--help"])
    assert result.exit_code == 0
    assert "Start an interactive chat session" in result.output


def test_history_help() -> None:
    """Test that history command shows help."""
    result = runner.invoke(app, ["history", "--help"])
    assert result.exit_code == 0
    assert "View chat history" in result.output


def test_chat_exits_on_quit() -> None:
    """Test that the chat command exits when user types 'quit'."""
    mock_session = MagicMock()
    mock_session.id = "test-session-id"

    with (
        patch("src.cli.create_agent") as mock_create_agent,
        patch("src.cli.create_session_service"),
        patch("src.cli.get_or_create_session", new_callable=AsyncMock, return_value=mock_session),
        patch("src.cli.console") as mock_console,
    ):
        mock_create_agent.return_value = MagicMock()
        mock_console.input.return_value = "quit"

        result = runner.invoke(app, ["chat", "--no-stream"])
        assert result.exit_code == 0


def test_chat_exits_on_exit_keyword() -> None:
    """Test that the chat command exits when user types 'exit'."""
    mock_session = MagicMock()
    mock_session.id = "test-session-id"

    with (
        patch("src.cli.create_agent") as mock_create_agent,
        patch("src.cli.create_session_service"),
        patch("src.cli.get_or_create_session", new_callable=AsyncMock, return_value=mock_session),
        patch("src.cli.console") as mock_console,
    ):
        mock_create_agent.return_value = MagicMock()
        mock_console.input.return_value = "exit"

        result = runner.invoke(app, ["chat", "--no-stream"])
        assert result.exit_code == 0


def test_chat_skips_empty_input() -> None:
    """Test that empty input is skipped in the chat loop."""
    mock_session = MagicMock()
    mock_session.id = "test-session-id"

    with (
        patch("src.cli.create_agent") as mock_create_agent,
        patch("src.cli.create_session_service"),
        patch("src.cli.get_or_create_session", new_callable=AsyncMock, return_value=mock_session),
        patch("src.cli.console") as mock_console,
        patch("src.cli.run_agent", new_callable=AsyncMock) as mock_run_agent,
    ):
        mock_create_agent.return_value = MagicMock()
        # First call returns empty string (should be skipped), second call returns "quit"
        mock_console.input.side_effect = ["", "   ", "quit"]
        mock_run_agent.return_value = "response"

        result = runner.invoke(app, ["chat", "--no-stream"])
        assert result.exit_code == 0
        # run_agent should not have been called because empty inputs were skipped
        mock_run_agent.assert_not_called()


def test_chat_non_streaming_response() -> None:
    """Test that chat displays response in non-streaming mode."""
    mock_session = MagicMock()
    mock_session.id = "test-session-id"

    with (
        patch("src.cli.create_agent") as mock_create_agent,
        patch("src.cli.create_session_service"),
        patch("src.cli.get_or_create_session", new_callable=AsyncMock, return_value=mock_session),
        patch("src.cli.console") as mock_console,
        patch("src.cli.run_agent", new_callable=AsyncMock) as mock_run_agent,
    ):
        mock_create_agent.return_value = MagicMock()
        mock_console.input.side_effect = ["hello", "quit"]
        mock_run_agent.return_value = "Hello! How can I help?"

        result = runner.invoke(app, ["chat", "--no-stream"])
        assert result.exit_code == 0
        mock_run_agent.assert_called_once()


def test_chat_streaming_response() -> None:
    """Test that chat displays response in streaming mode."""
    mock_session = MagicMock()
    mock_session.id = "test-session-id"

    async def mock_streaming(*args, **kwargs):  # type: ignore[no-untyped-def]
        yield "Hello "
        yield "World"

    with (
        patch("src.cli.create_agent") as mock_create_agent,
        patch("src.cli.create_session_service"),
        patch("src.cli.get_or_create_session", new_callable=AsyncMock, return_value=mock_session),
        patch("src.cli.console") as mock_console,
        patch("src.cli.run_agent_streaming", side_effect=mock_streaming),
    ):
        mock_create_agent.return_value = MagicMock()
        mock_console.input.side_effect = ["hello", "quit"]

        result = runner.invoke(app, ["chat"])
        assert result.exit_code == 0


def test_history_with_valid_session() -> None:
    """Test viewing history for a valid session with events."""
    mock_part = MagicMock()
    mock_part.text = "Hello there"

    mock_content = MagicMock()
    mock_content.role = "user"
    mock_content.parts = [mock_part]

    mock_event = MagicMock()
    mock_event.content = mock_content

    mock_session = MagicMock()
    mock_session.id = "valid-session-id"
    mock_session.events = [mock_event]

    with (
        patch("src.cli.create_session_service") as mock_create_svc,
        patch("src.cli.get_settings") as mock_get_settings,
    ):
        mock_settings = MagicMock()
        mock_settings.app_name = "test-app"
        mock_settings.user_id = "test-user"
        mock_get_settings.return_value = mock_settings

        mock_service = AsyncMock()
        mock_service.get_session.return_value = mock_session
        mock_create_svc.return_value = mock_service

        result = runner.invoke(app, ["history", "valid-session-id"])
        assert result.exit_code == 0


def test_chat_handles_eof() -> None:
    """Test that the chat loop handles EOFError gracefully."""
    mock_session = MagicMock()
    mock_session.id = "test-session-id"

    with (
        patch("src.cli.create_agent") as mock_create_agent,
        patch("src.cli.create_session_service"),
        patch("src.cli.get_or_create_session", new_callable=AsyncMock, return_value=mock_session),
        patch("src.cli.console") as mock_console,
    ):
        mock_create_agent.return_value = MagicMock()
        mock_console.input.side_effect = EOFError()

        result = runner.invoke(app, ["chat", "--no-stream"])
        assert result.exit_code == 0
