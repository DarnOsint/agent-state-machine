## 💖 Support This Project — Donations Keep It Free!

Built for the developer and AI agent community. If this saved you hours of work, please consider donating:

- **Bitcoin (BTC):** `bc1pzwa89e05x3ym25729tdduc0t77ktpe2xf24mwlw6ryamx3dz6v9q478eul`
- **Solana (SOL):** `DScse4Skd1JpW3sc7RrdMeJdZVkUpXw6X98B28Uv9Gmp`

Every contribution keeps this project free and actively maintained. Thank you! 🙏

---

# Agent State Machine

A finite state machine framework for AI agents. Define states, transitions, guards, and actions for complex agent workflows.

## Features

- **Declarative States** — Define states with enter/exit callbacks, final states, and arbitrary metadata.
- **Guarded Transitions** — Attach guard functions that must pass before a transition fires, with priority-based ordering.
- **Actions** — Run side-effect functions on every transition.
- **Composable Guards** — Combine guards with AND/OR logic, plus built-in `always_true` and `always_false` helpers.
- **History Tracking** — Full transition history with timestamps for auditing and debugging.
- **Visualization** — Export your state machine to Mermaid, Graphviz DOT, or ASCII art.
- **Persistence** — Save/load machine state to disk, with checkpoint and restore support.
- **Pydantic Models** — All core types are Pydantic v2 models for easy serialization and validation.

## Installation

```bash
pip install -r requirements.txt
```

Or install directly:

```bash
pip install pydantic>=2.0
```

Then use the package locally:

```python
from agent_state_machine import StateMachine, State, Transition
```

## Quick Start

```python
from agent_state_machine import StateMachine, State, Transition

machine = StateMachine(initial_state="idle")

machine.add_state(State(name="idle"))
machine.add_state(State(name="running"))
machine.add_state(State(name="done", is_final=True))

machine.add_transition(Transition(source="idle", target="running", event="start"))
machine.add_transition(Transition(source="running", target="done", event="finish"))

machine.trigger("start")   # idle -> running
machine.trigger("finish")  # running -> done

print(machine.get_current_state())  # "done"
print(machine.get_history())        # full transition log
```

## Examples

- [`examples/order_workflow.py`](examples/order_workflow.py) — E-commerce order lifecycle with guards and actions.
- [`examples/agent_lifecycle.py`](examples/agent_lifecycle.py) — AI agent state management with checkpoints.

## API Reference

### `StateMachine`
| Method | Description |
|---|---|
| `add_state(state)` | Register a state |
| `add_transition(transition)` | Register a transition |
| `trigger(event, context=None)` | Fire an event, executing the first valid transition |
| `get_current_state()` | Return current state name |
| `reset()` | Reset to initial state and clear history |
| `get_history()` | Return list of transition records |

### `State`
Fields: `name`, `on_enter`, `on_exit`, `is_final`, `metadata`

### `Transition`
Fields: `source`, `target`, `event`, `guard`, `action`, `priority`

### `Guard`
Methods: `check(context)`, `combine_and(other)`, `combine_or(other)`, plus `always_true()` / `always_false()` class methods.

### `Visualizer`
Methods: `to_mermaid()`, `to_dot()`, `to_ascii()`, `get_reachable_states(from_state)`

### `StatePersistence`
Methods: `save(path)`, `load(path)`, `checkpoint(label)`, `restore(label)`

## License

MIT License. See [LICENSE](LICENSE) for details.
