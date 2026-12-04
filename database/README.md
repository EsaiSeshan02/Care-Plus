# Care-Plus Database Layer

This package provides SQLAlchemy models, synchronous session management, and
Alembic migrations. It does not expose HTTP endpoints or implement appointment
business workflows; those belong to later modules.

## Files and responsibilities

- `models.py`: user, service, time-slot, appointment, conversation, and tool-log
  tables, their relationships, timestamps, and database constraints.
- `config.py`: environment-based URL selection, engine creation, connection
  checks, initialization, and session helpers.
- `migrations/`: Alembic environment and versioned schema history.
- `tests/test_database.py`: isolated in-memory SQLite tests; no real user data
  or external database is used.
- `requirements.txt`: dependencies for this folder.

## Install

From the repository root:

```powershell
.\aicare\Scripts\python.exe -m pip install -r database\requirements.txt
```

## Configure

The default is a local SQLite database at `./care_plus.db`. To choose another
database, set `DATABASE_URL` in the process environment. For local SQLite:

```powershell
$env:DATABASE_URL = "sqlite:///./care_plus.db"
```

For PostgreSQL, supply the URL using your deployment's secret/environment
configuration; never commit credentials. A typical SQLAlchemy URL has the form
`postgresql+psycopg://user:password@host:5432/database`. Install the matching
PostgreSQL DBAPI driver in the deployment environment.

## Create or migrate the schema

For a quick local start or tests, initialize tables directly:

```python
from database import initialize_database

initialize_database(create_tables=True)
```

For an application deployment, apply tracked migrations instead:

```powershell
.\aicare\Scripts\alembic.exe -c database\alembic.ini upgrade head
```

Alembic reads `DATABASE_URL` just like the application. Do not combine
`create_tables=True` with migrations as a production schema-management method.

## Use sessions and models

`SessionLocal` is a standard SQLAlchemy session factory; `get_db()` yields a
close-on-exit session and can be adapted as a FastAPI dependency. For scripts
and transaction-safe service code, use `session_scope()`:

```python
from database import Service, session_scope

with session_scope() as session:
    session.add(Service(name="General consultation", duration_minutes=30))
```

`Conversation.session_id` and optional `user_id` are strings like the current
`ConversationRequest` fields. Conversation metadata and tool results use JSON,
so `ToolResult` success/failure envelopes can be persisted without changing the
agent's types.

The agent itself currently keeps state in memory. Persisting agent turns and
tool logs is an integration responsibility for the future backend; this module
only defines the compatible storage schema.

## Run tests

```powershell
.\aicare\Scripts\python.exe -m pytest database\tests -q
```

The database schema enforces foreign keys, valid time windows, positive service
durations/capacities, allowed appointment and conversation roles, and unique
email/service names/idempotency keys. Database error messages returned by
helpers are deliberately generic; detailed SQL errors are not logged with
potential connection credentials.
