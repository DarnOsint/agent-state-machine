"""Composable guard functions for transitions."""

from __future__ import annotations

from typing import Any, Callable


class Guard:
    """A composable boolean check evaluated before a transition fires.

    Usage:
        guard = Guard(lambda ctx: ctx.get("approved", False))
        guard.check({"approved": True})  # True

        combined = guard.combine_and(Guard.always_true())
        combined.check({"approved": True})  # True
    """

    def __init__(self, fn: Callable[[dict[str, Any]], bool]) -> None:
        self._fn = fn

    def check(self, context: dict[str, Any] | None = None) -> bool:
        """Evaluate the guard against the given context."""
        return self._fn(context or {})

    def combine_and(self, other: Guard) -> Guard:
        """Return a new Guard that passes only if both guards pass."""
        return Guard(lambda ctx: self.check(ctx) and other.check(ctx))

    def combine_or(self, other: Guard) -> Guard:
        """Return a new Guard that passes if either guard passes."""
        return Guard(lambda ctx: self.check(ctx) or other.check(ctx))

    @classmethod
    def always_true(cls) -> Guard:
        """Return a guard that always passes."""
        return cls(lambda _ctx: True)

    @classmethod
    def always_false(cls) -> Guard:
        """Return a guard that never passes."""
        return cls(lambda _ctx: False)

    def __call__(self, context: dict[str, Any] | None = None) -> bool:
        """Allow using a Guard instance directly as a guard callable."""
        return self.check(context)
