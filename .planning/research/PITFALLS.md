# Python CLI Refactoring Pitfalls

**Domain:** Python CLI script refactoring (n8n automation control)
**Researched:** 2026-02-04
**Context:** Refactoring ~140 line script using subprocess.run, urllib.request, bare except clauses, sys.exit
**Confidence:** HIGH (verified with official docs and multiple authoritative sources)

## Critical Pitfalls

Mistakes that cause rewrites, behavior changes, or major issues.

### Pitfall 1: Bare Except Breaking System Signals

**What goes wrong:** Refactoring `except:` to `except Exception:` changes behavior in subtle but critical ways.

**Why it happens:** Developers follow linting warnings (Pylint W0702) that suggest replacing bare except with `except Exception:`, but this is NOT semantically equivalent.

**Consequences:**
- `except:` catches ALL exceptions including `KeyboardInterrupt` (Ctrl+C) and `SystemExit`
- `except Exception:` does NOT catch `KeyboardInterrupt` or `SystemExit` (they inherit from `BaseException`)
- Your script's behavior when users hit Ctrl+C will change
- Cleanup handlers may not trigger in the same conditions

**Detection:**
```python
# Current code (lines 21-22, 32-33 in n8n.py):
try:
    subprocess.run(["docker", "info"], ...)
except:  # Catches EVERYTHING
    return False

# After incorrect refactoring:
except Exception:  # Misses KeyboardInterrupt, SystemExit
    return False
```

**Prevention:**
1. **Determine intent**: What SHOULD be caught?
   - For cleanup/logging: Use `except:` + bare `raise` to re-throw
   - For error recovery: Use `except Exception:` (explicit)
   - For all exceptions: Use `except BaseException:` (explicit)

2. **Test with signals**: Run script and hit Ctrl+C before/after refactoring

3. **Preserve semantics**: If changing from bare except, use `except BaseException:` not `except Exception:`

**Current script impact:**
- Lines 21-22, 32-33: Functions return False on ANY exception (including Ctrl+C)
- This is intentional fallback behavior - preserve it with `except BaseException:` or specific exceptions

**Correct refactoring:**
```python
# Option 1: Be explicit about catching everything
try:
    subprocess.run(["docker", "info"], capture_output=True, timeout=10)
    return True
except BaseException:  # Explicit: catches ALL exceptions
    return False

# Option 2: Catch only expected exceptions (PREFERRED)
try:
    subprocess.run(["docker", "info"], capture_output=True, timeout=10)
    return True
except (subprocess.SubprocessError, OSError, subprocess.TimeoutExpired):
    return False
```

**References:**
- [PEP 760: No More Bare Excepts](https://peps.python.org/pep-0760/)
- [Pylint issue #4807: bare-except tricks developers](https://github.com/PyCQA/pylint/issues/4807)

---

### Pitfall 2: Missing check=True Changes Error Handling

**What goes wrong:** subprocess.run() doesn't raise exceptions on command failures by default, silently ignoring errors.

**Why it happens:** Developers assume subprocess.run() behaves like older subprocess functions that raised on errors.

**Consequences:**
- Command failures return `CompletedProcess` with `returncode != 0`
- No exception raised, code continues executing
- Leads to "silent failures" where errors go unnoticed
- Refactoring without check=True preserves buggy behavior

**Detection:**
```python
# Current code (line 44):
r = subprocess.run(["docker-compose", "up", "-d"], cwd=DIR, capture_output=True, text=True)
if r.returncode == 0:  # Manual check required
    print("Started at http://localhost:5678")
    return True
```

**Prevention:**
1. **Add check=True** when you want exceptions on failures:
```python
try:
    subprocess.run(["cmd"], check=True)
except subprocess.CalledProcessError as e:
    print(f"Command failed: {e.returncode}")
```

2. **Keep manual checks** when you need custom error handling:
```python
r = subprocess.run(["cmd"], capture_output=True)
if r.returncode == 0:
    # success path
else:
    # custom error handling
```

3. **Document the choice**: Add comment explaining why check=True is/isn't used

**Current script decision:**
- `cmd_start()` (line 44): Correctly uses manual returncode checking - preserve this pattern
- `docker_ready()`, `container_running()`: Return False on failure - could use check=True with try/except instead

**Refactoring recommendation:**
```python
# Current pattern (explicit control):
def docker_ready() -> bool:
    try:
        subprocess.run(["docker", "info"], capture_output=True, timeout=10)
        return True
    except BaseException:
        return False

# Alternative with check=True (more idiomatic):
def docker_ready() -> bool:
    try:
        subprocess.run(["docker", "info"], capture_output=True, timeout=10, check=True)
        return True
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError):
        return False
```

**References:**
- [subprocess documentation](https://docs.python.org/3/library/subprocess.html)
- [Best Practices for subprocess.run](https://www.machinet.net/tutorial-eng/best-practices-for-python-subprocess-run-in-real-world-applications)

---

### Pitfall 3: Text Encoding Defaults Break on Non-UTF-8 Systems

**What goes wrong:** Using `text=True` without explicit encoding relies on system defaults, causing breakage on Windows with different code pages.

**Why it happens:**
- subprocess defaults to `locale.getpreferredencoding()`
- On Windows, this may be cp1252, cp850, or other code pages
- Docker/subprocess output is often UTF-8 regardless of system locale
- Mismatch causes `UnicodeDecodeError` on refactored code

**Consequences:**
- Code works on developer's system (UTF-8 locale)
- Fails on Windows systems with different locales
- Users see: `UnicodeDecodeError: 'charmap' codec can't decode byte 0x9d`
- Intermittent failures depending on subprocess output content

**Detection:**
```python
# Current code (lines 29, 44) - RISKY:
r = subprocess.run(["docker", "ps", ...], capture_output=True, text=True, timeout=10)
# Uses system default encoding (might not be UTF-8)
```

**Prevention:**
1. **Always specify encoding explicitly**:
```python
r = subprocess.run(
    ["docker", "ps", "-q", "-f", f"name={CONTAINER}"],
    capture_output=True,
    encoding="utf-8",  # Explicit encoding
    timeout=10
)
```

2. **Handle encoding errors gracefully**:
```python
r = subprocess.run(
    ["cmd"],
    capture_output=True,
    encoding="utf-8",
    errors="replace"  # Replace unencodable chars instead of crashing
)
```

3. **Use bytes when encoding is uncertain**:
```python
r = subprocess.run(["cmd"], capture_output=True)
output = r.stdout.decode("utf-8", errors="replace")
```

**Current script impact:**
- Lines 29, 44: Using `text=True` without encoding
- Docker commands typically output UTF-8
- Add explicit `encoding="utf-8"` to prevent Windows locale issues

**Correct refactoring:**
```python
def container_running() -> bool:
    try:
        r = subprocess.run(
            ["docker", "ps", "-q", "-f", f"name={CONTAINER}"],
            capture_output=True,
            encoding="utf-8",  # CRITICAL: Make encoding explicit
            errors="replace",
            timeout=10
        )
        return bool(r.stdout.strip())
    except BaseException:
        return False
```

**References:**
- [subprocess encoding issues on Windows](https://github.com/python/cpython/issues/105312)
- [subprocess documentation on text mode](https://docs.python.org/3/library/subprocess.html)

---

### Pitfall 4: sys.exit() vs return in main()

**What goes wrong:** Mixing sys.exit() calls and return statements in main() creates inconsistent exit code behavior.

**Why it happens:** Developers are unsure when to use sys.exit() vs return, leading to mixed patterns.

**Consequences:**
- `return` from main() when called via subprocess doesn't set shell exit code
- Scripts in CI/CD pipelines report success (exit 0) even after failures
- Automation tools misinterpret script success/failure
- Testing becomes complex (need to catch SystemExit vs checking return values)

**Detection:**
```python
# Current code inconsistency:
def main():
    if cmd == "start":
        sys.exit(0 if cmd_start() else 1)  # Uses sys.exit
    elif cmd == "stop":
        cmd_stop()  # Implicit return None, exit code 0
    elif cmd == "status":
        cmd_status()  # Implicit return None, exit code 0
```

**Prevention:**
1. **Be consistent**: Either always use sys.exit() OR always return from main() + sys.exit(main())

2. **Understand the difference**:
   - `sys.exit(n)`: Raises SystemExit(n), sets process exit code
   - `return n` from main(): Only sets exit code if `sys.exit(main())` wrapper exists
   - Implicit return (no return): Returns None, exit code 0

3. **Testing implications**:
```python
# With sys.exit() - must catch exception:
def test_main_failure():
    with pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code == 1

# With return - simpler testing:
def test_main_failure():
    assert main() == 1
```

**Current script issues:**
- Lines 102, 107, 115, 117, 119, 121, 124: sys.exit() used
- Lines 109, 111: Implicit return (falls through, returns None, exit 0)
- Inconsistent: stop/status commands always exit 0 regardless of outcome

**Correct refactoring (Option A - all sys.exit):**
```python
def main():
    if len(sys.argv) < 2:
        print("Usage: python n8n.py <command> [args]")
        sys.exit(1)

    cmd = sys.argv[1].lower()

    if cmd == "start":
        sys.exit(0 if cmd_start() else 1)
    elif cmd == "stop":
        cmd_stop()
        sys.exit(0)  # Explicit exit
    elif cmd == "status":
        cmd_status()
        sys.exit(0)  # Explicit exit
    # ... etc
```

**Correct refactoring (Option B - return everywhere, PREFERRED for testing):**
```python
def main() -> int:
    """Return exit code."""
    if len(sys.argv) < 2:
        print("Usage: python n8n.py <command> [args]")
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
    # ... etc

if __name__ == "__main__":
    sys.exit(main())  # Single sys.exit point
```

**Testing benefit of Option B:**
```python
# Easy to test without SystemExit handling:
def test_start_command():
    with patch('sys.argv', ['n8n.py', 'start']):
        exit_code = main()  # No exception to catch
        assert exit_code == 0
```

**References:**
- [Return vs sys.exit() discussion](https://discuss.python.org/t/return-vs-sys-exit/45098)
- [consider-using-sys-exit Pylint rule](https://pylint.readthedocs.io/en/stable/user_guide/messages/refactor/consider-using-sys-exit.html)

---

## Moderate Pitfalls

Mistakes that cause delays or technical debt.

### Pitfall 5: Type Hints Breaking Duck Typing

**What goes wrong:** Adding overly restrictive type hints breaks flexible Python code that relied on duck typing.

**Why it happens:** Developers add type hints mechanically without understanding how the code is actually called.

**Consequences:**
- Code that accepted any iterable now only accepts list
- Functions that worked with string-like objects now require str
- Type checkers reject valid usage patterns
- Breaks backward compatibility if code is used as library

**Prevention:**
1. **Use abstract types for parameters**:
```python
# Bad: Too restrictive
def process_items(items: list[str]) -> None:
    for item in items:
        print(item)

# Good: Accepts any iterable
from collections.abc import Iterable
def process_items(items: Iterable[str]) -> None:
    for item in items:
        print(item)
```

2. **Use concrete types for returns**:
```python
# Good: Caller knows exactly what they get
def get_items() -> list[str]:
    return ["a", "b", "c"]
```

3. **Use protocols for duck-typed interfaces**:
```python
from typing import Protocol

class Executable(Protocol):
    def execute(self) -> bool: ...

def run_command(cmd: Executable) -> bool:
    return cmd.execute()
```

**Current script refactoring:**
```python
# Before type hints:
def cmd_notify(message):
    # Works with str, bytes, any __str__ object
    data = json.dumps({"message": message}).encode("utf-8")

# Bad refactoring:
def cmd_notify(message: str) -> bool:  # Breaks if passed non-str

# Good refactoring:
def cmd_notify(message: object) -> bool:  # Accept anything
    # json.dumps will handle conversion
    data = json.dumps({"message": message}).encode("utf-8")
```

**References:**
- [Typing Best Practices](https://typing.python.org/en/latest/reference/best_practices.html)
- [Python Type Hints Guide](https://betterstack.com/community/guides/scaling-python/python-type-hints/)

---

### Pitfall 6: subprocess Timeout Doesn't Kill Process

**What goes wrong:** Setting timeout on subprocess.run() raises TimeoutExpired but leaves the process running.

**Why it happens:** Developers assume timeout automatically terminates the subprocess.

**Consequences:**
- Zombie processes accumulate
- Resource leaks (memory, file handles)
- Subsequent commands may fail (port already bound, file locked)
- System slowdown from runaway processes

**Detection:**
```python
# Current code (lines 19, 29):
subprocess.run(["docker", "info"], capture_output=True, timeout=10)
# If timeout occurs, exception raised but process keeps running
```

**Prevention:**
1. **Use timeout with Popen for manual cleanup**:
```python
import signal

def docker_ready() -> bool:
    try:
        proc = subprocess.Popen(
            ["docker", "info"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        proc.communicate(timeout=10)
        return proc.returncode == 0
    except subprocess.TimeoutExpired:
        proc.kill()  # Explicitly kill
        proc.wait()  # Wait for termination
        return False
```

2. **Document timeout behavior**:
```python
def docker_ready() -> bool:
    """Check if Docker daemon is running.

    Returns False on timeout (process is killed automatically by subprocess.run).
    """
    try:
        subprocess.run(["docker", "info"], capture_output=True, timeout=10, check=True)
        return True
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
        return False
```

**Note:** subprocess.run() with timeout DOES attempt to kill the process (internally calls Popen.communicate with timeout), but this is implementation detail. Documenting the behavior is still important.

**Current script impact:**
- Lines 19, 29: timeout=10 used
- subprocess.run() handles cleanup internally
- But document this behavior for future maintainers

**References:**
- [subprocess timeout handling](https://docs.python.org/3/library/subprocess.html)
- [subprocess best practices](https://www.golinuxcloud.com/python-subprocess/)

---

### Pitfall 7: urllib.request Lacking Timeout and Context Manager

**What goes wrong:** urllib.request without timeout can hang indefinitely; not using context managers can leak connections.

**Why it happens:** Developers port synchronous code without considering network failure modes.

**Consequences:**
- Script hangs on network issues (DNS failure, server down)
- No way to interrupt except kill -9
- Connection leaks exhaust file descriptors
- Resource cleanup doesn't happen on exceptions

**Detection:**
```python
# Current code (line 72) - GOOD, has timeout:
urllib.request.urlopen(req, timeout=30)

# Common mistake:
urllib.request.urlopen(req)  # No timeout, can hang forever
```

**Prevention:**
1. **Always use timeout**:
```python
# Current code already does this correctly
urllib.request.urlopen(req, timeout=30)
```

2. **Use context manager for resource cleanup**:
```python
# Better pattern:
with urllib.request.urlopen(req, timeout=30) as response:
    data = response.read()
    # Connection automatically closed
```

3. **Handle specific exceptions**:
```python
def cmd_notify(message: str) -> bool:
    try:
        data = json.dumps({"message": message}).encode("utf-8")
        req = urllib.request.Request(
            WEBHOOK,
            data=data,
            headers={"Content-Type": "application/json; charset=utf-8"}
        )
        with urllib.request.urlopen(req, timeout=30) as response:
            response.read()  # Consume response
        print(f"Sent: {message[:50]}")
        return True
    except urllib.error.URLError as e:
        # Network error, server not running
        print(f"Error: n8n not running? {e.reason}", file=sys.stderr)
        return False
    except urllib.error.HTTPError as e:
        # HTTP error (4xx, 5xx)
        print(f"Error: HTTP {e.code} {e.reason}", file=sys.stderr)
        return False
    except Exception as e:
        # Unexpected error
        print(f"Error: {e}", file=sys.stderr)
        return False
```

**Current script status:**
- Line 72: Already has timeout=30 (GOOD)
- Lines 76-81: Good exception handling hierarchy
- Consider: Add context manager for explicit connection cleanup

**Refactoring recommendation:**
```python
def cmd_notify(message: str) -> bool:
    """Send notification to n8n webhook.

    Returns True if notification sent successfully, False otherwise.
    """
    try:
        data = json.dumps({"message": message}).encode("utf-8")
        req = urllib.request.Request(
            WEBHOOK,
            data=data,
            headers={"Content-Type": "application/json; charset=utf-8"}
        )

        # Use context manager for automatic cleanup
        with urllib.request.urlopen(req, timeout=30) as response:
            _ = response.read()  # Consume response body

        preview = message[:50].encode("ascii", "replace").decode()
        print(f"Sent: {preview}{'...' if len(message) > 50 else ''}")
        return True

    except urllib.error.URLError as e:
        print(f"Error: n8n not running? {e.reason}", file=sys.stderr)
        return False
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return False
```

**References:**
- [urllib.request documentation](https://docs.python.org/3/library/urllib.request.html)
- [urllib.request best practices](https://realpython.com/urllib-request/)

---

### Pitfall 8: Inconsistent Path Handling

**What goes wrong:** Mixing str and Path objects leads to type confusion and unexpected behavior.

**Why it happens:** Script already uses Path but not consistently everywhere.

**Consequences:**
- Type checkers report errors
- String concatenation fails on Path objects
- Inconsistent API (some functions take str, others Path)
- Harder to reason about code behavior

**Detection:**
```python
# Current code (line 12):
DIR = Path(__file__).parent  # Path object

# But used with cwd parameter (line 44):
subprocess.run(["docker-compose", "up", "-d"], cwd=DIR, ...)
# Works because subprocess accepts Path-like objects
```

**Prevention:**
1. **Be consistent**: Either use Path everywhere or str everywhere

2. **Document parameter types**:
```python
from pathlib import Path

DIR: Path = Path(__file__).parent

def cmd_start() -> bool:
    # subprocess.run accepts Path-like objects for cwd
    r = subprocess.run(
        ["docker-compose", "up", "-d"],
        cwd=DIR,  # Path object works
        capture_output=True,
        encoding="utf-8"
    )
```

3. **Convert at boundaries**:
```python
# If API requires str, convert explicitly:
subprocess.run(["cmd"], cwd=str(DIR))

# If using Path features, convert to Path:
config_file = Path(config_path)
config_file.read_text()
```

**Current script status:**
- Line 12: DIR is Path (good)
- Line 44: cwd=DIR works (subprocess accepts Path-like)
- No issues currently, but add type hints for clarity

**Refactoring recommendation:**
```python
from pathlib import Path

# Type hint makes it clear
DIR: Path = Path(__file__).parent
CONTAINER: str = "n8n-automations"
WEBHOOK: str = "http://localhost:5678/webhook/claude-notify"
```

**References:**
- [pathlib documentation](https://docs.python.org/3/library/pathlib.html)
- [Python type hints guide](https://betterstack.com/community/guides/scaling-python/python-type-hints/)

---

## Minor Pitfalls

Mistakes that cause annoyance but are fixable.

### Pitfall 9: Overly Broad catch-all Exception Handlers

**What goes wrong:** Catching Exception in too many places masks bugs and makes debugging harder.

**Why it happens:** Defensive programming taken too far.

**Consequences:**
- Real bugs silently caught and ignored
- Stack traces lost, making debugging impossible
- Code appears to work but fails silently
- Users see generic error messages with no diagnostic value

**Prevention:**
1. **Catch specific exceptions**:
```python
# Bad:
try:
    data = json.dumps(obj)
except Exception as e:  # Catches JSONDecodeError, AttributeError, etc.
    print(f"Error: {e}")

# Good:
try:
    data = json.dumps(obj)
except (TypeError, ValueError) as e:  # Only JSON serialization errors
    print(f"Error serializing data: {e}")
```

2. **Let unexpected exceptions bubble up**:
```python
def cmd_notify(message: str) -> bool:
    # Only catch expected exceptions
    try:
        data = json.dumps({"message": message}).encode("utf-8")
        req = urllib.request.Request(WEBHOOK, data=data)
        with urllib.request.urlopen(req, timeout=30) as response:
            _ = response.read()
        return True
    except urllib.error.URLError:
        # Expected: n8n not running
        print("Error: n8n not running?", file=sys.stderr)
        return False
    # Don't catch Exception - let programming errors crash
```

3. **Log before catching**:
```python
import logging

try:
    risky_operation()
except Exception as e:
    logging.exception("Unexpected error in risky_operation")  # Logs traceback
    raise  # Re-raise for debugging
```

**Current script impact:**
- Line 79-81: Generic `except Exception:` as last resort
- Acceptable for CLI script, but consider being more specific
- At minimum, log the exception type and traceback

**Refactoring recommendation:**
```python
import traceback

def cmd_notify(message: str) -> bool:
    try:
        data = json.dumps({"message": message}).encode("utf-8")
        req = urllib.request.Request(WEBHOOK, data=data, headers={...})
        with urllib.request.urlopen(req, timeout=30) as response:
            _ = response.read()
        return True
    except urllib.error.URLError as e:
        print(f"Error: n8n not running? {e.reason}", file=sys.stderr)
        return False
    except Exception as e:
        # For unexpected errors, include more diagnostic info
        print(f"Unexpected error: {type(e).__name__}: {e}", file=sys.stderr)
        if "--debug" in sys.argv:
            traceback.print_exc()
        return False
```

**References:**
- [Python exception handling best practices](https://jerrynsh.com/stop-using-exceptions-like-this-in-python/)
- [How to Handle Exceptions Properly](https://oneuptime.com/blog/post/2026-01-24-handle-exceptions-properly-python/view)

---

### Pitfall 10: Not Adding Type Stubs for Returns

**What goes wrong:** Functions return None implicitly when they should return explicit success/failure indicators.

**Why it happens:** Python allows implicit None returns, leading to inconsistent return types.

**Consequences:**
- Caller checks like `if result:` work differently for bool vs None
- Type checker infers Union[bool, None] requiring None checks
- Inconsistent API (some functions return bool, others None)

**Detection:**
```python
# Current code inconsistency:
def cmd_start():  # Returns bool or None
    if not docker_ready():
        return False  # Explicit
    if container_running():
        return True  # Explicit
    # ... continues, might return None implicitly

def cmd_stop():  # Returns None implicitly
    subprocess.run([...])
    print("Stopped.")
    # No return statement
```

**Prevention:**
1. **Add explicit return type hints**:
```python
def cmd_start() -> bool:
    # Type checker ensures all paths return bool
    ...

def cmd_stop() -> None:
    # Explicit: this function has no return value
    ...
```

2. **Ensure all code paths return**:
```python
def cmd_start() -> bool:
    if not docker_ready():
        print("Docker is not running!")
        return False
    if container_running():
        print("n8n already running")
        return True

    print("Starting n8n...")
    r = subprocess.run([...])
    if r.returncode == 0:
        print("Started")
        return True
    else:
        print(f"Failed: {r.stderr}")
        return False  # Explicit return on all paths
```

3. **Use mypy to catch missing returns**:
```bash
mypy --strict n8n.py
# Will report: error: Missing return statement
```

**Current script issues:**
- Most functions return bool (good)
- cmd_stop, cmd_status return None implicitly (should be explicit)

**Refactoring recommendation:**
```python
def cmd_start() -> bool:
    """Start n8n container. Returns True if successful."""
    if not docker_ready():
        print("Docker is not running!")
        return False
    if container_running():
        print("n8n already running at http://localhost:5678")
        return True
    print("Starting n8n...")
    r = subprocess.run(
        ["docker-compose", "up", "-d"],
        cwd=DIR,
        capture_output=True,
        encoding="utf-8"
    )
    if r.returncode == 0:
        print("Started at http://localhost:5678")
        return True
    print(f"Failed: {r.stderr}")
    return False

def cmd_stop() -> None:
    """Stop n8n container."""
    subprocess.run(["docker-compose", "down"], cwd=DIR)
    print("Stopped.")

def cmd_status() -> None:
    """Display n8n status."""
    if not docker_ready():
        print("Docker: NOT RUNNING")
        return
    print("Docker: Running")
    if container_running():
        print("n8n: Running at http://localhost:5678")
    else:
        print("n8n: Not running")
```

**References:**
- [Python type hints for functions](https://betterstack.com/community/guides/scaling-python/python-type-hints/)
- [mypy documentation](https://mypy.readthedocs.io/)

---

## Testing Strategy for Refactoring

### Pre-Refactoring Checklist

Before changing any code:

1. **Document current behavior**:
```bash
# Test all commands and document output:
python n8n.py start
python n8n.py status
python n8n.py stop
python n8n.py notify "test"
python n8n.py boot
python n8n.py unknown  # Error case
python n8n.py          # No args case
echo $?                # Check exit code
```

2. **Test error cases**:
```bash
# Docker not running
# n8n not running
# Invalid arguments
# Ctrl+C during operations
```

3. **Record exit codes**:
```bash
python n8n.py start; echo "Exit: $?"
python n8n.py stop; echo "Exit: $?"
python n8n.py status; echo "Exit: $?"
```

### During Refactoring

1. **One change at a time**: Don't combine multiple refactorings

2. **Test after each change**: Run all documented behaviors

3. **Compare exit codes**: Ensure refactoring preserves behavior
```bash
# Before refactoring:
python n8n.py unknown; echo "Exit: $?"  # Should be 1

# After refactoring:
python n8n.py unknown; echo "Exit: $?"  # Must still be 1
```

4. **Test with type checker**:
```bash
mypy n8n.py
# Fix type errors incrementally
```

### Post-Refactoring Verification

1. **Smoke test all commands**:
```bash
./test_all_commands.sh  # Run documented test scenarios
```

2. **Integration test**:
```bash
# Full workflow:
python n8n.py start
python n8n.py status
python n8n.py notify "Refactoring complete"
python n8n.py stop
```

3. **Edge cases**:
- Docker daemon stopped mid-operation
- Network unavailable (webhook fails)
- Invalid UTF-8 in subprocess output
- Very long notification messages

### Regression Tests to Add

```python
# tests/test_n8n.py
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch, MagicMock

def test_exit_codes():
    """Verify all commands return correct exit codes."""
    # Success cases
    result = subprocess.run([sys.executable, "n8n.py", "status"])
    assert result.returncode == 0

    # Failure cases
    result = subprocess.run([sys.executable, "n8n.py", "unknown"])
    assert result.returncode == 1

def test_docker_not_running():
    """Verify behavior when Docker is not running."""
    with patch('subprocess.run') as mock_run:
        mock_run.side_effect = subprocess.TimeoutExpired("docker", 10)
        # Should return False, not crash
        result = docker_ready()
        assert result is False

def test_ctrl_c_handling():
    """Verify Ctrl+C is handled gracefully."""
    with patch('subprocess.run') as mock_run:
        mock_run.side_effect = KeyboardInterrupt()
        # Should propagate or handle gracefully
        # ... test behavior
```

---

## Refactoring Action Plan

### Phase 1: Preserve Semantics (No Behavior Changes)

1. **Fix bare except clauses**:
   - Replace with specific exceptions or `except BaseException:`
   - Test Ctrl+C behavior before and after

2. **Add explicit encoding**:
   - Add `encoding="utf-8"` to all subprocess.run with text=True
   - Test on non-UTF-8 system if possible

3. **Standardize exit codes**:
   - Make all commands use consistent return/sys.exit pattern
   - Document exit code meanings in docstring

4. **Add type hints**:
   - Start with function signatures
   - Run mypy to catch type errors
   - Fix return type inconsistencies

### Phase 2: Improve Robustness (Behavior Improvements)

1. **Add context managers**:
   - urllib.request.urlopen() with `with` statement

2. **Improve error messages**:
   - Include exception type in error output
   - Add --debug flag for verbose errors

3. **Add docstrings**:
   - Document function behavior
   - Document return values and exceptions

### Phase 3: Add Testing (Optional)

1. **Add unit tests**:
   - Mock subprocess.run, urllib.request
   - Test all command paths
   - Test error handling

2. **Add integration tests**:
   - Test actual Docker operations
   - Test webhook notifications

---

## Quick Reference: Common Mistakes

| Mistake | Impact | Fix |
|---------|--------|-----|
| `except:` → `except Exception:` | Changes signal handling | Use `except BaseException:` or specific exceptions |
| `text=True` without encoding | Breaks on non-UTF-8 systems | Add `encoding="utf-8"` explicitly |
| subprocess without check=True | Silent failures | Add check=True or manual returncode check |
| sys.exit() in middle of main | Inconsistent exit codes | Return from functions, single sys.exit at end |
| Overly restrictive type hints | Breaks duck typing | Use abstract types (Iterable, Mapping) for params |
| No timeout on network calls | Hangs indefinitely | Always add timeout to urlopen |
| Generic except Exception | Masks bugs | Catch specific exceptions only |
| Implicit None returns | Type confusion | Add explicit return statements and type hints |

---

## Confidence Assessment

| Area | Confidence | Source |
|------|------------|--------|
| Bare except behavior | HIGH | PEP 760, Pylint issues, official docs |
| subprocess pitfalls | HIGH | Python official docs, verified behavior |
| Text encoding issues | HIGH | CPython issues, Windows testing |
| sys.exit semantics | HIGH | Official docs, testing frameworks |
| Type hints best practices | HIGH | typing.python.org official guide |
| urllib patterns | MEDIUM | Official docs, Real Python |
| Testing strategies | HIGH | Common Python testing patterns |

---

## Sources

**Official Documentation:**
- [subprocess module documentation](https://docs.python.org/3/library/subprocess.html)
- [PEP 760: No More Bare Excepts](https://peps.python.org/pep-0760/)
- [Typing Best Practices](https://typing.python.org/en/latest/reference/best_practices.html)
- [urllib.request documentation](https://docs.python.org/3/library/urllib.request.html)
- [sys.exit() documentation](https://docs.python.org/3/library/sys.html)

**Community Resources:**
- [Pylint bare-except issue #4807](https://github.com/PyCQA/pylint/issues/4807)
- [subprocess Windows encoding issue](https://github.com/python/cpython/issues/105312)
- [Python subprocess best practices](https://www.machinet.net/tutorial-eng/best-practices-for-python-subprocess-run-in-real-world-applications)
- [Python exception handling guide](https://jerrynsh.com/stop-using-exceptions-like-this-in-python/)
- [Return vs sys.exit discussion](https://discuss.python.org/t/return-vs-sys-exit/45098)
- [Python refactoring guide](https://realpython.com/python-refactoring/)
- [How to Handle Exceptions Properly](https://oneuptime.com/blog/post/2026-01-24-handle-exceptions-properly-python/view)
- [Code refactoring strategies](https://www.tembo.io/blog/code-refactoring)
- [Python type hints guide](https://betterstack.com/community/guides/scaling-python/python-type-hints/)
