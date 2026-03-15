"""State definition for the finite state machine."""

from __future__ import annotations

from typing import Any, Callable, Optional

from pydantic import BaseModel, Field


class State(BaseModel):
    """Represents a single state in the state machine.

    Attributes:
        name: Unique identifier for this state.
        on_enter: Optional callback invoked when the machine enters this state.
        on_exit: Optional callback invoked when the machine leaves this state.
        is_final: If True, no transitions may leave this state.
        metadata: Arbitrary key-value data attached to the state.
    """

    name: str
    on_enter: Optional[Callable[[dict[str, Any]], None]] = Field(default=None, exclude=True)
    on_exit: Optional[Callable[[dict[str, Any]], None]] = Field(default=None, exclude=True)
    is_final: bool = False
    metadata: dict[str, Any] = Field(default_factory=dict)

    model_config = {"arbitrary_types_allowed": True}

    def enter(self, context: dict[str, Any] | None = None) -> None:
        """Execute the on_enter callback if defined."""
        if self.on_enter is not None:
            self.on_enter(context or {})

    def exit(self, context: dict[str, Any] | None = None) -> None:
        """Execute the on_exit callback if defined."""
        if self.on_exit is not None:
            self.on_exit(context or {})

    def __hash__(self) -> int:
        return hash(self.name)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, State):
            return self.name == other.name
        return NotImplemented
