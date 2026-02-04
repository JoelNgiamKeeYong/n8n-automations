# n8n Automations Cleanup

## What This Is

A code cleanup and polish pass on the n8n automation control scripts. No new features — just removing redundancies, adding type hints, improving error handling, and tightening structure. The CLI interface and all functionality remain unchanged.

## Core Value

Cleaner, more maintainable code without breaking existing behavior.

## Requirements

### Validated

- Docker container management (start/stop/status) — existing
- Notification sending via webhook — existing
- Startup boot sequence for Windows — existing
- CLI interface (`n8n.py start|stop|status|notify|boot|test`) — existing

### Active

- [ ] Remove redundant `scripts/notify.py` wrapper
- [ ] Replace bare `except:` clauses with proper exception types
- [ ] Add type hints throughout `n8n.py`
- [ ] Improve error messages for clarity
- [ ] Tighten overall code structure

### Out of Scope

- New features — this is cleanup only
- Changing CLI interface — must remain backwards compatible
- Modifying n8n workflow JSON — not part of this scope
- Docker/infrastructure changes — only touching Python code

## Context

Small codebase (~140 lines across 2 Python files). The `scripts/notify.py` file is a backwards-compatibility wrapper that's no longer needed. The main `n8n.py` has some rough edges: bare exception handlers, no type hints, and could be tightened up.

## Constraints

- **Behavior**: All existing CLI commands must work identically
- **Interface**: No changes to command names or arguments
- **Scope**: Python files only (`n8n.py`, removal of `scripts/notify.py`)

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Remove scripts/notify.py | No longer needed, pure redundancy | — Pending |
| Polish level cleanup | User wants type hints + error handling, not just minimal fixes | — Pending |

---
*Last updated: 2026-02-04 after initialization*
