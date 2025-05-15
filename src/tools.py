"""ADK tools for the chat agent."""

from datetime import UTC, datetime


def get_datetime() -> dict[str, str]:
    """Get the current date and time in UTC.

    Returns:
        Dictionary with current date, time, and timezone information.
    """
    now = datetime.now(UTC)
    return {
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%H:%M:%S"),
        "timezone": "UTC",
        "iso": now.isoformat(),
    }


def calculator(expression: str) -> dict[str, str | float]:
    """Evaluate a mathematical expression safely.

    Args:
        expression: A mathematical expression to evaluate (e.g., '2 + 3 * 4').

    Returns:
        Dictionary with the expression and its result.
    """
    allowed_chars = set("0123456789+-*/.() ")
    if not all(c in allowed_chars for c in expression):
        return {"expression": expression, "error": "Invalid characters in expression"}

    try:
        result = eval(expression, {"__builtins__": {}}, {})  # noqa: S307
        return {"expression": expression, "result": float(result)}
    except (SyntaxError, ZeroDivisionError, TypeError, NameError) as e:
        return {"expression": expression, "error": str(e)}
