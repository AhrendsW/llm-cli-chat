"""ADK Runner for executing agent interactions."""

from collections.abc import AsyncGenerator

from google.adk.agents import Agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types


async def run_agent(
    agent: Agent,
    session_service: InMemorySessionService,
    user_message: str,
    app_name: str,
    user_id: str,
    session_id: str,
) -> str:
    """Run the agent with a user message and return the full response.

    Args:
        agent: The ADK agent to run.
        session_service: Session service for conversation state.
        user_message: The user's input message.
        app_name: Application name.
        user_id: User identifier.
        session_id: Session identifier.

    Returns:
        The agent's complete response text.
    """
    runner = Runner(
        agent=agent,
        app_name=app_name,
        session_service=session_service,
    )

    content = types.Content(
        role="user",
        parts=[types.Part.from_text(text=user_message)],
    )

    response_parts: list[str] = []

    async for event in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=content,
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    response_parts.append(part.text)

    return "".join(response_parts)


async def run_agent_streaming(
    agent: Agent,
    session_service: InMemorySessionService,
    user_message: str,
    app_name: str,
    user_id: str,
    session_id: str,
) -> AsyncGenerator[str, None]:
    """Run the agent with streaming, yielding text chunks.

    Args:
        agent: The ADK agent to run.
        session_service: Session service for conversation state.
        user_message: The user's input message.
        app_name: Application name.
        user_id: User identifier.
        session_id: Session identifier.

    Yields:
        Text chunks from the agent's response.
    """
    runner = Runner(
        agent=agent,
        app_name=app_name,
        session_service=session_service,
    )

    content = types.Content(
        role="user",
        parts=[types.Part.from_text(text=user_message)],
    )

    async for event in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=content,
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    yield part.text
