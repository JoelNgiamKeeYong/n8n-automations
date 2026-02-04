# Python CLI Refactoring: Technology Stack & Best Practices

**Project:** n8n-automations Python CLI refactoring
**Researched:** 2026-02-04
**Confidence:** HIGH

## Executive Summary

This research covers current (2025-2026) Python best practices for refactoring a small ~140 line CLI script. The focus is on type hints, exception handling patterns, and code organization for single-file scripts targeting Python 3.10+.

**Key Recommendation:** Use Python 3.10+ features (union type syntax `|`, match-case) with comprehensive type hints and specific exception handling. Maintain single-file structure with clear organization.

---

## 1. Type Hints: Modern Python 3.10+ Practices

### Core Recommendation: Use Python 3.10+ Union Syntax

**✅ DO: Use `X | Y` syntax (Python 3.10+)**
```python
def docker_ready() -> bool:
    """Check if Docker daemon is running."""
    try:
        subprocess.run(["docker", "info"], capture_output=True, timeout=10)
        return True
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError):
        return False

def cmd_notify(message: str) -> bool:
    """Send notification via webhook."""
    # ...

def cmd_start() -> bool:
    """Start n8n container. Returns True if successful."""
    # ...
```

**❌ AVOID: Old Union[] and Optional[] syntax**
```python
# Old style - still valid but not recommended
from typing import Union, Optional
def process(value: Union[int, str]) -> Optional[bool]:
    pass
```

### Type Hints for Common CLI Patterns

#### 1. Path Parameters
```python
from pathlib import Path

# ✅ Accept both strings and Path objects
def read_config(config_path: str | Path) -> dict[str, str]:
    path = Path(config_path)
    # ...
```

**Why:** CLI scripts often receive string paths from command-line arguments but benefit from Path object methods internally.

#### 2. Subprocess Return Types
```python
import subprocess

def run_command(cmd: list[str], timeout: int | None = None) -> subprocess.CompletedProcess[str]:
    """Run command and return completed process."""
    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=True
    )
```

#### 3. Constants with Final
```python
from typing import Final

# ✅ Module-level constants with type hints
DIR: Final[Path] = Path(__file__).parent
CONTAINER: Final[str] = "n8n-automations"
WEBHOOK: Final[str] = "http://localhost:5678/webhook/claude-notify"
DEFAULT_TIMEOUT: Final[int] = 10
```

**Why:** `Final` signals immutability intent and enables static type checkers to catch accidental reassignments.

#### 4. Literal Types for CLI Commands
```python
from typing import Literal

CommandType = Literal["start", "stop", "status", "notify", "boot", "test"]

def execute_command(cmd: CommandType) -> int:
    """Execute CLI command and return exit code."""
    match cmd:
        case "start":
            return 0 if cmd_start() else 1
        case "stop":
            cmd_stop()
            return 0
        # ...
```

**Why:** `Literal` restricts valid values at type-check time, catching typos before runtime.

### Type Alias Best Practices

**Python 3.12+: Use `type` statement**
```python
# ✅ Modern syntax (3.12+)
type ExitCode = int
type JsonData = dict[str, str | int | list[str]]
```

**Python 3.10-3.11: Use TypeAlias**
```python
from typing import TypeAlias

# ✅ For Python 3.10-3.11
ExitCode: TypeAlias = int
JsonData: TypeAlias = dict[str, str | int | list[str]]
```

**Note:** TypeAlias is deprecated in favor of `type` statement but removal is not planned. Migrate to `type` for Python 3.12+ projects.

### Function Signature Best Practices

**Prefer specific types for parameters, concrete types for returns:**

```python
from collections.abc import Sequence, Mapping

# ✅ Accept abstract types (flexible)
def format_output(data: Sequence[str], options: Mapping[str, str]) -> list[str]:
    """Format output data with options."""
    result: list[str] = []
    # ... implementation
    return result  # Return concrete type
```

**Why:** Functions accept generic containers (Sequence, Mapping) for flexibility but return concrete types (list, dict) for caller clarity.

---

## 2. Exception Handling: Specific Over Generic

### The Bare Except Antipattern

**❌ CRITICAL ANTIPATTERN: Bare except clauses**
```python
# NEVER DO THIS
def docker_ready() -> bool:
    try:
        subprocess.run(["docker", "info"], capture_output=True, timeout=10)
        return True
    except:  # ❌ Catches EVERYTHING including KeyboardInterrupt, SystemExit
        return False
```

**Why it's dangerous:**
- Hides unexpected exceptions (NameError, AttributeError, etc.)
- Catches system exceptions (KeyboardInterrupt, SystemExit)
- Makes debugging nearly impossible
- Prevents proper error reporting/logging

### Recommended Exception Handling Patterns

#### Pattern 1: Subprocess Operations
```python
import subprocess
import sys

def docker_ready() -> bool:
    """Check if Docker daemon is running."""
    try:
        subprocess.run(
            ["docker", "info"],
            capture_output=True,
            text=True,
            timeout=10,
            check=True
        )
        return True
    except subprocess.CalledProcessError as e:
        # Docker command failed (non-zero exit)
        print(f"Docker not ready: {e.stderr}", file=sys.stderr)
        return False
    except subprocess.TimeoutExpired:
        # Command took too long
        print("Docker check timed out", file=sys.stderr)
        return False
    except (OSError, FileNotFoundError) as e:
        # Docker executable not found or OS-level error
        print(f"Docker not installed or accessible: {e}", file=sys.stderr)
        return False
```

**Key Exceptions to Catch:**
- `subprocess.CalledProcessError` - Non-zero exit code (when `check=True`)
- `subprocess.TimeoutExpired` - Timeout exceeded
- `OSError` / `FileNotFoundError` - Executable not found or OS errors
- `ValueError` - Invalid arguments to subprocess

**Note:** TimeoutExpired does NOT automatically kill the child process. Handle cleanup explicitly if needed.

#### Pattern 2: Network Operations (urllib)
```python
import urllib.request
import urllib.error
import json
import sys

def cmd_notify(message: str) -> bool:
    """Send webhook notification."""
    try:
        data = json.dumps({"message": message}).encode("utf-8")
        req = urllib.request.Request(
            WEBHOOK,
            data=data,
            headers={"Content-Type": "application/json; charset=utf-8"}
        )
        with urllib.request.urlopen(req, timeout=30) as response:
            # Use context manager for proper cleanup
            result = response.read()

        print(f"Notification sent: {message[:50]}...")
        return True

    except urllib.error.HTTPError as e:
        # HTTP error (4xx, 5xx status codes)
        print(f"HTTP error {e.code}: {e.reason}", file=sys.stderr)
        return False
    except urllib.error.URLError as e:
        # Network error (connection failed, timeout, etc.)
        print(f"Network error: {e.reason}", file=sys.stderr)
        return False
    except json.JSONDecodeError as e:
        # Invalid JSON (should not happen with dumps, but good practice)
        print(f"JSON encoding error: {e}", file=sys.stderr)
        return False
    except (OSError, TimeoutError) as e:
        # Low-level OS or timeout errors
        print(f"Connection error: {e}", file=sys.stderr)
        return False
```

**Critical Rule:** HTTPError must be caught BEFORE URLError because HTTPError inherits from URLError. Reverse order will catch HTTP errors as generic URL errors.

**Exception Hierarchy:**
```
URLError (base)
└── HTTPError (specific)
```

#### Pattern 3: Match-Case for CLI Commands (Python 3.10+)
```python
def main() -> None:
    """Main entry point."""
    if len(sys.argv) < 2:
        print_usage()
        sys.exit(1)

    cmd = sys.argv[1].lower()

    # ✅ Use match-case for command routing (Python 3.10+)
    match cmd:
        case "start":
            sys.exit(0 if cmd_start() else 1)
        case "stop":
            cmd_stop()
            sys.exit(0)
        case "status":
            cmd_status()
            sys.exit(0)
        case "notify":
            if len(sys.argv) < 3:
                print("Usage: python n8n.py notify <message>", file=sys.stderr)
                sys.exit(1)
            message = " ".join(sys.argv[2:])
            sys.exit(0 if cmd_notify(message) else 1)
        case "boot":
            sys.exit(0 if cmd_boot() else 1)
        case "test":
            sys.exit(0 if cmd_notify("Test notification") else 1)
        case _:  # Default case
            print(f"Unknown command: {cmd}", file=sys.stderr)
            print_usage()
            sys.exit(1)
```

**Benefits over if-elif chains:**
- More readable for command routing
- Pattern matching capabilities (useful for complex argument structures)
- Explicit default case with `_`
- Easier to extend with new commands

**Alternative (Python 3.9 and earlier):**
```python
# If Python 3.10+ is not available, use if-elif
if cmd == "start":
    sys.exit(0 if cmd_start() else 1)
elif cmd == "stop":
    cmd_stop()
    sys.exit(0)
# ... etc
else:
    print(f"Unknown command: {cmd}", file=sys.stderr)
    sys.exit(1)
```

---

## 3. Code Organization: Single-File Structure

### Recommended Structure for Single-File CLI Scripts

```python
#!/usr/bin/env python3
"""Module docstring: One-line summary.

Longer description if needed.
"""

# 1. STANDARD LIBRARY IMPORTS (grouped, alphabetized)
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Final

# 2. THIRD-PARTY IMPORTS (if any)
# import requests

# 3. MODULE-LEVEL CONSTANTS (ALL_CAPS with type hints)
DIR: Final[Path] = Path(__file__).parent
CONTAINER: Final[str] = "n8n-automations"
WEBHOOK: Final[str] = "http://localhost:5678/webhook/claude-notify"
DEFAULT_TIMEOUT: Final[int] = 10

# 4. TYPE ALIASES (if needed, Python 3.12+)
type ExitCode = int
type CommandType = Literal["start", "stop", "status", "notify", "boot", "test"]

# 5. HELPER FUNCTIONS (business logic)
def docker_ready() -> bool:
    """Check if Docker daemon is running."""
    # ...

def container_running() -> bool:
    """Check if n8n container is running."""
    # ...

# 6. COMMAND FUNCTIONS (CLI commands)
def cmd_start() -> bool:
    """Start n8n container."""
    # ...

def cmd_stop() -> None:
    """Stop n8n container."""
    # ...

def cmd_status() -> None:
    """Display n8n status."""
    # ...

def cmd_notify(message: str) -> bool:
    """Send webhook notification."""
    # ...

def cmd_boot() -> bool:
    """Wait for Docker and start n8n (for Windows startup)."""
    # ...

# 7. MAIN ENTRY POINT
def main() -> None:
    """Main CLI entry point."""
    # Argument parsing and command routing
    # ...

# 8. SCRIPT EXECUTION GUARD
if __name__ == "__main__":
    main()
```

### Organization Best Practices

#### 1. Imports
**PEP 8 Order:**
1. Standard library imports
2. Related third-party imports
3. Local application/library imports

**Within each group:** Alphabetize imports for readability.

```python
# ✅ Good
import json
import subprocess
import sys
from pathlib import Path
from typing import Final

# ❌ Avoid
from typing import Final
import sys
from pathlib import Path
import json
import subprocess
```

#### 2. Constants Placement
Place constants immediately after imports, before functions.

```python
# ✅ Good: Constants defined early, typed with Final
DIR: Final[Path] = Path(__file__).parent
CONTAINER: Final[str] = "n8n-automations"

def docker_ready() -> bool:
    # Uses DIR constant
    pass
```

**Why:** Constants are available when functions are defined, prevents forward reference issues.

#### 3. Function Ordering
Organize functions by abstraction level:
1. **Low-level helpers** (docker_ready, container_running)
2. **Command implementations** (cmd_start, cmd_stop)
3. **High-level orchestration** (main)

```python
# Low-level utilities
def docker_ready() -> bool:
    """Check Docker status."""
    pass

def container_running() -> bool:
    """Check container status."""
    pass

# Command implementations (use utilities)
def cmd_start() -> bool:
    """Start command (uses docker_ready, container_running)."""
    if not docker_ready():
        return False
    if container_running():
        return True
    # ...

# Entry point (uses commands)
def main() -> None:
    """Route commands (uses cmd_*)."""
    match sys.argv[1]:
        case "start":
            sys.exit(0 if cmd_start() else 1)
```

**Why:** Readers can understand low-level details before seeing them used in higher-level functions.

#### 4. Docstrings
**Module docstring:** Required for all scripts.
```python
#!/usr/bin/env python3
"""n8n Automations - Control script for n8n workflows.

This script provides CLI commands to manage n8n Docker containers
and send webhook notifications.
"""
```

**Function docstrings:** Required for all public functions (Google style).
```python
def cmd_notify(message: str) -> bool:
    """Send notification via n8n webhook.

    Args:
        message: Notification message text

    Returns:
        True if notification sent successfully, False otherwise

    Raises:
        Does not raise (returns False on errors)
    """
```

**One-liner docstrings:** For simple functions.
```python
def docker_ready() -> bool:
    """Check if Docker daemon is running."""
```

**PEP 257 Rules:**
- Always use triple double quotes (`"""`)
- One-liner: Closing quotes on same line
- Multi-line: Closing quotes on separate line
- If type-annotated (PEP 484), don't repeat types in docstring

---

## 4. Exit Codes: Consistent Error Signaling

### Exit Code Best Practices

```python
import sys

# ✅ Use sys.exit() with numeric codes
def main() -> None:
    """Main entry point."""
    match sys.argv[1]:
        case "start":
            success = cmd_start()
            sys.exit(0 if success else 1)
        case "stop":
            cmd_stop()
            sys.exit(0)  # Always succeeds
        case _:
            print(f"Unknown command: {sys.argv[1]}", file=sys.stderr)
            sys.exit(1)

# ✅ For known errors, exit with message (no traceback)
if len(sys.argv) < 2:
    print("Usage: python n8n.py <command>", file=sys.stderr)
    sys.exit(1)

# ✅ Consistent success/failure pattern
def cmd_start() -> bool:
    """Returns bool for exit code consistency."""
    if not docker_ready():
        print("Docker is not running!", file=sys.stderr)
        return False
    # ...
    return True

# Main converts bool to exit code
sys.exit(0 if cmd_start() else 1)
```

**Exit Code Conventions:**
- `0` = Success
- `1` = General error (default for most failures)
- `2-255` = Specific error codes (optional, for complex CLIs)

**❌ Avoid:**
```python
# Don't mix exit approaches
sys.exit("Error message")  # Prints to stderr, exits with code 1
raise SystemExit(1)        # Equivalent to sys.exit(1) but less clear
quit()                     # Only for interactive use, not scripts
exit()                     # Only for interactive use, not scripts
```

**Use sys.exit() exclusively in production scripts.**

---

## 5. Python Version Recommendations

### Target Python 3.10 as Minimum

**Rationale:**
- **Python 3.10** (Oct 2021): Union syntax (`|`), match-case, better error messages
- **Python 3.11** (Oct 2022): 10-40% faster, better error messages, exception groups
- **Python 3.12** (Oct 2023): `type` statement, f-string improvements, per-interpreter GIL

**For refactoring existing scripts:**
- **Minimum:** Python 3.10 (for `|` syntax and match-case)
- **Recommended:** Python 3.11+ (performance and error messages)
- **Ideal:** Python 3.12+ (type statement and modern features)

**Specify in script:**
```python
#!/usr/bin/env python3
"""Script requires Python 3.10+ for union syntax and match-case."""

import sys

if sys.version_info < (3, 10):
    print("This script requires Python 3.10 or higher", file=sys.stderr)
    sys.exit(1)
```

**Or use inline dependency metadata (Python 3.11+):**
```python
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
```

---

## 6. Antipatterns to Avoid

### ❌ Critical Antipatterns

#### 1. Bare Except Clauses
```python
# ❌ NEVER DO THIS
try:
    risky_operation()
except:  # Catches KeyboardInterrupt, SystemExit, everything
    pass
```

**Fix:** Catch specific exceptions or use `Exception` (excludes system exceptions).
```python
# ✅ Better
try:
    risky_operation()
except (ValueError, OSError) as e:
    handle_error(e)

# ✅ Acceptable for truly unknown errors (still not ideal)
try:
    risky_operation()
except Exception as e:  # Excludes KeyboardInterrupt, SystemExit
    log_error(e)
    raise  # Re-raise after logging
```

#### 2. Wrong Exception Order
```python
# ❌ Wrong order (HTTPError inherits from URLError)
try:
    urllib.request.urlopen(url)
except urllib.error.URLError:  # Catches HTTPError first!
    handle_network_error()
except urllib.error.HTTPError:  # Never reached
    handle_http_error()
```

**Fix:** Catch specific exceptions before general ones.
```python
# ✅ Correct order
try:
    urllib.request.urlopen(url)
except urllib.error.HTTPError as e:  # Specific first
    print(f"HTTP {e.code}: {e.reason}")
except urllib.error.URLError as e:   # General second
    print(f"Network error: {e.reason}")
```

#### 3. Silent Failures (try-except-pass)
```python
# ❌ Silent failure (debugging nightmare)
try:
    subprocess.run(["docker", "start"])
except:
    pass  # Error disappears without trace
```

**Fix:** Always log or report errors.
```python
# ✅ Log and handle appropriately
try:
    subprocess.run(["docker", "start"], check=True)
except subprocess.CalledProcessError as e:
    print(f"Docker start failed: {e}", file=sys.stderr)
    return False
```

#### 4. Old Union/Optional Syntax
```python
# ❌ Old syntax (verbose, less readable)
from typing import Union, Optional
def process(value: Union[int, str]) -> Optional[bool]:
    pass
```

**Fix:** Use Python 3.10+ union syntax.
```python
# ✅ Modern syntax
def process(value: int | str) -> bool | None:
    pass
```

#### 5. Untyped Module Constants
```python
# ❌ No type hints on constants
WEBHOOK = "http://localhost:5678/webhook"
TIMEOUT = 30
```

**Fix:** Type constants with Final.
```python
# ✅ Typed constants
from typing import Final

WEBHOOK: Final[str] = "http://localhost:5678/webhook"
TIMEOUT: Final[int] = 30
```

---

## 7. Prescriptive Refactoring Checklist

### Phase 1: Add Type Hints
- [ ] Add return type hints to all functions
- [ ] Add parameter type hints to all functions
- [ ] Add type hints to module-level constants with `Final`
- [ ] Use `str | Path` for path parameters
- [ ] Use `X | Y` syntax instead of `Union[X, Y]`
- [ ] Use `X | None` instead of `Optional[X]`
- [ ] Add module docstring if missing

### Phase 2: Fix Exception Handling
- [ ] Replace all bare `except:` clauses with specific exceptions
- [ ] For subprocess: Catch `CalledProcessError`, `TimeoutExpired`, `OSError`
- [ ] For urllib: Catch `HTTPError` before `URLError`
- [ ] Add error messages to stderr with `print(..., file=sys.stderr)`
- [ ] Ensure all exceptions either log/report or re-raise
- [ ] Remove any `try-except-pass` antipatterns

### Phase 3: Improve Code Organization
- [ ] Reorder imports: stdlib, third-party, local (alphabetized within groups)
- [ ] Move constants to top of file after imports
- [ ] Add docstrings to all public functions (Google style)
- [ ] Reorder functions by abstraction level (helpers → commands → main)
- [ ] Use match-case for command routing (Python 3.10+)
- [ ] Ensure `if __name__ == "__main__"` guard present

### Phase 4: Modernize Patterns
- [ ] Convert if-elif command chains to match-case
- [ ] Add version check if using Python 3.10+ features
- [ ] Consider using `type` statement for aliases (Python 3.12+)
- [ ] Use consistent exit code pattern (bool return → sys.exit)

---

## Sources

### Official Documentation
- [Python typing module documentation](https://docs.python.org/3/library/typing.html)
- [Typing Best Practices - Official](https://typing.python.org/en/latest/reference/best_practices.html)
- [PEP 604 - Union Type Syntax](https://peps.python.org/pep-0604/)
- [PEP 8 - Style Guide for Python Code](https://peps.python.org/pep-0008/)
- [PEP 257 - Docstring Conventions](https://peps.python.org/pep-0257/)
- [subprocess module documentation](https://docs.python.org/3/library/subprocess.html)
- [urllib.error documentation](https://docs.python.org/3/library/urllib.error.html)

### Best Practices & Guides
- [Python Typing in 2025: A Comprehensive Guide](https://khaled-jallouli.medium.com/python-typing-in-2025-a-comprehensive-guide-d61b4f562b99)
- [Modern Python 3.12+ Features: Type Hints, Generics, and Performance](https://dasroot.net/posts/2026/01/modern-python-312-features-type-hints-generics-performance/)
- [Real Python - How to Structure Your Python Script](https://realpython.com/python-script-structure/)
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)

### Exception Handling & Antipatterns
- [Error Handling Antipatterns](https://github.com/charlax/antipatterns/blob/master/error-handling-antipatterns.md)
- [Avoiding Python Exception Handling Antipatterns](https://medium.com/@jefmoura/avoiding-the-pitfalls-common-anti-patterns-in-exception-handling-in-python-12139e05b6)
- [Python Anti-Patterns - No Exception Type Specified](https://docs.quantifiedcode.com/python-anti-patterns/correctness/no_exception_type_specified.html)
- [Python Subprocess Best Practices](https://www.sqlpey.com/python/python-subprocess-best-practices/)

### Type Hints & Modern Features
- [Python 3.12 Static Typing Improvements](https://realpython.com/python312-typing/)
- [Modernizing Superseded Typing Features](https://typing.python.org/en/latest/guides/modernizing.html)
- [Type Statement vs TypeAlias](https://mathspp.com/blog/til/type-statement-and-type-aliases)
- [Mastering Python Type Hints: str | Path to Runtime Checks](https://medium.com/@garybao/mastering-python-type-hints-from-str-path-to-runtime-checks-ed2599517047)

### Exit Codes & CLI Patterns
- [Controlling Python Exit Codes](https://henryleach.com/2025/02/controlling-python-exit-codes-and-shell-scripts/)
- [Python match-case for CLI Patterns](https://learnpython.com/blog/python-match-case-statement/)
- [Structural Pattern Matching in Python 3.10](https://benhoyt.com/writings/python-pattern-matching/)

---

## Confidence Assessment

| Area | Confidence | Rationale |
|------|------------|-----------|
| Type Hints | **HIGH** | Official Python docs + verified typing.python.org |
| Exception Handling | **HIGH** | Official docs + multiple authoritative sources |
| Code Organization | **HIGH** | PEP 8 + Real Python + Google Style Guide |
| Python Version Features | **HIGH** | Official Python release docs |
| Match-Case Patterns | **MEDIUM-HIGH** | Official docs + community best practices |
| Exit Codes | **MEDIUM** | Unix conventions + Python-specific practices |

---

## Notes for Downstream Planning

### Refactoring Phases
1. **Type Hints Phase** - Low risk, high value. No runtime changes.
2. **Exception Handling Phase** - Critical for reliability. Test thoroughly.
3. **Organization Phase** - Mostly mechanical. Low risk.
4. **Modernization Phase** - Optional, requires Python 3.10+ verification.

### Testing Strategy
- Type hints: Run mypy or pyright for static checking
- Exception handling: Test error paths with mocked failures
- No functionality changes: Original behavior must be preserved

### Python Version Decision
- If Python 3.10+ is available: Use all recommended patterns
- If Python 3.9: Skip match-case, use if-elif
- If Python 3.8: Skip union syntax `|`, use `Union`/`Optional`

Check target environment's Python version before starting refactoring.
