"""Core state machine engine."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from agent_state_machine.state import State
from agent_state_machine.transition import Transition


class TransitionError(Exception):
    """Raised when a transition cannot be executed."""


class StateMachine:
    """Finite state machine that manages states, transitions, and history.

    Args:
        initial_state: Name of the starting state.
    """

    def __init__(self, initial_state: str) -> None:
        self._initial_state = initial_state
        self._current_state: str = initial_state
        self._states: dict[str, State] = {}
        self._transitions: list[Transition] = []
        self._history: list[dict[str, Any]] = []

    # ------------------------------------------------------------------
    # Configuration
    # ------------------------------------------------------------------

    def add_state(self, state: State) -> None:
        """Register a state with the machine.

        Raises:
            ValueError: If a state with the same name is already registered.
        """
        if state.name in self._states:
            raise ValueError(f"State '{state.name}' is already registered.")
        self._states[state.name] = state

    def add_transition(self, transition: Transition) -> None:
        """Register a transition.

        Raises:
            ValueError: If source or target state has not been registered.
        """
        if transition.source not in self._states:
            raise ValueError(
                f"Source state '{transition.source}' is not registered."
            )
        if transition.target not in self._states:
            raise ValueError(
                f"Target state '{transition.target}' is not registered."
            )
        source_state = self._states[transition.source]
        if source_state.is_final:
            raise ValueError(
                f"Cannot add transition from final state '{transition.source}'."
            )
        self._transitions.append(transition)

    # ------------------------------------------------------------------
    # Runtime
    # ------------------------------------------------------------------

    def trigger(self, event: str, context: dict[str, Any] | None = None) -> str:
        """Fire an event and execute the first matching, allowed transition.

        Transitions are evaluated in priority order (lowest number first).

        Args:
            event: The event name to trigger.
            context: Optional dict passed to guards, actions, and callbacks.

        Returns:
            The name of the new current state.

        Raises:
            TransitionError: If no valid transition exists for the event.
        """
        ctx = context or {}
        current = self._states.get(self._current_state)
        if current and current.is_final:
            raise TransitionError(
                f"Machine is in final state '{self._current_state}'; "
                "no transitions allowed."
            )

        candidates = [
            t
            for t in self._transitions
            if t.source == self._current_state and t.event == event
        ]
        candidates.sort(key=lambda t: t.priority)

        for transition in candidates:
            if transition.is_allowed(ctx):
                # Exit current state
                if current:
                    current.exit(ctx)

                # Execute transition action
                transition.execute(ctx)

                # Enter target state
                target = self._states[transition.target]
                target.enter(ctx)

                # Record history
                self._history.append(
                    {
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                        "event": event,
                        "source": transition.source,
                        "target": transition.target,
                        "context": ctx,
                    }
                )

                self._current_state = transition.target
                return self._current_state

        raise TransitionError(
            f"No valid transition for event '{event}' "
            f"from state '{self._current_state}'."
        )

    def get_current_state(self) -> str:
        """Return the name of the current state."""
        return self._current_state

    def reset(self) -> None:
        """Reset the machine to its initial state and clear history."""
        self._current_state = self._initial_state
        self._history.clear()

    def get_history(self) -> list[dict[str, Any]]:
        """Return a copy of the transition history."""
        return list(self._history)

    # ------------------------------------------------------------------
    # Introspection helpers used by Visualizer / Persistence
    # ------------------------------------------------------------------

    @property
    def states(self) -> dict[str, State]:
        return dict(self._states)

    @property
    def transitions(self) -> list[Transition]:
        return list(self._transitions)

    @property
    def initial_state(self) -> str:
        return self._initial_state
