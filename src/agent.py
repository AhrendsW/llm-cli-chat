"""ADK Agent creation and configuration."""

from google.adk.agents import Agent

from src.tools import calculator, get_datetime

DEFAULT_INSTRUCTION = (
    "You are a helpful AI assistant. You can answer questions, help with tasks, "
    "provide the current date/time, and perform calculations. "
    "Be concise and helpful in your responses."
)


def create_agent(
    model: str = "gemini-2.0-flash",
    name: str = "chat_agent",
    instruction: str = DEFAULT_INSTRUCTION,
) -> Agent:
    """Create and configure an ADK Agent with tools.

    Args:
        model: The model identifier to use.
        name: Name for the agent.
        instruction: System instruction for the agent.

    Returns:
        Configured ADK Agent instance.
    """
    return Agent(
        name=name,
        model=model,
        instruction=instruction,
        tools=[get_datetime, calculator],
    )
