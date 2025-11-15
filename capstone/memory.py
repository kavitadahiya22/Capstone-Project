"""Session and memory management."""
from typing import Dict, Any, List
import time
import json

class InMemorySessionService:
    """In-memory session store. In production, use Redis or Memcached."""
    def __init__(self):
        self.sessions: Dict[str, Dict[str, Any]] = {}

    def create_session(self, session_id: str, metadata: Dict[str, Any] = None):
        """Create a new session."""
        self.sessions[session_id] = {
            "id": session_id,
            "created_at": time.time(),
            "metadata": metadata or {},
            "history": [],
        }
        return self.sessions[session_id]

    def get_session(self, session_id: str):
        """Retrieve session data."""
        return self.sessions.get(session_id)

    def append(self, session_id: str, key: str, value: Any):
        """Append a value to a session key."""
        session = self.sessions.get(session_id)
        if not session:
            return
        if key not in session:
            session[key] = []
        session[key].append({"ts": time.time(), "value": value})

    def set_value(self, session_id: str, key: str, value: Any):
        """Set a session key-value."""
        session = self.sessions.get(session_id)
        if session:
            session[key] = value

class MemoryBank:
    """Long-term memory store for findings and metadata.
    In production, use Postgres, Redis, or a vector DB.
    """
    def __init__(self):
        self.store: Dict[str, List[Dict[str, Any]]] = {}

    def remember(self, category: str, record: Any):
        """Store a record under a category."""
        if category not in self.store:
            self.store[category] = []
        self.store[category].append({"ts": time.time(), "record": record})

    def recall(self, category: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Retrieve recent records from a category."""
        records = self.store.get(category, [])
        return records[-limit:]

    def search(self, category: str, query: str) -> List[Dict[str, Any]]:
        """Simple substring search in records (students: extend with vector search)."""
        records = self.store.get(category, [])
        results = []
        for r in records:
            record_str = json.dumps(r["record"])
            if query.lower() in record_str.lower():
                results.append(r)
        return results

def compact_context(history: List[Dict[str, Any]], max_tokens: int = 1000) -> str:
    """Compact context by summarizing old records.
    Returns a compacted string suitable for LLM prompts.
    """
    if not history:
        return ""
    # Keep recent 5 items in detail, older items as summary
    if len(history) <= 5:
        return "\n".join(str(h.get("value", "")) for h in history)
    recent = history[-5:]
    older = history[:-5]
    summary = f"[... {len(older)} earlier items ...]"
    return summary + "\n" + "\n".join(str(h.get("value", "")) for h in recent)
