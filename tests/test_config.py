"""Tests for application configuration."""

from unittest.mock import patch

from src.config import Settings, get_settings


class TestSettings:
    """Tests for the Settings class."""

    @patch.dict("os.environ", {}, clear=True)
    def test_default_settings(self) -> None:
        """Test that Settings has sensible defaults when no env is set."""
        settings = Settings(_env_file=None)  # type: ignore[call-arg]
        assert settings.default_model == "gemini-2.0-flash"
        assert settings.session_backend == "memory"
        assert settings.sqlite_db_path == "./chat_history.db"
        assert settings.app_name == "llm-cli-chat"
        assert settings.user_id == "default-user"
        assert settings.google_api_key == ""

    def test_settings_with_custom_values(self) -> None:
        """Test Settings with custom values override defaults."""
        settings = Settings(
            google_api_key="my-key-abc123",
            default_model="gemini-1.5-pro",
            session_backend="sqlite",
            sqlite_db_path="/tmp/test.db",
            app_name="custom-app",
            user_id="custom-user",
        )
        assert settings.google_api_key == "my-key-abc123"
        assert settings.default_model == "gemini-1.5-pro"
        assert settings.session_backend == "sqlite"
        assert settings.sqlite_db_path == "/tmp/test.db"
        assert settings.app_name == "custom-app"
        assert settings.user_id == "custom-user"

    def test_settings_ignores_extra_fields(self) -> None:
        """Test that extra fields are silently ignored (extra='ignore')."""
        settings = Settings(unknown_field="value")  # type: ignore[call-arg]
        assert not hasattr(settings, "unknown_field")


class TestGetSettings:
    """Tests for the get_settings function."""

    def test_returns_settings_instance(self) -> None:
        """Test that get_settings returns a Settings instance."""
        settings = get_settings()
        assert isinstance(settings, Settings)

    def test_returns_valid_defaults(self) -> None:
        """Test that get_settings returns settings with expected field names."""
        settings = get_settings()
        # These fields should exist regardless of env overrides
        assert hasattr(settings, "default_model")
        assert hasattr(settings, "app_name")
        assert hasattr(settings, "session_backend")
        assert isinstance(settings.default_model, str)
        assert len(settings.default_model) > 0
