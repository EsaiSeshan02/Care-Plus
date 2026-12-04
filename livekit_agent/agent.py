"""LiveKit AgentServer entrypoint for the VoxMate AI voice receptionist."""

from __future__ import annotations

import logging
from pathlib import Path

from dotenv import load_dotenv
from livekit.agents import AgentServer, JobContext, cli

from .adapters.careplus_adapter import CarePlusVoiceAdapter
from .config import ConfigurationError, LiveKitAgentConfig
from .session import CarePlusVoiceAgent, build_room_options, build_voice_session

logger = logging.getLogger(__name__)

_ROOT_DIR = Path(__file__).resolve().parent.parent


def load_environment() -> None:
    """Load environment variables from root .env and backend/.env if present."""
    load_dotenv(_ROOT_DIR / ".env", override=False)
    load_dotenv(_ROOT_DIR / "backend" / ".env", override=False)


load_environment()
server = AgentServer()


def create_adapter(config: LiveKitAgentConfig) -> CarePlusVoiceAdapter:
    """Build a CarePlusVoiceAdapter with default scheduling metadata from config."""
    default_metadata: dict[str, str] = {
        "timezone_offset": config.default_timezone_offset,
    }
    if config.default_service_id:
        default_metadata["service_id"] = config.default_service_id
    return CarePlusVoiceAdapter(default_metadata=default_metadata)


@server.rtc_session()
async def entrypoint(ctx: JobContext) -> None:
    """Handle an incoming LiveKit room session for a CarePlus Clinic caller."""
    try:
        config = LiveKitAgentConfig.from_env()
    except ConfigurationError as exc:
        logger.error("LiveKit agent configuration error: %s", exc)
        raise

    adapter = create_adapter(config)
    session = build_voice_session(config)

    async def _on_shutdown(reason: str = "") -> None:
        logger.info(
            "Closing VoxMate voice session (room=%s, reason=%s)",
            ctx.room.name,
            reason or "shutdown",
        )
        await session.aclose()

    ctx.add_shutdown_callback(_on_shutdown)

    await ctx.connect()
    participant = await ctx.wait_for_participant()
    session_id = f"{ctx.room.name}:{participant.identity}"

    logger.info(
        "Starting VoxMate voice session (room=%s, participant=%s)",
        ctx.room.name,
        participant.identity,
    )

    @ctx.room.on("disconnected")
    def _on_room_disconnected(reason: object = None) -> None:
        logger.info(
            "LiveKit room disconnected (room=%s, reason=%s)",
            ctx.room.name,
            reason or "unknown",
        )

    agent = CarePlusVoiceAgent(
        session_id=session_id,
        adapter=adapter,
    )
    await session.start(
        agent=agent,
        room=ctx.room,
        room_options=build_room_options(),
    )


if __name__ == "__main__":
    cli.run_app(server)
