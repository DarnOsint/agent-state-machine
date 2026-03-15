"""Transition definition for the finite state machine."""

from __future__ import annotations

from typing import Any, Callable, Optional

from pydantic import BaseModel, Field


class Transition(BaseModel):
    """A directed edge between two states, triggered by an event.

    Attributes:
        source: Name of the origin state.
        target: Name of the destination state.
        event: Event name that triggers this transition.
        guard: Optional callable that receives a context dict and returns
               True if the transition is allowed.
        action: Optional callable executed when the transition fires.
        priority: Lower numbers fire first when multiple transitions match.
    """

    source: str
    target: str
    event: str
    guard: Optional[Callable[[dict[str, Any]], bool]] = Field(default=None, exclude=True)
    action: Optional[Callable[[dict[str, Any]], None]] = Field(default=None, exclude=True)
    priority: int = 0

    model_config = {"arbitrary_types_allowed": True}

    def is_allowed(self, context: dict[str, Any] | None = None) -> bool:
        """Return True if no guard is set or the guard passes."""
        if self.guard is None:
            return True
        return self.guard(context or {})

    def execute(self, context: dict[str, Any] | None = None) -> None:
        """Run the action callback if defined."""
        if self.action is not None:
            self.action(context or {})
