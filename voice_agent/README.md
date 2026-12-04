# Care Plus LiveKit Voice Worker

This directory provides the cascaded voice pipeline connecting LiveKit audio rooms directly to the same database-backed `AgentService` / `CarePlusAgent` used by text chat.

## Required External Provisioning

1. Install optional LiveKit worker packages:
   ```bash
   pip install livekit-agents livekit-plugins-openai livekit-plugins-silero
   ```
2. Set real server-side credentials in `.env`:
   - `LIVEKIT_URL`
   - `LIVEKIT_API_KEY`
   - `LIVEKIT_API_SECRET`
   - `OPENAI_API_KEY`
3. Start the worker alongside the FastAPI backend:
   ```bash
   python -m voice_agent.worker start
   ```

When these credentials are not configured, `/api/v1/voice/status` reports `browser_fallback` and the Care Plus frontend automatically uses browser-native voice (where supported) and unified text chat sharing the same session context.
