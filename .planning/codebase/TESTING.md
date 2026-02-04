# Testing Patterns

**Analysis Date:** 2026-02-04

## Testing Framework

**Status:** No formal test framework

**Test Runner:** Not configured - no pytest, unittest, or vitest

**Assertion Library:** Not used

**Run Commands:** Not available

## Manual Testing

**Built-in Test Command:**

Location: `c:\Users\joeln\OneDrive\Desktop\n8n-automations\n8n.py`

The codebase includes a single manual test:
```python
elif cmd == "test":
    sys.exit(0 if cmd_notify("Test notification - it works!") else 1)
```

**Usage:**
```bash
python n8n.py test
```

**What it tests:** Sends a test notification to verify the webhook is accessible and Telegram integration works.

## Test Strategy

**Current Approach:** Manual CLI testing and Docker integration testing

**Testing Methods:**

1. **Docker Command Verification**
   - Direct subprocess calls to docker
   - Success determined by return code (0 = success)
   - Example in `cmd_start()`: `r.returncode == 0`

2. **Webhook Connectivity Testing**
   - `cmd_notify()` function serves as de-facto test
   - Tests network accessibility to localhost:5678
   - Tests JSON payload format and encoding
   - Example: `urllib.request.urlopen(req, timeout=30)`

3. **Container State Checking**
   - `container_running()` verifies Docker container is active
   - Uses `docker ps` command with filters
   - No unit test equivalent

## No Unit Testing

**Reason:** Codebase is integration-focused, not library-focused

**Functions that could be unit tested:**
- `docker_ready()` - `c:\Users\joeln\OneDrive\Desktop\n8n-automations\n8n.py` line 17
- `container_running()` - `c:\Users\joeln\OneDrive\Desktop\n8n-automations\n8n.py` line 25
- `cmd_start()` - `c:\Users\joeln\OneDrive\Desktop\n8n-automations\n8n.py` line 36
- `cmd_stop()` - `c:\Users\joeln\OneDrive\Desktop\n8n-automations\n8n.py` line 52
- `cmd_notify()` - `c:\Users\joeln\OneDrive\Desktop\n8n-automations\n8n.py` line 68

**Dependencies on external systems:**
- Requires Docker daemon running
- Requires n8n container to be started
- Requires network access to localhost:5678
- All of these make unit testing problematic without mocking

## Integration Testing

**Workflow Testing:**

Location: `c:\Users\joeln\OneDrive\Desktop\n8n-automations\workflows\claude-notifier-workflow.json`

**Manual Workflow Test Steps:**
1. Start n8n: `n8n.bat start`
2. Wait for http://localhost:5678 to be accessible
3. Run test command: `python n8n.py test`
4. Verify Telegram notification arrives

**No Automated Workflow Tests:** n8n workflows are tested through UI or manual CLI invocation

## Test Data

**Fixtures:** None defined

**Test Messages in `cmd_notify()`:**
```python
msg = " ".join(sys.argv[2:])  # Accept any message
```

**Hardcoded Test Messages:**
- `"Test notification - it works!"` - in test command
- No test fixtures or factories

## Mocking Strategy

**Current:** No mocking framework (not using unittest.mock, pytest-mock, etc.)

**Subprocess Mocking Needed For:**
- Testing `docker_ready()` without running Docker
- Testing `container_running()` without running containers
- Testing `cmd_start()` and `cmd_stop()` without affecting actual container

**Network Mocking Needed For:**
- Testing `cmd_notify()` without running n8n server
- Testing different HTTP response codes

**Not Currently Done:** All tests require actual external services

## Coverage

**Requirements:** Not enforced - no coverage configuration

**View Coverage:** Not possible - no test suite to measure

**Estimated Coverage:**
- Happy path for CLI commands: 100% covered by manual testing
- Error paths in `cmd_notify()`: Only tested via actual failures (URLError handling)
- Exception handling in `docker_ready()` and `container_running()`: Not tested (bare except clauses)

## Critical Testing Gaps

**Missing Unit Tests:**

1. **Error Handling in `cmd_notify()`** - `c:\Users\joeln\OneDrive\Desktop\n8n-automations\n8n.py` line 68
   - URLError handling not directly testable without network failure
   - Generic Exception handling never tested
   - UTF-8 encoding edge cases not tested

2. **Docker Detection Robustness** - `c:\Users\joeln\OneDrive\Desktop\n8n-automations\n8n.py` line 17
   - Timeout handling (10s) not verified
   - Bare except catches all failures but doesn't distinguish them

3. **Message Truncation** - `c:\Users\joeln\OneDrive\Desktop\n8n-automations\n8n.py` line 73
   - ASCII encoding with "replace" mode not tested for non-ASCII input
   - Substring logic only works in preview, full message still sent

4. **Workflow Logic Not Tested** - `c:\Users\joeln\OneDrive\Desktop\n8n-automations\workflows\claude-notifier-workflow.json` line 20
   - Pattern matching for message categorization (done, error, permission, input)
   - Priority assignment logic
   - Emoji selection
   - Message truncation (300 char limit)
   - All tested only through manual Telegram messages

5. **Command Parsing** - `c:\Users\joeln\OneDrive\Desktop\n8n-automations\n8n.py` line 104
   - Unknown command handling
   - Missing arguments handling
   - Case conversion (`.lower()`)

## Recommended Testing Approach

**If Unit Testing Added:**

```python
# Would need pytest and pytest-subprocess
def test_docker_ready_timeout():
    # Mock subprocess.run to timeout
    pass

def test_cmd_notify_url_error():
    # Mock urllib.request.urlopen to raise URLError
    pass

def test_cmd_notify_encoding():
    # Test non-ASCII message handling
    pass
```

**If Integration Testing Added:**

```bash
# Could verify full workflow
1. Start container
2. Send test notification via webhook
3. Verify Telegram message
4. Stop container
```

**If Workflow Testing Added:**

Use n8n test nodes or HTTP test mode to verify:
- Webhook payload format
- JSON categorization logic
- Telegram message format
- Error handling in workflow

## Testing Dependencies

**Not Installed:**
- pytest
- unittest
- mock library
- Any test runner

**Runtime Dependencies Only:**
- docker CLI
- n8n container image
- Telegram Bot API

## Summary

**Test Strategy:** Manual verification + live integration testing

**Coverage:** Implicit - determined by manual testing and production usage

**Automation:** Minimal - only built-in `python n8n.py test` command

**Mocking:** None

**Fixtures:** None

**Scaling:** Current approach works for single webhook + notification system, but would need proper unit tests if code complexity increases.

---

*Testing analysis: 2026-02-04*
