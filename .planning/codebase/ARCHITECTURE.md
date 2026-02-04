# Architecture

**Analysis Date:** 2026-02-04

## Pattern Overview

**Overall:** Event-driven automation platform with webhook-triggered workflow processing

**Key Characteristics:**
- Webhook-based event ingestion via HTTP POST
- Message categorization and enrichment logic
- External notification integration (Telegram)
- Containerized n8n instance for workflow execution
- Command-line interface for direct notification dispatch

## Layers

**Presentation/Interface Layer:**
- Purpose: Expose control and notification endpoints
- Location: `n8n.py`, `n8n.bat`, `scripts/notify.py`
- Contains: Command-line entry points, HTTP webhook client, Docker control
- Depends on: Docker API, HTTP protocol, filesystem paths
- Used by: Windows shell scripts, Python subprocess calls, external notification clients

**Workflow Orchestration Layer:**
- Purpose: Define and execute automated notification workflows
- Location: `workflows/claude-notifier-workflow.json`, n8n Docker container
- Contains: Webhook endpoint configuration, node connections, execution order
- Depends on: n8n runtime, Telegram API credentials
- Used by: HTTP webhook triggers, Telegram service

**Processing/Logic Layer:**
- Purpose: Transform and categorize messages before delivery
- Location: Workflow node "Categorize Message" in `workflows/claude-notifier-workflow.json`
- Contains: JavaScript code for pattern matching, categorization logic, priority determination
- Depends on: Input message data from webhook
- Used by: Send Telegram Message node

**Infrastructure/Container Layer:**
- Purpose: Provide isolated execution environment and persistent state
- Location: `docker-compose.yml`, `n8n-data/` directory
- Contains: Container orchestration, volume mounts, environment configuration
- Depends on: Docker daemon, SQLite database, filesystem
- Used by: All workflow execution

## Data Flow

**Notification Dispatch Flow:**

1. External trigger: Script or CLI sends `python n8n.py notify "message"`
2. n8n.py: `cmd_notify()` constructs JSON payload and POSTs to webhook
3. Webhook: n8n receives POST at `/webhook/claude-notify` on port 5678
4. Webhook Node: Extracts request body containing message
5. Categorize Message Node: JavaScript code analyzes message for patterns (done/error/permission/input)
6. Message Enrichment: Adds emoji, title, priority, and summary based on category
7. Send Telegram Node: Uses Telegram Bot API to deliver formatted message to chat 257660726

**State Management:**
- Persistent: SQLite database at `n8n-data/database.sqlite` stores workflow definitions, credentials, execution history
- Transient: Message categorization state only lives during single workflow execution
- Execution logs: `n8n-data/n8nEventLog*.log` records all workflow runs

**Container Lifecycle:**

1. Docker Compose: `docker-compose up -d` starts n8n container with mounted volumes
2. Environment Init: Sets timezone, disables auth, configures execution pruning
3. Ready State: Container exposes HTTP API on localhost:5678
4. Graceful Shutdown: `docker-compose down` stops and preserves database

## Key Abstractions

**Notification Message:**
- Purpose: Represents incoming notification request
- Examples: Any string passed via `cmd_notify()` or webhook POST
- Pattern: JSON object with "message" key, normalized to string type

**Message Category:**
- Purpose: Classifies notification type based on content patterns
- Examples: "done", "input", "permission", "blocked", "info"
- Pattern: Determined by regex pattern matching in JavaScript, maps to icon and priority

**Workflow Credential:**
- Purpose: Secure storage of external service authentication
- Examples: Telegram Bot token (id: "telegram-creds")
- Pattern: Stored in n8n database, referenced by node configuration

## Entry Points

**HTTP Webhook:**
- Location: `POST /webhook/claude-notify` on n8n container (port 5678)
- Triggers: External POST requests with JSON body `{"message": "..."}`
- Responsibilities: Accept notification payload, initiate workflow execution, return immediately

**Python CLI:**
- Location: `n8n.py` module, exposed via `n8n.bat` wrapper
- Triggers: Command line invocations like `n8n.bat notify "message"`
- Responsibilities: Validate Docker/container state, construct webhook requests, handle errors

**Windows Startup Hook:**
- Location: `startup.bat` scheduled by Windows Task Scheduler
- Triggers: System boot/login event
- Responsibilities: Wait for Docker readiness, start n8n container, exit silently

**Direct Python Import:**
- Location: `scripts/notify.py` compatibility wrapper
- Triggers: Python imports or subprocess calls to notify.py
- Responsibilities: Parse command-line arguments, delegate to `n8n.cmd_notify()`

## Error Handling

**Strategy:** Graceful degradation with user feedback for critical path, silent failure for background tasks

**Patterns:**
- Container/Docker checks: `docker_ready()`, `container_running()` return boolean; commands check before proceeding
- Network errors: `cmd_notify()` catches `URLError` and `Exception`, prints to stderr, returns False
- Startup timeout: `cmd_boot()` retries Docker check 120 times with 1-second sleep, timeout after 2 minutes
- Webhook failure: Failed POST requests logged by n8n, execution data retained in database based on pruning rules
- Container cleanup: `docker-compose down` ensures graceful shutdown without data loss (volumes preserved)

## Cross-Cutting Concerns

**Logging:**
- n8n: Writes to `n8n-data/n8nEventLog*.log` with rotating file handler
- Python: Uses stderr for errors, stdout for user messages (no structured logging)
- Telegram: Delivery success confirmed by n8n Telegram node response

**Validation:**
- Message format: JSON object with "message" string field expected by webhook
- Category patterns: Case-insensitive substring matching, patterns ordered by priority (blocked > permission > input > done)
- Docker state: Pre-execution checks ensure Docker daemon and container are ready

**Authentication:**
- n8n: Basic auth disabled (`N8N_BASIC_AUTH_ACTIVE=false`), assumes localhost-only access
- Telegram: Token stored as credential with id "telegram-creds" in n8n database
- Webhook: No authentication on `/webhook/claude-notify` (relies on localhost/network isolation)

---

*Architecture analysis: 2026-02-04*
