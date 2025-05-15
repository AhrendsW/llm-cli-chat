"""E2E test: llm-cli-chat via LiteLLM/OpenRouter."""

import asyncio
import os

# Load .env into process environment so litellm can find OPENROUTER_API_KEY
from pathlib import Path

env_path = Path(__file__).parent / ".env"
if env_path.exists():
    for line in env_path.read_text().strip().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, _, value = line.partition("=")
            os.environ.setdefault(key.strip(), value.strip())

# Register openrouter provider with ADK's LiteLlm
from google.adk.models import LLMRegistry
from google.adk.models.lite_llm import LiteLlm

LLMRegistry._register(r"openrouter/.*", LiteLlm)

from src.agent import create_agent
from src.config import get_settings
from src.runner import run_agent
from src.session import create_session_service, get_or_create_session


async def test():
    settings = get_settings()
    print(f"Model: {settings.default_model}")
    print(f"OPENROUTER_API_KEY set: {'OPENROUTER_API_KEY' in os.environ}")
    agent = create_agent(model=settings.default_model)
    session_service = create_session_service(settings)
    session = await get_or_create_session(session_service, settings.app_name, settings.user_id)
    response = await run_agent(
        agent,
        session_service,
        "Say hello in one word",
        settings.app_name,
        settings.user_id,
        session.id,
    )
    print(f"Response: {response}")
    assert response and len(response.strip()) > 0, "Empty response!"
    print("PASS")


asyncio.run(test())
