from app.core.config import settings

# In-memory session store.
# Each session tracks conversation history and support metadata.
# Production upgrade: replace with Redis + TTL expiry.
session_store: dict = {}


def get_session(session_id: str) -> dict:
    """Retrieve or initialize a session by ID."""
    if session_id not in session_store:
        session_store[session_id] = {
            "history": [],
            "attempts": 0,
            "last_intent": None,
            "prev_intent": None,
            "frustration_signals": 0,
        }
    return session_store[session_id]


def append_message(session_id: str, role: str, content: str) -> None:
    """Append a message to session history, enforcing max window size."""
    session = get_session(session_id)
    session["history"].append({"role": role, "content": content})
    # Enforce history window — prevents unbounded token growth
    session["history"] = session["history"][-settings.MAX_HISTORY:]


def clear_session(session_id: str) -> bool:
    """Clear a session entirely. Returns True if session existed."""
    if session_id in session_store:
        del session_store[session_id]
        return True
    return False


def session_exists(session_id: str) -> bool:
    return session_id in session_store
