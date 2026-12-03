# Care-Plus AI Agent

This package coordinates natural-language conversations and invokes backend
tools. It does not book appointments or access a database itself.

## Files

- `models.py`: intent, request, tool, and response data structures.
- `intents.py`: deterministic intent and slot parsing.
- `context.py`: in-memory per-session conversation state.
- `llm.py`: optional OpenAI-compatible LLM client.
- `agent.py`: conversation flow, follow-up questions, confirmation, routing,
  timeout/error handling, and idempotency keys.

## Behavior

1. A deterministic intent classifier handles common phrases immediately.
2. An optional configured LLM may refine intent and extract slots.
3. Missing information produces a follow-up question.
4. Booking, rescheduling, and cancellation require explicit confirmation.
5. A tool result is reported only after the backend response succeeds.
6. Sensitive operations receive an idempotency key for backend duplicate protection.

## Configuration

Set these environment variables only if LLM classification is desired:

```text
CARE_PLUS_LLM_API_KEY=your-api-key
CARE_PLUS_LLM_BASE_URL=https://api.example.com/v1
CARE_PLUS_LLM_MODEL=your-model-name
```

No API key is required for deterministic intent handling.

## Tool interface

```python
class ToolClient:
    def call(self, request):
        return {
            "success": True,
            "message": "Appointment booked successfully",
            "data": {"appointment_id": "APT001", "status": "confirmed"},
        }
```

The tool may return one of the standardized success or failure envelopes.
Timeout and connection exceptions become `SERVICE_TIMEOUT`; unexpected tool
errors become `SERVICE_ERROR`. The agent never fabricates success.
