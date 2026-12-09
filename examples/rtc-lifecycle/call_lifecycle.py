"""Reference model for a real-time call lifecycle; not production app code."""
from enum import Enum


class State(str, Enum):
    RINGING = "ringing"
    ACTIVE = "active"
    REJECTED = "rejected"
    CANCELLED = "cancelled"
    TIMED_OUT = "timed_out"
    ENDED = "ended"


TRANSITIONS = {
    (State.RINGING, "accept"): State.ACTIVE,
    (State.RINGING, "reject"): State.REJECTED,
    (State.RINGING, "cancel"): State.CANCELLED,
    (State.RINGING, "timeout"): State.TIMED_OUT,
    (State.ACTIVE, "end"): State.ENDED,
}


def transition(state: State, event: str) -> State:
    """Ignore duplicate or stale known events; reject unknown event types."""
    if event not in {"accept", "reject", "cancel", "timeout", "end"}:
        raise ValueError(f"Unknown event: {event}")
    return TRANSITIONS.get((state, event), state)
