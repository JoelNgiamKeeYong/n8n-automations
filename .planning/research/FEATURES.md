# Python CLI Patterns Research: n8n Automation Control

**Domain:** Small Python CLI Script (~140 lines)
**Researched:** 2026-02-04
**Overall confidence:** HIGH

## Executive Summary

This research examines common patterns for small Python CLI applications, specifically focused on refactoring an existing 140-line n8n automation control script. The script uses an if/elif chain for command dispatch (start, stop, status, notify, boot, test) and returns exit codes 0 or 1.

**Key recommendation:** For a script of this size, the current approach is largely appropriate, but specific improvements can be made to error handling, command dispatch, and output formatting without over-engineering.

---

## 1. Command Dispatch Patterns

### Current State: If/Elif Chain
Your script currently uses:
```python
if cmd == "start":
    sys.exit(0 if cmd_start() else 1)
elif cmd == "stop":
    cmd_stop()
elif cmd == "status":
    cmd_status()
# ...etc
```

### Pattern Comparison

#### Option A: Keep If/Elif (Simple Scripts)
**When to use:** 3-8 commands, no subcommands, no complex argument parsing

**Pros:**
- Zero dependencies
- Immediately readable
- Fast for small number of commands
- No abstraction overhead

**Cons:**
- Becomes verbose past ~8 commands
- Harder to add command metadata (help text, aliases)
- Manual help message maintenance

**Verdict for your script:** ✅ **Appropriate** - You have 6 commands with no subcommands

#### Option B: Dictionary Dispatch
**When to use:** 8+ commands, dynamic command registration, or cleaner extensibility needed

**Before (if/elif):**
```python
if cmd == "start":
    sys.exit(0 if cmd_start() else 1)
elif cmd == "stop":
    cmd_stop()
elif cmd == "status":
    cmd_status()
```

**After (dictionary dispatch):**
```python
COMMANDS = {
    "start": cmd_start,
    "stop": cmd_stop,
    "status": cmd_status,
    "notify": cmd_notify,
    "boot": cmd_boot,
    "test": lambda: cmd_notify("Test notification - it works!")
}

def main():
    if len(sys.argv) < 2:
        print_usage()
        sys.exit(1)

    cmd = sys.argv[1].lower()
    handler = COMMANDS.get(cmd)

    if handler is None:
        print(f"Unknown command: {cmd}", file=sys.stderr)
        sys.exit(1)

    # Handle special argument requirements
    if cmd == "notify" and len(sys.argv) < 3:
        print("Usage: python n8n.py notify <message>", file=sys.stderr)
        sys.exit(1)

    result = handler()
    sys.exit(0 if result else 1)
```

**Pros:**
- Easier to add new commands (just add to dict)
- Can build dynamic help from dict keys
- Better for testing (can mock dispatch table)
- Slightly faster for many commands (O(1) lookup)

**Cons:**
- More abstraction for small script
- Harder to see control flow at a glance
- Still need special handling for commands with different signatures

**Verdict for your script:** ⚠️ **Optional improvement** - Would be cleaner but not necessary at 6 commands

#### Option C: argparse with Subparsers
**When to use:** Complex arguments, subcommands with their own options, need --help generation

**Example:**
```python
import argparse

def main():
    parser = argparse.ArgumentParser(description="n8n Automations Control")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # start command
    subparsers.add_parser("start", help="Start n8n container")

    # notify command with argument
    notify_parser = subparsers.add_parser("notify", help="Send notification")
    notify_parser.add_argument("message", help="Message to send")

    args = parser.parse_args()

    if args.command == "start":
        sys.exit(0 if cmd_start() else 1)
    # ...etc
```

**Pros:**
- Automatic --help generation
- Built-in type validation
- Standard library (no dependencies)
- Professional CLI feel

**Cons:**
- ~20-30 lines of boilerplate for 6 commands
- Overkill for simple positional commands
- Less intuitive than direct sys.argv for simple cases

**Verdict for your script:** ❌ **Over-engineering** - Too much setup for this size script

### Recommendation: Hybrid Approach

For your 140-line script, I recommend a **lightweight dictionary dispatch** that maintains simplicity:

```python
def main():
    COMMANDS = {
        "start": (cmd_start, "Start n8n container", True),  # returns bool
        "stop": (cmd_stop, "Stop n8n container", False),
        "status": (cmd_status, "Show status", False),
        "notify": (cmd_notify, "Send notification <message>", True),
        "boot": (cmd_boot, "Boot and start n8n", True),
        "test": (lambda: cmd_notify("Test notification - it works!"), "Test webhook", True)
    }

    if len(sys.argv) < 2:
        print("Usage: python n8n.py <command> [args]")
        print("\nCommands:")
        for name, (_, desc, _) in COMMANDS.items():
            print(f"  {name:10} {desc}")
        sys.exit(1)

    cmd = sys.argv[1].lower()

    if cmd not in COMMANDS:
        print(f"Error: Unknown command '{cmd}'", file=sys.stderr)
        print(f"Run 'python n8n.py' for usage", file=sys.stderr)
        sys.exit(1)

    handler, _, exits_on_failure = COMMANDS[cmd]

    # Special handling for notify command
    if cmd == "notify":
        if len(sys.argv) < 3:
            print("Usage: python n8n.py notify <message>", file=sys.stderr)
            sys.exit(1)
        msg = " ".join(sys.argv[2:])
        result = handler(msg)
    else:
        result = handler()

    if exits_on_failure and not result:
        sys.exit(1)
```

**Why this works:**
- Only ~15 lines more than current approach
- Easy to add new commands
- Self-documenting help message
- Maintains simplicity
- No external dependencies

---

## 2. Error Message Formatting

### Current State
```python
print("Docker is not running!")  # stdout
print(f"Error: {e}", file=sys.stderr)  # stderr
```

### Best Practices

#### Principle: stdout vs stderr

**Use stdout for:**
- Normal program output
- Status messages the user requested
- Data the user might pipe to another command

**Use stderr for:**
- Error messages
- Warning messages
- Diagnostic information
- Progress indicators (that shouldn't be piped)

#### Pattern A: Simple Print Statements (Current)

**When to use:** Scripts with few error cases, no need for color/formatting

```python
# Good - clear error to stderr
print("Error: Docker is not running!", file=sys.stderr)

# Good - success to stdout
print("Started at http://localhost:5678")

# Good - status to stdout
print("Docker: Running")
```

**Pros:**
- Zero dependencies
- Works everywhere
- Easy to redirect in shell

**Cons:**
- All errors look the same
- No visual hierarchy
- Hard to distinguish error types

**Verdict:** ✅ **Appropriate for your script**

#### Pattern B: Prefix-Based Formatting

**When to use:** Want visual distinction without dependencies

```python
def print_error(msg):
    print(f"ERROR: {msg}", file=sys.stderr)

def print_warning(msg):
    print(f"WARNING: {msg}", file=sys.stderr)

def print_success(msg):
    print(f"✓ {msg}")

def print_info(msg):
    print(f"ℹ {msg}")

# Usage
print_error("Docker is not running!")
print_success("Started at http://localhost:5678")
print_info("Waiting for Docker...")
```

**Pros:**
- Visual distinction
- Still plain text
- No dependencies
- Cross-platform

**Cons:**
- Unicode symbols may not render on all terminals
- No color

**Verdict:** ✅ **Good incremental improvement**

#### Pattern C: ANSI Color Codes

**When to use:** Want color without dependencies, target Unix-like systems

```python
class Colors:
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'

def print_error(msg):
    print(f"{Colors.RED}Error: {msg}{Colors.RESET}", file=sys.stderr)

def print_success(msg):
    print(f"{Colors.GREEN}✓ {msg}{Colors.RESET}")

# Usage
print_error("Docker is not running!")
print_success("Started at http://localhost:5678")
```

**Pros:**
- Color output
- No dependencies
- Works on Linux/Mac

**Cons:**
- Breaks on Windows without colorama
- ANSI codes visible if redirected
- Need to check terminal support

**Verdict:** ⚠️ **Use with terminal detection**

#### Pattern D: Rich Library (Third-party)

**When to use:** Professional output, progress bars, tables, willing to add dependency

```python
from rich.console import Console

console = Console()

console.print("[red]Error:[/red] Docker is not running!", file=sys.stderr)
console.print("[green]✓[/green] Started at http://localhost:5678")
```

**Pros:**
- Beautiful output
- Handles terminal detection
- Many formatting options
- Progress bars, tables, etc.

**Cons:**
- External dependency
- Overkill for simple script
- Adds ~1MB to package

**Verdict:** ❌ **Over-engineering for your script**

### Recommended Approach for Your Script

**Use prefix-based formatting with stderr separation:**

```python
# Add to top of script
def print_error(msg):
    """Print error message to stderr."""
    print(f"Error: {msg}", file=sys.stderr)

def print_success(msg):
    """Print success message to stdout."""
    print(f"✓ {msg}")

def print_status(label, value):
    """Print status line to stdout."""
    print(f"{label}: {value}")

# Refactor existing functions
def cmd_start():
    if not docker_ready():
        print_error("Docker is not running!")
        return False
    if container_running():
        print_status("n8n", "Already running at http://localhost:5678")
        return True
    print("Starting n8n...")
    r = subprocess.run(["docker-compose", "up", "-d"], cwd=DIR, capture_output=True, text=True)
    if r.returncode == 0:
        print_success("Started at http://localhost:5678")
        return True
    print_error(f"Failed to start: {r.stderr.strip()}")
    return False
```

**Why this works:**
- Consistent formatting
- Proper stream separation
- No dependencies
- Easy to extend later (add color if needed)
- ~10 lines of helper functions

---

## 3. Return Code Conventions

### Current State
```python
return True   # success
return False  # failure
sys.exit(0)   # success
sys.exit(1)   # failure
```

### Best Practices

#### Exit Code Standards

| Code | Meaning | When to Use |
|------|---------|-------------|
| **0** | Success | Command completed successfully |
| **1** | General failure | Command failed (default error) |
| **2** | Misuse of command | Wrong arguments, invalid usage |
| **127** | Command not found | Internal: subprocess command missing |
| **130** | Terminated by Ctrl+C | User interrupted |

Source: [Linux exit code conventions](https://tldp.org/LDP/abs/html/exitcodes.html)

#### Pattern A: Boolean Returns (Current)

**Your current pattern:**
```python
def cmd_start():
    if not docker_ready():
        print("Docker is not running!")
        return False  # failure
    # ...
    return True  # success

# In main()
sys.exit(0 if cmd_start() else 1)
```

**Pros:**
- Clean boolean semantics
- Testable (can assert True/False)
- Separates logic from exit codes

**Cons:**
- Can only represent success/failure (no nuanced codes)
- Need to remember False = 1, True = 0

**Verdict:** ✅ **Good for your script** - Simple commands, binary outcomes

#### Pattern B: Direct Exit Codes

**Alternative approach:**
```python
def cmd_start():
    if not docker_ready():
        print("Docker is not running!", file=sys.stderr)
        return 1  # failure
    # ...
    return 0  # success

# In main()
sys.exit(cmd_start())
```

**Pros:**
- Exit codes explicit
- Can return different error codes (1, 2, etc.)
- Direct mapping to sys.exit()

**Cons:**
- Less idiomatic Python (not boolean)
- Harder to test (need to check numeric values)
- Easy to confuse 0=success

**Verdict:** ⚠️ **Use only if you need multiple error codes**

#### Pattern C: Raise Exceptions

**Exception-based approach:**
```python
class DockerNotRunningError(Exception):
    """Docker is not running."""
    exit_code = 1

def cmd_start():
    if not docker_ready():
        raise DockerNotRunningError("Docker is not running!")
    # ...

# In main()
try:
    cmd_start()
    sys.exit(0)
except DockerNotRunningError as e:
    print(f"Error: {e}", file=sys.stderr)
    sys.exit(e.exit_code)
```

**Pros:**
- Pythonic error handling
- Can attach metadata to exceptions
- Separates success path from error handling
- Easy to test (can assert raises)

**Cons:**
- More boilerplate for simple script
- Exceptions are for exceptional cases (not control flow)
- Need try/except in main()

**Verdict:** ❌ **Over-engineering for your script**

### Recommended Approach

**Keep your current boolean pattern, but be consistent:**

```python
def cmd_start() -> bool:
    """Start n8n container.

    Returns:
        bool: True if started successfully, False otherwise.
    """
    if not docker_ready():
        print_error("Docker is not running!")
        return False
    # ...
    return True

def main():
    # ...
    if cmd == "start":
        success = cmd_start()
        sys.exit(0 if success else 1)
```

**Why this works:**
- Clear success/failure semantics
- Testable without mocking sys.exit
- Consistent across all commands
- Type hints document the contract

**Special cases to handle:**

```python
def main():
    try:
        # ... command dispatch ...
    except KeyboardInterrupt:
        print("\nInterrupted", file=sys.stderr)
        sys.exit(130)  # Standard Ctrl+C exit code
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)
```

---

## 4. Output Formatting (stdout vs stderr)

### Current State
Your script mixes stdout and stderr appropriately in most places:

```python
print("Started at http://localhost:5678")  # stdout - good
print(f"Error: {e}", file=sys.stderr)     # stderr - good
```

### Best Practices

#### Principle: Stream Purpose

| Stream | Purpose | Examples |
|--------|---------|----------|
| **stdout** | Program output, data | Status messages, URLs, success confirmations |
| **stderr** | Diagnostics, errors | Error messages, warnings, progress indicators |

#### Pattern Examples

**Status Commands → stdout**
```python
def cmd_status():
    if not docker_ready():
        print("Docker: NOT RUNNING")  # stdout - this is the answer to "what's the status?"
        return
    print("Docker: Running")  # stdout
    if container_running():
        print("n8n: Running at http://localhost:5678")  # stdout
    else:
        print("n8n: Not running")  # stdout
```

**Errors → stderr**
```python
def cmd_notify(message: str) -> bool:
    try:
        # ...
        return True
    except urllib.error.URLError:
        print("Error: n8n not running?", file=sys.stderr)  # stderr - error
        return False
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)  # stderr - error
        return False
```

**Progress → stderr (so it doesn't pollute piped output)**
```python
def cmd_boot():
    print("Waiting for Docker...", end="", flush=True, file=sys.stderr)  # stderr - progress
    for _ in range(120):
        if docker_ready():
            print(" Ready!", file=sys.stderr)  # stderr - progress
            time.sleep(2)
            return cmd_start()
        print(".", end="", flush=True, file=sys.stderr)  # stderr - progress
        time.sleep(1)
    print(" Timeout!", file=sys.stderr)  # stderr - error
    return False
```

### Why This Matters

**Use case: Scripting**
```bash
# Get just the n8n URL without progress messages
python n8n.py start | grep "http://"

# Capture errors separately
python n8n.py start 2> errors.log

# Silent mode (hide progress, keep errors)
python n8n.py boot > /dev/null
```

### Current Assessment

Your script already follows this correctly:
- ✅ Success messages to stdout
- ✅ Errors to stderr
- ✅ Status output to stdout
- ⚠️ `cmd_boot()` progress dots to stdout (should be stderr)

**Recommended fix:**
```python
def cmd_boot():
    """Wait for Docker and start n8n (for Windows startup)."""
    print("Waiting for Docker...", end="", flush=True, file=sys.stderr)  # changed
    for _ in range(120):
        if docker_ready():
            print(" Ready!", file=sys.stderr)  # changed
            time.sleep(2)
            return cmd_start()
        print(".", end="", flush=True, file=sys.stderr)  # changed
        time.sleep(1)
    print(" Timeout!", file=sys.stderr)  # changed
    return False
```

---

## Summary: Concrete Recommendations

For your 140-line n8n automation script, here's what to do:

### 1. Command Dispatch
**Status:** Current if/elif is fine, but dictionary would be cleaner

**Action:**
- ✅ **Keep if/elif** - You only have 6 commands
- OR ⭐ **Use lightweight dictionary** - Slightly cleaner, easier to extend

**Lines added:** 0 (keep current) or ~15 (dictionary)

### 2. Error Formatting
**Status:** Basic prints are functional but inconsistent

**Action:**
- ⭐ **Add helper functions** - `print_error()`, `print_success()`, `print_status()`
- ✅ **Keep plain text** - No color dependencies needed

**Lines added:** ~10

### 3. Return Codes
**Status:** Current boolean pattern is good

**Action:**
- ✅ **Keep boolean returns** - `True` = success, `False` = failure
- ⭐ **Add type hints** - `def cmd_start() -> bool:`
- ⭐ **Add KeyboardInterrupt handler** - Clean Ctrl+C exit

**Lines added:** ~5

### 4. Output Streams
**Status:** Mostly correct, minor fix needed

**Action:**
- ⭐ **Fix `cmd_boot()` progress** - Send to stderr instead of stdout
- ✅ **Keep current error handling** - Already uses stderr correctly

**Lines added:** 0 (just change `file=sys.stderr`)

### Total Impact
- **Minimal changes:** ~0-5 lines
- **Recommended changes:** ~20-30 lines
- **Script would grow to:** ~150-170 lines
- **Complexity:** Stays simple, improves clarity

### What NOT to Do
- ❌ Don't add argparse - Overkill for 6 commands
- ❌ Don't add Rich - External dependency, not needed
- ❌ Don't use exception-based control flow - Too complex
- ❌ Don't add logging module - Print statements are fine

---

## Before/After Example

### Before (Current)
```python
def main():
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
    # ...
    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)
```

### After (Recommended)
```python
# Add helper functions
def print_error(msg):
    print(f"Error: {msg}", file=sys.stderr)

def print_success(msg):
    print(f"✓ {msg}")

# Use dictionary dispatch
COMMANDS = {
    "start": (cmd_start, "Start n8n container"),
    "stop": (cmd_stop, "Stop n8n container"),
    "status": (cmd_status, "Show status"),
    "notify": (cmd_notify, "Send notification <message>"),
    "boot": (cmd_boot, "Boot and start n8n"),
    "test": (lambda: cmd_notify("Test notification - it works!"), "Test webhook")
}

def main():
    if len(sys.argv) < 2:
        print("Usage: python n8n.py <command> [args]")
        print("\nCommands:")
        for name, (_, desc) in COMMANDS.items():
            print(f"  {name:10} {desc}")
        sys.exit(1)

    cmd = sys.argv[1].lower()

    if cmd not in COMMANDS:
        print_error(f"Unknown command '{cmd}'")
        print("Run 'python n8n.py' for usage", file=sys.stderr)
        sys.exit(1)

    handler, _ = COMMANDS[cmd]

    try:
        if cmd == "notify":
            if len(sys.argv) < 3:
                print_error("Missing required argument: message")
                sys.exit(2)
            msg = " ".join(sys.argv[2:])
            result = handler(msg)
        else:
            result = handler()

        # Commands that return bool exit with their status
        if isinstance(result, bool):
            sys.exit(0 if result else 1)

    except KeyboardInterrupt:
        print("\nInterrupted", file=sys.stderr)
        sys.exit(130)
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        sys.exit(1)
```

**Changes:**
- +10 lines: Helper functions
- +5 lines: Command dictionary
- +5 lines: Better error handling
- +3 lines: Exception handling
- **Total: ~23 lines added** (140 → 163 lines)

**Benefits:**
- Clearer error messages
- Easier to add commands
- Better exit code handling
- Consistent formatting

---

## Sources

### Command Dispatch Patterns
- [Dictionary Dispatch Pattern in Python - Martin Heinz](https://martinheinz.dev/blog/90)
- [The Python dictionary dispatch pattern - Hacker News](https://news.ycombinator.com/item?id=37271162)
- [Building a Python CLI with the Command Pattern - Medium](https://python.plainenglish.io/building-a-python-command-line-interface-cli-with-the-command-pattern-f531b5d2a0fa)
- [CLI Design Patterns Guide](https://cli-guide.readthedocs.io/en/latest/design/patterns.html)

### Error Handling & Exit Codes
- [Python Errors and Exceptions - Official Docs](https://docs.python.org/3/tutorial/errors.html)
- [The Ultimate Guide to Error Handling in Python - Miguel Grinberg](https://blog.miguelgrinberg.com/post/the-ultimate-guide-to-error-handling-in-python)
- [Python Return Code Mastery](https://eresources.blog/python-return-code-mastery-decode-errors)
- [Best practices for exit codes - Chris Down](https://chrisdown.name/2013/11/03/exit-code-best-practises.html)
- [Controlling Python Exit Codes - Henry Leach](https://henryleach.com/2025/02/controlling-python-exit-codes-and-shell-scripts/)

### stdout/stderr Conventions
- [Python Logging HOWTO - Official Docs](https://docs.python.org/3/howto/logging.html)
- [How and when to use stdout and stderr - Julien Harbulot](https://julienharbulot.com/python-cli-streams.html)
- [Python Logging: stderr to stdout - Medium](https://medium.com/@life-is-short-so-enjoy-it/python-exploring-python-logging-redirecting-logs-from-stderr-to-stdout-0191a60918c9)

### CLI Libraries Comparison
- [Click vs argparse - Python Snacks](https://www.pythonsnacks.com/p/click-vs-argparse-python)
- [Navigating the CLI Landscape: argparse, click, and typer - Medium](https://medium.com/@mohd_nass/navigating-the-cli-landscape-in-python-a-comparative-study-of-argparse-click-and-typer-480ebbb7172f)
- [Python argparse vs sys.argv - note.nkmk.me](https://note.nkmk.me/en/python-command-line-arguments/)
- [Command Line Arguments in Python - Codecademy](https://www.codecademy.com/article/command-line-arguments-in-python)

### Formatting Libraries
- [Rich - Terminal Formatting Library - GitHub](https://github.com/Textualize/rich)
- [Customize CLI with Rich - Medium](https://medium.com/@mohammad.el.prince93/customize-your-cli-terminal-formatting-with-the-rich-library-cb7f4f4b1f64)

---

## Research Confidence

| Area | Confidence | Notes |
|------|------------|-------|
| Command Dispatch | **HIGH** | Multiple authoritative sources, clear patterns for small CLIs |
| Error Formatting | **HIGH** | Official Python docs + community best practices |
| Return Codes | **HIGH** | POSIX standards + Python documentation |
| Output Streams | **HIGH** | Official Python logging docs + Unix conventions |

All recommendations are sized appropriately for a 140-line script. Avoided enterprise patterns (click, typer, rich, logging module) that would be overkill.
