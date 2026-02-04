# Coding Conventions

**Analysis Date:** 2026-02-04

## Language & Runtime

**Primary Language:** Python 3

**Type System:** Dynamic (no type hints in use)

**Formatting Tool:** None enforced (Bash/JSON for scripts)

## Naming Patterns

**Files:**
- Snake case: `n8n.py`, `notify.py`, `startup.bat`, `install-startup.bat`
- Windows batch files: kebab-case with `.bat` extension
- Configuration: lowercase with hyphens: `docker-compose.yml`

**Functions:**
- Snake case: `docker_ready()`, `container_running()`, `cmd_start()`, `cmd_stop()`, `cmd_notify()`
- Function names are descriptive verb-first: `cmd_*` prefix for command handlers
- Private functions implied by convention (no leading underscore used)

**Variables:**
- Snake case: `CONTAINER`, `WEBHOOK`, `DIR`
- Constants in UPPERCASE: `CONTAINER = "n8n-automations"`, `WEBHOOK = "..."`, `DIR = Path(__file__).parent`
- Local variables in lowercase: `message`, `data`, `req`, `preview`, `r` (for subprocess result)

**Modules & Imports:**
- Direct stdlib imports: `json`, `subprocess`, `sys`, `time`, `urllib.request`, `urllib.error`, `pathlib.Path`
- No import aliasing observed
- All imports at module level, no conditional imports

## Code Organization

**Module Structure:**

`n8n.py` follows a modular command-based pattern:
1. Global constants at top
2. Utility functions first (`docker_ready()`, `container_running()`)
3. Command handlers grouped (`cmd_*` functions)
4. Main entry point last (`main()`)

**Pattern Observed:**
```python
#!/usr/bin/env python3
"""Module docstring."""

import statements

CONSTANTS = "values"

def utility_function():
    pass

def cmd_handler():
    pass

def main():
    pass

if __name__ == "__main__":
    main()
```

## Function Design

**Size:** Functions are small and focused
- Most utility functions: 5-10 lines
- Command handlers: 5-15 lines
- No deeply nested control flow

**Parameters:**
- Minimal parameters (0-1 parameter per function)
- No default arguments used
- Messages passed as strings directly

**Return Values:**
- Boolean returns for success/failure: `return True`, `return False`
- No return type hints
- Functions with side effects (print statements) still return status code
- No None returns explicitly (missing return implicitly returns None)

## Error Handling

**Strategy:** Bare except clauses with silent failure fallback

**Patterns Observed:**
- Broad exception catching: `except:` (no specific exception type)
- Silent failure in utility functions: `docker_ready()`, `container_running()` return False on any exception
- Specific exception catching where appropriate:
  - `urllib.error.URLError` caught separately for network errors in `cmd_notify()`
  - Generic `Exception` fallback for unexpected errors
- Error messages written to stderr: `print(f"Error: {e}", file=sys.stderr)`
- Logging via print statements, no logging framework

**No Custom Exceptions:** All functions use standard library exceptions

## Command-Line Interface

**Pattern:** Command dispatcher based on argv[1]

```python
cmd = sys.argv[1].lower()
if cmd == "start":
    sys.exit(0 if cmd_start() else 1)
elif cmd == "stop":
    cmd_stop()
```

**Exit Codes:**
- `sys.exit(0)` for success
- `sys.exit(1)` for failure
- `sys.exit()` (without 0) when no explicit status needed

**Help Text:** Provided inline in main()

## JSON Usage

**Workflow Format:** n8n workflow JSON

Pattern in `claude-notifier-workflow.json`:
- Node-based flow architecture
- JavaScript code embedded in JSON (in `jsCode` parameter)
- Pattern matching with toLowerCase() for case-insensitive matching
- Inline logic without external files

**Python JSON:**
```python
data = json.dumps({"message": message}).encode("utf-8")
```
- Dict literal to JSON string, then UTF-8 encoded
- Single use case: sending webhook payload

## Logging

**Framework:** None - console output only

**Patterns:**
- Status messages: `print("Starting n8n...")`
- Error output: `print(f"Error: {e}", file=sys.stderr)`
- Inline status without newline: `print(".", end="", flush=True)` for progress

**No Structured Logging:**
- All output is human-readable strings
- No JSON logging
- No log levels
- No timestamps

## Docker/Compose Conventions

**File:** `docker-compose.yml` (YAML)

**Pattern:**
- Services defined with lowercase names
- Environment variables grouped with comments
- Volume mounts use relative paths: `./n8n-data:/home/node/.n8n`
- Container naming in kebab-case: `n8n-automations`

## Subprocess Handling

**Pattern:** Direct subprocess calls with capture_output

```python
r = subprocess.run(
    ["docker", "ps", "-q", "-f", f"name={CONTAINER}"],
    capture_output=True, text=True, timeout=10
)
```

**Conventions:**
- Command as list (not shell string)
- `capture_output=True` to get stdout/stderr
- `text=True` to get string output instead of bytes
- `timeout` parameter always included (10-30 seconds)
- Result checked with `.returncode`, `.stdout`, `.stderr`

## Comments & Documentation

**Module Docstring:** Present in all Python files
```python
"""n8n Automations - Control script for n8n workflows."""
```

**Function Comments:** None - function names are self-documenting

**Inline Comments:** Present for complex logic in n8n workflow only

**No JSDoc/Type Hints:**
- No type annotations
- No return type documentation
- Docstrings are single-line module descriptions only

## Path Handling

**Pattern:** Use pathlib.Path for filesystem operations

```python
from pathlib import Path
DIR = Path(__file__).parent
```

**Consistency:**
- All paths derived from `DIR` using pathlib
- Subprocess calls use `cwd=DIR` parameter instead of cd command
- No os.path usage

## String Formatting

**Style:** f-strings used exclusively
```python
print(f"Failed: {r.stderr}")
print(f"Sent: {preview}{'...' if len(message) > 50 else ''}")
```

**Ternary Operator:** Inline conditionals in f-strings

**Encoding:** Explicit UTF-8 encoding/decoding
```python
preview = message[:50].encode("ascii", "replace").decode()
```

## Convention Violations & Notes

**Silent Failures:** Bare `except:` clauses hide actual errors - should catch specific exceptions

**No Input Validation:** Message length truncation happens only in preview, not actual transmission

**Hardcoded Values:**
- Webhook path hardcoded: `WEBHOOK = "http://localhost:5678/webhook/claude-notify"`
- Container name hardcoded: `CONTAINER = "n8n-automations"`
- Timeout values hardcoded: 10s, 30s, 120s with no constants

**No Configuration Management:** All config is hardcoded or in docker-compose.yml

---

*Convention analysis: 2026-02-04*
