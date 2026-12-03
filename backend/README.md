# Care-Plus Backend

The backend exposes a versioned FastAPI REST API and delegates appointment
rules to SQLAlchemy-backed services. It reuses the schemas and transaction
session management from `database/` and invokes the existing agent through
`CarePlusAgent.process(ConversationRequest)`.

## Files

- `app.py`: FastAPI application factory, route registration, OpenAPI setup, and
  consistent error responses.
- `config.py`: environment-backed API name, version, and URL prefix.
- `dependencies.py`: adapts the existing database session generator and
  provides the long-lived agent service.
- `schemas.py`: Pydantic validation and API response/request contracts.
- `errors.py`: safe domain errors mapped to HTTP responses.
- `routes/appointments.py`: booking, lookup, cancellation, and rescheduling.
- `routes/availability.py`: searches configured free time slots.
- `routes/users.py`: creates and retrieves customer records.
- `routes/agent.py`: accepts agent conversation turns.
- `services/booking.py`: capacity-safe appointment transaction operations.
- `services/availability.py`: database-backed availability lookup.
- `services/agent_service.py`: implements the agent's tool callback and stores
  conversation/tool records without writing raw tool parameters to logs.
- `tests/test_api.py`: API and agent-adapter tests on isolated SQLite.

## Install and configure

From the repository root in PowerShell:

```powershell
.\aicare\Scripts\python.exe -m pip install -r backend\requirements.txt
$env:DATABASE_URL = "sqlite:///./care_plus.db"
```

`backend/requirements.txt` includes the database module's dependencies. For
PostgreSQL, set `DATABASE_URL` to a SQLAlchemy `postgresql+psycopg://...` URL
using environment/secrets management; do not put credentials in source files.
The API name, version, and prefix can be changed with `CARE_PLUS_API_NAME`,
`CARE_PLUS_API_VERSION`, and `CARE_PLUS_API_PREFIX`. Local development allows
requests without authentication. In deployed environments, set
`CARE_PLUS_ENV=production` and a secret `CARE_PLUS_API_KEY`; all `/api/v1`
routes except `/health` then require that key in the `X-API-Key` header.
Production mode without a configured key fails closed.

Apply the existing Alembic migration before serving requests:

```powershell
.\aicare\Scripts\alembic.exe -c database\alembic.ini upgrade head
```

Run the API from the repository root:

```powershell
.\aicare\Scripts\python.exe -m uvicorn backend.app:app --reload
```

OpenAPI/Swagger documentation is available at `/docs`; the API prefix defaults
to `/api/v1`.

## REST endpoints

- `GET /health`
- `POST /api/v1/users` and `GET /api/v1/users/{user_id}`
- `GET /api/v1/availability?start_at=...&end_at=...&service_id=...`
- `POST /api/v1/appointments`
- `GET /api/v1/appointments/{appointment_id}`
- `POST /api/v1/appointments/{appointment_id}/cancel`
- `PUT /api/v1/appointments/{appointment_id}/reschedule`
- `POST /api/v1/agent/turn`

Availability range values must be ISO 8601 datetimes with timezone offsets.
Booking requires an existing active `service_id` and a configured
`time_slot_id`; the slot must belong to that service, be in the future, and
have capacity. Services and slots are provisioned in the database by the
deployment/admin workflow; these endpoints do not invent availability.
Booking requests may include an `Idempotency-Key` header (up to 128
characters) to return the original result on safe retries.

Success and failure responses use a consistent envelope, for example:

```json
{
  "success": true,
  "message": "Appointment booked successfully",
  "data": {
    "id": "appointment-uuid",
    "status": "confirmed"
  },
  "error_code": null
}
```

## Agent integration contract and limitation

`POST /api/v1/agent/turn` takes the agent's `session_id`, `message`, optional
`user_id`, and metadata, then calls the existing `CarePlusAgent` with its
`ConversationRequest`. The backend's `DatabaseToolClient` implements the
existing `ToolClient.call(ToolRequest)` interface and returns the agent's
expected success/failure envelope. Tool calls and conversation turns use the
database models already defined by the database module.

The current agent extracts date, time, patient name, and appointment ID, but
not the service or replacement time-slot IDs needed by the database. If those
IDs are not explicitly supplied in the turn's metadata, booking/rescheduling
returns a clear context-required error. It never picks a service or slot on
the user's behalf. Metadata keys `service_id`, `time_slot_id`, and
`timezone_offset` can supply known context; ISO offset defaults to UTC only
when omitted for agent date parsing. The REST API remains the complete path
for selecting an explicit slot.

Tool-log parameters store field names, not parameter values, to avoid
unnecessary personal data in audit records. Conversation content is persisted
in the existing `conversations` table for context/audit; protect the database
and apply retention controls appropriate to deployment.

## Tests

```powershell
.\aicare\Scripts\python.exe -m pytest backend\tests -q
```

Tests create an in-memory SQLite database and do not require a live PostgreSQL
server or configured LLM.
