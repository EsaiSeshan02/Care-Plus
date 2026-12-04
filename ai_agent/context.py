from dataclasses import dataclass, field
from threading import Lock
from typing import Any

from .models import Intent, ToolRequest


@dataclass
class ConversationState:
    intent: Intent = Intent.GENERAL_ENQUIRY
    slots: dict[str, Any] = field(default_factory=dict)
<<<<<<< HEAD
    pending_tool: ToolRequest | None = None
    history: list[tuple[str, str]] = field(default_factory=list)
    max_history: int = 16
=======
    expected_slot: str | None = None
    pending_tool: ToolRequest | None = None
    history: list[tuple[str, str]] = field(default_factory=list)
    max_history: int = 12
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

    def add_turn(self, role: str, text: str) -> None:
        self.history.append((role, text))
        if len(self.history) > self.max_history:
            del self.history[:-self.max_history]

    def history_text(self) -> str:
        return "\n".join(f"{role}: {text}" for role, text in self.history)


class ConversationStore:
<<<<<<< HEAD
    """In-memory session store, supplemented by database history restoration when available."""
=======
    """Small in-memory store; replace or supplement with database storage later."""
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

    def __init__(self) -> None:
        self._states: dict[str, ConversationState] = {}
        self._lock = Lock()

    def get(self, session_id: str) -> ConversationState:
        with self._lock:
            state = self._states.get(session_id)
            if state is None:
                state = ConversationState()
                self._states[session_id] = state
            return state

    def clear(self, session_id: str) -> None:
        with self._lock:
            self._states.pop(session_id, None)
