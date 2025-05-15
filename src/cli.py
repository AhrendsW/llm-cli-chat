"""CLI interface for LLM Chat using Typer and Rich."""

import asyncio

import typer
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

from src.agent import create_agent
from src.config import get_settings
from src.runner import run_agent, run_agent_streaming
from src.session import create_session_service, get_or_create_session

app = typer.Typer(
    name="llm-chat",
    help="CLI chat application with streaming and multi-model support via Google ADK.",
)
console = Console()


@app.command()
def chat(
    model: str = typer.Option(None, "--model", "-m", help="Model to use for chat."),
    stream: bool = typer.Option(True, "--stream/--no-stream", help="Enable streaming output."),
    session_id: str = typer.Option(None, "--session", "-s", help="Resume a session by ID."),
) -> None:
    """Start an interactive chat session."""
    asyncio.run(_chat_loop(model=model, stream=stream, session_id=session_id))


async def _chat_loop(
    model: str | None = None,
    stream: bool = True,
    session_id: str | None = None,
) -> None:
    """Main chat loop."""
    settings = get_settings()
    model_name = model or settings.default_model

    agent = create_agent(model=model_name)
    session_service = create_session_service(settings)
    session = await get_or_create_session(
        session_service=session_service,
        app_name=settings.app_name,
        user_id=settings.user_id,
        session_id=session_id,
    )

    console.print(
        Panel(
            f"[bold green]LLM CLI Chat[/bold green]\n"
            f"Model: [cyan]{model_name}[/cyan] | "
            f"Session: [yellow]{session.id}[/yellow]\n"
            f"Type [bold red]quit[/bold red] or [bold red]exit[/bold red] to end.",
            title="Welcome",
        )
    )

    while True:
        try:
            user_input = console.input("[bold blue]You:[/bold blue] ")
        except (EOFError, KeyboardInterrupt):
            console.print("\n[dim]Goodbye![/dim]")
            break

        if user_input.strip().lower() in ("quit", "exit", "q"):
            console.print("[dim]Goodbye![/dim]")
            break

        if not user_input.strip():
            continue

        console.print("[bold green]Assistant:[/bold green] ", end="")

        if stream:
            full_response = ""
            async for chunk in run_agent_streaming(
                agent=agent,
                session_service=session_service,
                user_message=user_input,
                app_name=settings.app_name,
                user_id=settings.user_id,
                session_id=session.id,
            ):
                console.print(chunk, end="")
                full_response += chunk
            console.print()
        else:
            response = await run_agent(
                agent=agent,
                session_service=session_service,
                user_message=user_input,
                app_name=settings.app_name,
                user_id=settings.user_id,
                session_id=session.id,
            )
            console.print(Markdown(response))


@app.command()
def history(
    session_id: str = typer.Argument(..., help="Session ID to view history for."),
) -> None:
    """View chat history for a session."""
    asyncio.run(_show_history(session_id))


async def _show_history(session_id: str) -> None:
    """Display session history."""
    settings = get_settings()
    session_service = create_session_service(settings)

    session = await session_service.get_session(
        app_name=settings.app_name,
        user_id=settings.user_id,
        session_id=session_id,
    )

    if not session:
        console.print(f"[red]Session '{session_id}' not found.[/red]")
        raise typer.Exit(code=1)

    console.print(Panel(f"[bold]Session History[/bold]: {session_id}", title="History"))

    for event in session.events:
        if event.content and event.content.parts:
            role = event.content.role or "unknown"
            color = "blue" if role == "user" else "green"
            text = "".join(p.text for p in event.content.parts if p.text)
            if text:
                console.print(f"[bold {color}]{role.title()}:[/bold {color}] {text}")


@app.command()
def config() -> None:
    """Show current configuration."""
    settings = get_settings()
    console.print(Panel("[bold]Current Configuration[/bold]", title="Config"))
    console.print(f"  Default Model:    [cyan]{settings.default_model}[/cyan]")
    console.print(f"  Session Backend:  [cyan]{settings.session_backend}[/cyan]")
    console.print(f"  SQLite DB Path:   [cyan]{settings.sqlite_db_path}[/cyan]")
    console.print(f"  App Name:         [cyan]{settings.app_name}[/cyan]")
    api_key_display = (
        "****" + settings.google_api_key[-4:] if settings.google_api_key else "NOT SET"
    )
    console.print(f"  Google API Key:   [cyan]{api_key_display}[/cyan]")


def main() -> None:
    """Entry point for the CLI."""
    app()


if __name__ == "__main__":
    main()
