# Architecture Research: Single-File Python CLI Structure

**Project:** n8n-automations CLI refactoring
**Script size:** ~130 lines
**Researched:** 2026-02-04
**Confidence:** HIGH

## Executive Summary

For single-file Python CLIs (~130 lines), structure follows PEP 8 conventions with a logical top-to-bottom flow: shebang, module docstring, imports, constants, helper functions, command functions, main(), and entry guard. This organization maximizes readability while keeping the script self-contained and maintainable without premature abstraction into multiple files.

## Recommended File Structure Order

Based on PEP 8, PEP 257, and community best practices, here's the canonical order:

```python
#!/usr/bin/env python3                    # 1. Shebang (Unix/Linux/macOS)
"""Module docstring."""                   # 2. Module docstring
                                          # 3. Blank line
# Standard library                        # 4. Imports (grouped)
import json
import sys
from pathlib import Path

# Third-party
# (none in your case)

# Local
# (none for single-file)
                                          # 5. Blank line
DIR = Path(__file__).parent               # 6. Constants (UPPER_SNAKE_CASE)
CONTAINER = "n8n-automations"
WEBHOOK = "http://localhost:5678/..."
                                          # 7. Blank line
                                          # 8. Helper functions
def docker_ready() -> bool:
    """Check if Docker daemon is running."""
    ...

def container_running() -> bool:
    """Check if specific container is running."""
    ...
                                          # 9. Blank line between sections
                                          # 10. Command functions
def cmd_start():
    """Start the n8n container."""
    ...

def cmd_stop():
    """Stop the n8n container."""
    ...
                                          # 11. Blank line
                                          # 12. Main function
def main():
    """Parse arguments and dispatch to command functions."""
    ...
                                          # 13. Blank line
                                          # 14. Entry guard (at bottom)
if __name__ == "__main__":
    main()
```

### Rationale for This Order

1. **Shebang first** - Required on Unix systems, tells OS which interpreter to use
2. **Module docstring** - PEP 257: "Always before imports," acts as usage message for CLIs
3. **Imports grouped** - PEP 8: stdlib → third-party → local, with blank lines between groups
4. **Constants after imports** - PEP 8: "Imports are always put at the top of the file... before module globals and constants"
5. **Helper functions before commands** - Logical dependency order (commands may call helpers)
6. **Commands before main** - Main function orchestrates commands, so define commands first
7. **Main before guard** - Define all functions before the if __name__ block at bottom
8. **Entry guard at bottom** - Ensures all definitions complete before execution

## Import Organization (PEP 8)

### Three Groups with Blank Lines Between

```python
# Standard library imports
import json
import subprocess
import sys
import time
import urllib.request
import urllib.error
from pathlib import Path

# Related third-party imports
# import requests
# import click

# Local application/library specific imports
# from .helpers import utility
```

### Additional Rules

- **Absolute imports preferred** over relative
- **One import per line** for `import` statements
- **Multiple imports allowed** for `from` statements: `from urllib import request, error`
- **Alphabetical within groups** (use tools like `isort` for automation)
- **Imports at top of file** - After module docstring, before constants

### For Your Current Script

Your imports are clean but could be slightly reorganized:

```python
# Current (functional but not fully PEP 8)
import json
import subprocess
import sys
import time
import urllib.request
import urllib.error
from pathlib import Path

# PEP 8 optimized (group 'from' imports)
import json
import subprocess
import sys
import time
from pathlib import Path
from urllib import error, request
```

**Note:** Both are acceptable. The second groups urllib imports more clearly, but your current style is also valid.

## Constant Placement and Naming

### Location

**After imports, before functions** - PEP 8 explicitly states: "before module globals and constants."

### Naming Convention

**UPPER_SNAKE_CASE** - PEP 8: "Constants are usually defined on a module level and written in all capital letters with underscores separating words."

### Your Current Constants (Good)

```python
DIR = Path(__file__).parent
CONTAINER = "n8n-automations"
WEBHOOK = "http://localhost:5678/webhook/claude-notify"
```

These follow the pattern correctly. All are module-level, immutable configuration values.

### When to Use vs Avoid Constants

**Use constants for:**
- Configuration values (URLs, container names, timeouts)
- Magic numbers/strings used in multiple places
- Values that might change between environments

**Avoid constants for:**
- Values used only once in a single function
- Derived values that can be computed (keep computation in function)
- Over-abstracting obvious literals

## Function Organization

### Two Categories: Helpers and Commands

For CLI scripts, organize functions into two logical groups:

#### 1. Helper Functions (Infrastructure)

**Purpose:** Check state, perform operations, return values
**Naming:** `snake_case` descriptive verbs
**Pattern:** Internal utilities that commands depend on

```python
def docker_ready() -> bool:
    """Check if Docker daemon is running."""
    # Implementation

def container_running() -> bool:
    """Check if specific container is running."""
    # Implementation
```

**Characteristics:**
- Return meaningful values (bool, str, data)
- Don't print directly (let callers decide output)
- Focused on single responsibility
- Reusable across commands

#### 2. Command Functions (User-Facing)

**Purpose:** Handle user commands, orchestrate helpers, manage I/O
**Naming:** `cmd_<verb>` prefix pattern
**Pattern:** CLI command handlers

```python
def cmd_start():
    """Start the n8n container."""
    # Use helpers, print output, return exit code

def cmd_stop():
    """Stop the n8n container."""
    # Implementation

def cmd_status():
    """Show status of Docker and n8n."""
    # Implementation
```

**Characteristics:**
- Print output for users
- Call helper functions
- Return bool or exit codes
- Map directly to CLI commands

### Ordering Within Categories

**Helper functions:** Order by logical dependency or alphabetically

```python
# Option 1: Logical dependency (recommended for <10 functions)
def docker_ready() -> bool:
    """Check Docker first (most fundamental)."""

def container_running() -> bool:
    """Check container (depends on Docker being ready)."""

# Option 2: Alphabetical (recommended for 10+ functions)
def container_running() -> bool:
    """..."""

def docker_ready() -> bool:
    """..."""
```

**Command functions:** Group by feature, then alphabetical within groups

For small CLIs (<10 commands), simple alphabetical order works:

```python
def cmd_boot():      # Alphabetical
def cmd_notify():
def cmd_start():
def cmd_status():
def cmd_stop():
```

For larger CLIs, group by feature:

```python
# Lifecycle commands
def cmd_start():
def cmd_stop():
def cmd_restart():

# Information commands
def cmd_status():
def cmd_logs():

# Notification commands
def cmd_notify():
def cmd_test():
```

### Private Helper Functions

Use single underscore prefix (`_helper`) for truly internal helpers:

```python
def _parse_docker_output(output: str) -> dict:
    """Parse Docker CLI output (internal only)."""
    # This function is implementation detail
    # Not meant to be called from outside
    ...

def docker_ready() -> bool:
    """Check if Docker daemon is running (public helper)."""
    output = subprocess.run(["docker", "info"], capture_output=True)
    return _parse_docker_output(output.stdout)
```

**When to use underscore prefix:**
- Function is pure implementation detail
- Only called from one other function
- Might be refactored/removed without affecting others

**Your current script:** No underscore prefixes needed. All helpers are genuinely useful utilities.

## Docstring Conventions (PEP 257)

### Module Docstring (Top of File)

**For CLI scripts:** Should be usable as usage message.

```python
#!/usr/bin/env python3
"""n8n Automations - Control script for n8n workflows.

Usage:
    python n8n.py <command> [args]

Commands:
    start       Start n8n container
    stop        Stop n8n container
    status      Show Docker and n8n status
    notify MSG  Send notification via n8n webhook
    boot        Wait for Docker then start n8n (for Windows startup)
    test        Send test notification

Examples:
    python n8n.py start
    python n8n.py notify "Deploy completed"
"""
```

**Current script:** Has minimal docstring. Consider expanding to include usage.

### Function Docstrings

**Two types:**

#### One-line (for obvious functions)

```python
def docker_ready() -> bool:
    """Check if Docker daemon is running."""
    ...
```

**Rules:**
- Fits on one line
- Triple quotes on same line
- Ends with period
- Describes what function does (imperative mood)

#### Multi-line (for complex functions)

```python
def cmd_notify(message: str) -> bool:
    """Send notification message via n8n webhook.

    Args:
        message: The notification text to send

    Returns:
        True if notification sent successfully, False otherwise

    Raises:
        No exceptions raised (errors printed to stderr)
    """
    ...
```

**Structure:**
- Summary line (fits on one line)
- Blank line
- Extended description
- Args section (if parameters)
- Returns section (if returns value)
- Raises section (if raises exceptions)

**For ~130 line script:** One-line docstrings are sufficient unless function behavior is non-obvious.

### Your Current Script

Most functions lack docstrings. Add one-liners:

```python
def docker_ready() -> bool:
    """Return True if Docker daemon is running."""
    ...

def container_running() -> bool:
    """Return True if n8n container is currently running."""
    ...

def cmd_start():
    """Start the n8n Docker container if not already running."""
    ...

def cmd_stop():
    """Stop the n8n Docker container."""
    ...

def cmd_status():
    """Display status of Docker daemon and n8n container."""
    ...

def cmd_notify(message: str) -> bool:
    """Send notification message to n8n webhook."""
    ...

def cmd_boot():
    """Wait for Docker to start, then launch n8n (for startup scripts)."""
    ...

def main():
    """Parse command-line arguments and dispatch to appropriate command."""
    ...
```

## Main Function Pattern

### Structure

```python
def main():
    """Parse command-line arguments and dispatch to appropriate command."""
    if len(sys.argv) < 2:
        print("Usage: python n8n.py <command> [args]")
        print("Commands: start, stop, status, notify <msg>, boot")
        sys.exit(1)

    cmd = sys.argv[1].lower()

    if cmd == "start":
        sys.exit(0 if cmd_start() else 1)
    elif cmd == "stop":
        cmd_stop()
    elif cmd == "status":
        cmd_status()
    # ... more commands
    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)


if __name__ == "__main__":
    main()
```

### Best Practices

1. **Keep main() simple** - Argument parsing and dispatch only
2. **Delegate to command functions** - No business logic in main()
3. **Handle exit codes** - Use `sys.exit()` with meaningful codes (0 = success, 1 = error)
4. **Put as little as possible in the `if __name__` block** - Just call main()

### Your Current Implementation

Your `main()` is well-structured. Only minor improvements needed:

**Current:**
```python
if __name__ == "__main__":
    main()
```

**Could be:**
```python
if __name__ == "__main__":
    sys.exit(main())
```

Then change `main()` to return an int instead of calling `sys.exit()` internally. This makes testing easier:

```python
def main() -> int:
    """Parse command-line arguments and dispatch to appropriate command.

    Returns:
        Exit code (0 for success, 1 for error)
    """
    if len(sys.argv) < 2:
        print("Usage: python n8n.py <command> [args]", file=sys.stderr)
        return 1

    cmd = sys.argv[1].lower()

    if cmd == "start":
        return 0 if cmd_start() else 1
    # ...
    else:
        print(f"Unknown command: {cmd}", file=sys.stderr)
        return 1
```

**Benefits:**
- Testable (can call `main()` without exiting)
- Follows Python best practices
- Separates logic from I/O

## Anti-Patterns to Avoid

### 1. Constants Defined in Functions

**Bad:**
```python
def cmd_start():
    CONTAINER = "n8n-automations"  # Don't define here
    ...
```

**Good:**
```python
CONTAINER = "n8n-automations"  # Module-level constant

def cmd_start():
    ...
```

### 2. Helper Functions After Commands

**Bad:**
```python
def cmd_start():
    if not docker_ready():  # Calling function defined later
        return False
    ...

def docker_ready():  # Helper defined after usage
    ...
```

**Good:**
```python
def docker_ready():  # Helper defined first
    ...

def cmd_start():  # Command uses helper
    if not docker_ready():
        return False
    ...
```

### 3. Business Logic in main()

**Bad:**
```python
def main():
    if sys.argv[1] == "start":
        # Docker checking logic
        # Container starting logic
        # 20 lines of code...
```

**Good:**
```python
def main():
    if sys.argv[1] == "start":
        return cmd_start()  # Delegate to command function

def cmd_start():
    # All logic here
```

### 4. Mixing Import Styles

**Bad:**
```python
import json
from pathlib import Path
import sys
from urllib import request  # Grouped inconsistently
import subprocess
```

**Good:**
```python
import json
import subprocess
import sys
from pathlib import Path
from urllib import request
```

### 5. Over-Engineering Small Scripts

**Avoid for ~130 lines:**
- Splitting into multiple files
- Abstract base classes
- Complex inheritance hierarchies
- Dependency injection frameworks
- Elaborate logging frameworks (beyond basic `print()`)

**Keep it simple:** Single file until it exceeds ~300-500 lines or requires packaging.

## Practical Example: Before and After

### Current n8n.py Structure (Simplified)

```python
#!/usr/bin/env python3
"""n8n Automations - Control script for n8n workflows."""

import json
import subprocess
import sys
import time
import urllib.request
import urllib.error
from pathlib import Path

DIR = Path(__file__).parent
CONTAINER = "n8n-automations"
WEBHOOK = "http://localhost:5678/webhook/claude-notify"


def docker_ready() -> bool:
    ...

def container_running() -> bool:
    ...

def cmd_start():
    ...

def cmd_stop():
    ...

def cmd_status():
    ...

def cmd_notify(message: str) -> bool:
    ...

def cmd_boot():
    ...

def main():
    ...

if __name__ == "__main__":
    main()
```

### Recommended Structure (With Improvements)

```python
#!/usr/bin/env python3
"""n8n Automations - Control script for n8n workflows.

Usage:
    python n8n.py <command> [args]

Commands:
    start       Start n8n container
    stop        Stop n8n container
    status      Show Docker and n8n status
    notify MSG  Send notification via webhook
    boot        Wait for Docker then start
    test        Send test notification
"""

import json
import subprocess
import sys
import time
from pathlib import Path
from urllib import error, request

# Configuration constants
DIR = Path(__file__).parent
CONTAINER = "n8n-automations"
WEBHOOK = "http://localhost:5678/webhook/claude-notify"
DOCKER_TIMEOUT = 10
BOOT_TIMEOUT = 120


# Helper functions (infrastructure)

def docker_ready() -> bool:
    """Return True if Docker daemon is running."""
    ...


def container_running() -> bool:
    """Return True if n8n container is currently running."""
    ...


# Command functions (user-facing CLI commands)

def cmd_boot():
    """Wait for Docker to start, then launch n8n."""
    ...


def cmd_notify(message: str) -> bool:
    """Send notification message to n8n webhook."""
    ...


def cmd_start():
    """Start the n8n Docker container."""
    ...


def cmd_status():
    """Display status of Docker daemon and n8n container."""
    ...


def cmd_stop():
    """Stop the n8n Docker container."""
    ...


# Main entry point

def main() -> int:
    """Parse command-line arguments and dispatch to command.

    Returns:
        Exit code (0 for success, 1 for error)
    """
    if len(sys.argv) < 2:
        print(__doc__)  # Print module docstring as usage
        return 1

    cmd = sys.argv[1].lower()

    if cmd == "start":
        return 0 if cmd_start() else 1
    elif cmd == "stop":
        cmd_stop()
        return 0
    elif cmd == "status":
        cmd_status()
        return 0
    elif cmd == "notify":
        if len(sys.argv) < 3:
            print("Usage: python n8n.py notify <message>", file=sys.stderr)
            return 1
        msg = " ".join(sys.argv[2:])
        return 0 if cmd_notify(msg) else 1
    elif cmd == "boot":
        return 0 if cmd_boot() else 1
    elif cmd == "test":
        return 0 if cmd_notify("Test notification - it works!") else 1
    else:
        print(f"Unknown command: {cmd}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
```

### Key Changes

1. **Enhanced module docstring** - Now serves as usage message
2. **Grouped imports** - urllib imports consolidated
3. **Added constants** - Timeouts extracted from code
4. **Section comments** - Clear separation of helpers, commands, main
5. **Alphabetized commands** - Easy to scan and locate
6. **Docstrings added** - One-liner for each function
7. **main() returns int** - Better for testing
8. **Consistent error output** - Uses stderr for errors
9. **Blank lines** - Clear visual separation between sections

## When to Split Into Multiple Files

Stay single-file until you hit these thresholds:

### Size Thresholds
- **~300 lines:** Consider splitting if natural boundaries exist
- **~500 lines:** Strongly recommend splitting
- **10+ commands:** Group into separate modules

### Complexity Indicators
- Shared utilities used by multiple scripts
- Commands that would benefit from separate files
- Need for unit testing individual components
- Want to import as library from other scripts

### Split Pattern for n8n.py (if it grows)

```
n8n_cli/
├── __init__.py
├── __main__.py          # Entry point (calls main())
├── commands/
│   ├── __init__.py
│   ├── start.py         # cmd_start()
│   ├── stop.py          # cmd_stop()
│   ├── notify.py        # cmd_notify()
│   └── status.py        # cmd_status()
├── helpers.py           # docker_ready(), container_running()
└── constants.py         # DIR, CONTAINER, WEBHOOK
```

**But for now:** Single file is perfect for ~130 lines.

## Summary: Quick Reference

### File Structure Checklist

```
✓ Shebang line (#!/usr/bin/env python3)
✓ Module docstring (usage message for CLIs)
✓ Imports (stdlib → third-party → local, grouped)
✓ Constants (UPPER_SNAKE_CASE, after imports)
✓ Helper functions (infrastructure utilities)
✓ Command functions (user-facing CLI commands)
✓ Main function (argument parsing and dispatch)
✓ Entry guard (if __name__ == "__main__": at bottom)
```

### Import Ordering

```python
# Standard library (alphabetical)
# blank line
# Third-party (alphabetical)
# blank line
# Local (alphabetical)
```

### Function Grouping

```python
# Helpers (by dependency or alphabetical)
def helper_a():
def helper_b():

# Commands (by feature or alphabetical)
def cmd_action1():
def cmd_action2():

# Main
def main():
```

### Docstring Template

```python
def function_name(arg: type) -> return_type:
    """One-line summary ending with period.

    Extended description if needed (after blank line).

    Args:
        arg: Description of argument

    Returns:
        Description of return value
    """
```

### Constants

- **Location:** After imports, before functions
- **Naming:** UPPER_SNAKE_CASE
- **Use for:** Config values, URLs, magic strings used multiple times
- **Avoid for:** Single-use literals, derived values

## Confidence Assessment

| Aspect | Confidence | Source |
|--------|-----------|---------|
| File structure order | HIGH | PEP 8, PEP 257 (official) |
| Import organization | HIGH | PEP 8 (official) |
| Constant placement | HIGH | PEP 8 (official) |
| Docstring conventions | HIGH | PEP 257 (official) |
| Function grouping | MEDIUM | Community best practices |
| Helper naming | HIGH | PEP 8, community consensus |

## Sources

### Official Python Documentation
- [PEP 8 – Style Guide for Python Code](https://peps.python.org/pep-0008/)
- [PEP 257 – Docstring Conventions](https://peps.python.org/pep-0257/)
- [__main__ — Top-level code environment](https://docs.python.org/3/library/__main__.html)

### Best Practice Guides
- [How Can You Structure Your Python Script? – Real Python](https://realpython.com/python-script-structure/)
- [Defining Main Functions in Python – Real Python](https://realpython.com/python-main-function/)
- [What Does if __name__ == "__main__" Do in Python? – Real Python](https://realpython.com/if-name-main-python/)
- [Good coding practices - Writing scripts the "right" way — Geo-Python](https://geo-python.github.io/site/notebooks/L4/writing-scripts.html)

### CLI-Specific Guidance
- [Best Practices for Structuring a Python CLI Application | Medium](https://medium.com/@ernestwinata/best-practices-for-structuring-a-python-cli-application-1bc8f8a57369)
- [Command-line Applications — The Hitchhiker's Guide to Python](https://docs.python-guide.org/scenarios/cli/)
- [Creating and packaging command-line tools - Python Packaging](https://packaging.python.org/en/latest/guides/creating-command-line-tools/)

### Code Organization
- [Python Pro Tips: Organizing with Helper Functions | Medium](https://medium.com/@ryk.kiel/python-pro-tips-organizing-and-simplifying-your-codebase-with-utilities-and-helper-functions-6a344d6a1873)
- [OOP in Python, part 9: Helper methods](https://mostlypython.substack.com/p/oop-in-python-part-9-helper-methods)

### Naming Conventions
- [Single and Double Underscores in Python Names – Real Python](https://realpython.com/python-double-underscore/)
- [Python Function Naming Conventions](https://llego.dev/posts/python-function-naming-conventions-best-practices/)

### Import Organization
- [imports | Python Best Practices – Real Python](https://realpython.com/ref/best-practices/imports/)
- [PEP8 rules for Imports](https://riptutorial.com/python/example/11956/pep8-rules-for-imports)
