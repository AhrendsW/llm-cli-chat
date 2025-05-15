"""Tests for agent creation."""

from google.adk.agents import Agent

from src.agent import DEFAULT_INSTRUCTION, create_agent


def test_create_agent_defaults() -> None:
    """Test agent creation with default parameters."""
    agent = create_agent()
    assert isinstance(agent, Agent)
    assert agent.name == "chat_agent"
    assert agent.model == "gemini-2.0-flash"
    assert agent.instruction == DEFAULT_INSTRUCTION


def test_create_agent_custom_params() -> None:
    """Test agent creation with custom parameters."""
    agent = create_agent(
        model="gemini-1.5-pro",
        name="custom_agent",
        instruction="Be brief.",
    )
    assert agent.name == "custom_agent"
    assert agent.model == "gemini-1.5-pro"
    assert agent.instruction == "Be brief."


def test_agent_has_tools() -> None:
    """Test that agent is configured with the expected tools."""
    agent = create_agent()
    assert agent.tools is not None
    assert len(agent.tools) == 2
