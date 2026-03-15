"""Visualization utilities for state machines."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from agent_state_machine.machine import StateMachine


class Visualizer:
    """Generate text-based diagrams from a StateMachine instance."""

    def __init__(self, machine: StateMachine) -> None:
        self._machine = machine

    # ------------------------------------------------------------------
    # Mermaid
    # ------------------------------------------------------------------

    def to_mermaid(self) -> str:
        """Return a Mermaid stateDiagram-v2 string."""
        lines = ["stateDiagram-v2"]
        lines.append(f"    [*] --> {self._machine.initial_state}")

        for t in self._machine.transitions:
            label = t.event
            lines.append(f"    {t.source} --> {t.target}: {label}")

        for state in self._machine.states.values():
            if state.is_final:
                lines.append(f"    {state.name} --> [*]")

        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Graphviz DOT
    # ------------------------------------------------------------------

    def to_dot(self) -> str:
        """Return a Graphviz DOT representation."""
        lines = [
            "digraph StateMachine {",
            '    rankdir=LR;',
            '    node [shape=ellipse];',
        ]

        for state in self._machine.states.values():
            attrs = ""
            if state.is_final:
                attrs = " [shape=doublecircle]"
            if state.name == self._machine.initial_state:
                attrs = " [style=bold]"
            lines.append(f"    {state.name}{attrs};")

        for t in self._machine.transitions:
            lines.append(f'    {t.source} -> {t.target} [label="{t.event}"];')

        lines.append("}")
        return "\n".join(lines)

    # ------------------------------------------------------------------
    # ASCII
    # ------------------------------------------------------------------

    def to_ascii(self) -> str:
        """Return a simple ASCII representation of the machine."""
        lines: list[str] = []
        lines.append("States:")
        for state in self._machine.states.values():
            marker = " (final)" if state.is_final else ""
            current = " <-- current" if state.name == self._machine.get_current_state() else ""
            initial = " (initial)" if state.name == self._machine.initial_state else ""
            lines.append(f"  [{state.name}]{initial}{marker}{current}")

        lines.append("")
        lines.append("Transitions:")
        for t in self._machine.transitions:
            guard_label = " [guarded]" if t.guard else ""
            lines.append(f"  {t.source} --({t.event})--> {t.target}{guard_label}")

        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Reachability
    # ------------------------------------------------------------------

    def get_reachable_states(self, from_state: str) -> set[str]:
        """Return the set of state names reachable from *from_state*."""
        visited: set[str] = set()
        stack = [from_state]

        while stack:
            current = stack.pop()
            if current in visited:
                continue
            visited.add(current)
            for t in self._machine.transitions:
                if t.source == current and t.target not in visited:
                    stack.append(t.target)

        return visited
