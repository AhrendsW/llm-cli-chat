"""Tests for ADK tools."""

from datetime import datetime

from src.tools import calculator, get_datetime


class TestGetDatetime:
    """Tests for get_datetime tool."""

    def test_returns_dict_with_expected_keys(self) -> None:
        """Test that get_datetime returns expected keys."""
        result = get_datetime()
        assert "date" in result
        assert "time" in result
        assert "timezone" in result
        assert "iso" in result
        assert result["timezone"] == "UTC"

    def test_date_format_yyyy_mm_dd(self) -> None:
        """Test date format is YYYY-MM-DD."""
        result = get_datetime()
        parts = result["date"].split("-")
        assert len(parts) == 3
        assert len(parts[0]) == 4

    def test_iso_format_is_valid(self) -> None:
        """Test that the ISO field is a valid ISO 8601 datetime."""
        result = get_datetime()
        # This will raise if not valid ISO format
        parsed = datetime.fromisoformat(result["iso"])
        assert parsed is not None

    def test_time_format_hh_mm_ss(self) -> None:
        """Test time format is HH:MM:SS."""
        result = get_datetime()
        parts = result["time"].split(":")
        assert len(parts) == 3
        assert all(len(p) == 2 for p in parts)


class TestCalculator:
    """Tests for calculator tool."""

    def test_addition(self) -> None:
        """Test basic addition."""
        result = calculator("2 + 3")
        assert result["result"] == 5.0

    def test_complex_expression(self) -> None:
        """Test complex expression."""
        result = calculator("(10 + 5) * 2 / 3")
        assert result["result"] == 10.0

    def test_division(self) -> None:
        """Test division."""
        result = calculator("10 / 4")
        assert result["result"] == 2.5

    def test_invalid_chars(self) -> None:
        """Test that invalid characters are rejected."""
        result = calculator("import os")
        assert "error" in result

    def test_division_by_zero(self) -> None:
        """Test division by zero handling."""
        result = calculator("1 / 0")
        assert "error" in result

    def test_nested_parentheses(self) -> None:
        """Test calculator with deeply nested parentheses."""
        result = calculator("((2 + 3) * (4 - 1)) / 5")
        assert result["result"] == 3.0

    def test_double_nested_parentheses(self) -> None:
        """Test calculator with double nesting."""
        result = calculator("(((1 + 2) * 3) + 4) * 2")
        assert result["result"] == 26.0

    def test_floating_point_arithmetic(self) -> None:
        """Test calculator with floating point numbers."""
        result = calculator("0.1 + 0.2")
        assert isinstance(result["result"], float)
        assert abs(result["result"] - 0.3) < 1e-9

    def test_floating_point_multiplication(self) -> None:
        """Test floating point multiplication."""
        result = calculator("3.14 * 2.0")
        assert abs(result["result"] - 6.28) < 1e-9

    def test_subtraction(self) -> None:
        """Test subtraction."""
        result = calculator("100 - 42")
        assert result["result"] == 58.0

    def test_expression_with_spaces(self) -> None:
        """Test expression with extra spaces."""
        result = calculator("  2  +  3  ")
        assert result["result"] == 5.0

    def test_single_number(self) -> None:
        """Test with a single number."""
        result = calculator("42")
        assert result["result"] == 42.0

    def test_negative_result(self) -> None:
        """Test expression resulting in negative number."""
        result = calculator("3 - 10")
        assert result["result"] == -7.0
