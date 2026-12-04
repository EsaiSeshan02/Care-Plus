# VoxMate AI LiveKit Agent Worker

Real-time voice agent worker for **CarePlus Clinic**, connecting LiveKit rooms to the existing `CarePlusAgent` and `AgentService` appointment/database layer.

## Installation

From the repository root:

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
.\.venv\Scripts\python.exe -m pip install -r livekit_agent\requirements.txt
```

## Environment Configuration

Copy `.env.example` to `.env` (or `backend/.env`) and populate your credentials. Never commit `.env` files.

Required variables:
- `LIVEKIT_URL`
- `LIVEKIT_API_KEY`
- `LIVEKIT_API_SECRET`
- `LIVEKIT_TOKEN_TTL_SECONDS` (default `900`, clamped to `60..3600`)
- `DEEPGRAM_API_KEY`
- `LLM_API_KEY`
- `LLM_MODEL`
- `CARTESIA_API_KEY`
- `DATABASE_URL`
- `CARE_PLUS_API_KEY` (required when `CARE_PLUS_ENV=production`)

Frontend ([frontend/.env.example](frontend/.env.example)):
- `VITE_LIVEKIT_TOKEN_ENDPOINT=/api/v1/livekit/token`
- `VITE_LIVEKIT_URL=wss://voxmate-ai-gpkp67bq.livekit.cloud`

## How Token Authentication & Connection Work

1. The browser calls `POST /api/v1/livekit/token` on the FastAPI backend (proxied from `/api` by Vite in local development).
2. FastAPI validates the request and mints a short-lived LiveKit JWT using `livekit-api` (`room_join=True`, `can_publish_sources=["microphone"]`, `can_subscribe=True`, `can_publish_data=True`, no `room_admin` or `room_create`).
3. FastAPI returns `{ server_url, participant_token, room_name, participant_identity, expires_at }` inside the standard API `Envelope`.
4. The React frontend connects to LiveKit Cloud using `server_url` and `participant_token`—no API keys or secrets ever reach the browser.

## Starting Locally (3 Terminals)

1. **FastAPI Backend:**
   ```powershell
   .\.venv\Scripts\python.exe -m uvicorn backend.app:app --reload
   ```
2. **LiveKit Agent Worker:**
   ```powershell
   .\.venv\Scripts\python.exe -m livekit_agent.agent dev
   ```
3. **React Frontend:**
   ```powershell
   cd frontend
   npm run dev
   ```

## Running Tests

```powershell
.\.venv\Scripts\python.exe -m pytest livekit_agent\tests backend\tests database\tests -q
node --test frontend\src\services\livekitService.test.js
cd frontend; npm run build
```
