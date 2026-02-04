# Codebase Structure

**Analysis Date:** 2026-02-04

## Directory Layout

```
n8n-automations/
├── n8n.py                         # Main control module for n8n commands
├── n8n.bat                        # Windows CLI wrapper for n8n.py
├── docker-compose.yml             # Docker container orchestration
├── README.md                       # Project documentation
├── install-startup.bat            # Setup script for Windows Task Scheduler
├── uninstall-startup.bat          # Remove Windows Task Scheduler entry
├── startup.bat                    # Boot-time entry point (silent startup)
├── scripts/
│   └── notify.py                  # Backwards-compatible notify wrapper
├── workflows/
│   └── claude-notifier-workflow.json  # Exported workflow definition
├── n8n-data/
│   ├── config                     # n8n configuration directory
│   ├── database.sqlite            # Main SQLite database
│   ├── database.sqlite-shm        # Database shared memory
│   ├── database.sqlite-wal        # Database write-ahead log
│   ├── binaryData/                # Binary attachment storage
│   ├── crash.journal              # Crash recovery log
│   ├── n8nEventLog*.log          # Execution logs (rotating)
│   └── nodes/
│       └── package.json           # Installed node definitions
└── .planning/
    └── codebase/                  # GSD planning documents
```

## Directory Purposes

**Project Root:**
- Purpose: Main entry point and orchestration
- Contains: Python control module, Docker configuration, CLI wrappers
- Key files: `n8n.py` (main logic), `docker-compose.yml` (container config)

**scripts/:**
- Purpose: Optional helper scripts for direct access to functionality
- Contains: Wrapper scripts that delegate to main modules
- Key files: `scripts/notify.py` (backwards-compatible notification interface)

**workflows/:**
- Purpose: Backup storage for exported workflow definitions
- Contains: JSON workflow definitions (human-readable but managed through n8n UI)
- Key files: `workflows/claude-notifier-workflow.json` (notification workflow with webhook trigger, categorization, Telegram send)
- Note: Workflows are primarily stored in `n8n-data/database.sqlite`; this is a backup for version control

**n8n-data/:**
- Purpose: Persistent storage for n8n runtime and state
- Contains: SQLite database, logs, configuration, binary attachments
- Key files: `database.sqlite` (complete workflow/credential store)
- Note: Entire directory is mounted as Docker volume; excluded from git

**n8n-data/nodes/:**
- Purpose: Metadata for installed custom nodes
- Contains: package.json declaring installed node types
- Key files: `package.json` (currently empty, reserved for future custom nodes)

**.planning/codebase/:**
- Purpose: GSD analysis and planning documents
- Contains: Architecture, structure, conventions, testing patterns, concerns
- Note: Auto-created by GSD tools; reference for future phases

## Key File Locations

**Entry Points:**
- `n8n.py`: Main Python module with all command implementations (start, stop, status, notify, boot, test)
- `n8n.bat`: Windows batch wrapper that delegates to `n8n.py` with CLI arguments
- `startup.bat`: Boot-time launcher for Windows Task Scheduler (calls `pythonw n8n.py boot`)
- `scripts/notify.py`: Convenience import for `cmd_notify()` function

**Configuration:**
- `docker-compose.yml`: Docker service definition, environment variables, volume mounts
- `n8n-data/config`: n8n configuration files (managed by n8n container)

**Core Logic:**
- `workflows/claude-notifier-workflow.json`: Workflow DAG with three nodes:
  - Webhook trigger: HTTP POST endpoint at `/webhook/claude-notify`
  - Categorize Message: JavaScript transformation for pattern matching
  - Send Telegram Message: Telegram Bot API integration

**Testing:**
- `n8n.py` line 120-121: Built-in test command (`python n8n.py test`)

**Data/State:**
- `n8n-data/database.sqlite`: SQLite database storing all workflows, credentials, execution history
- `n8n-data/n8nEventLog*.log`: Rolling logs of workflow executions
- `n8n-data/binaryData/`: Storage for file attachments in workflows

## Naming Conventions

**Files:**
- Python modules: `lowercase_with_underscores.py` (e.g., `notify.py`, `n8n.py`)
- Batch scripts: `lowercase-with-hyphens.bat` (e.g., `install-startup.bat`, `startup.bat`)
- Workflows: `kebab-case-workflow.json` (e.g., `claude-notifier-workflow.json`)
- Documentation: `UPPERCASE.md` (e.g., `README.md`)

**Directories:**
- Configuration: `n8n-data/` (follows n8n convention for runtime data)
- Scripts: `scripts/` (Python helper scripts)
- Workflows: `workflows/` (workflow definitions)

**Python Functions:**
- Command handlers: `cmd_<action>()` (e.g., `cmd_start()`, `cmd_notify()`, `cmd_boot()`)
- Status checks: `<resource>_ready()` (e.g., `docker_ready()`, `container_running()`)

**Workflow Nodes:**
- Node IDs: `kebab-case` (e.g., `webhook-trigger`, `categorize-message`, `send-telegram`)
- Node names: Title Case (e.g., "Webhook", "Categorize Message", "Send Telegram Message")

## Where to Add New Code

**New Notification Workflow:**
- Primary code: `workflows/<workflow-name>.json` (export from n8n UI)
- Configuration: Register webhook endpoint in n8n UI, save credentials
- Trigger: Either HTTP webhook or schedule trigger (both supported by n8n)
- Command: Call `python n8n.py notify "message"` to trigger via webhook

**New Python Command:**
- Implementation: Add `cmd_<command>()` function to `n8n.py`
- CLI Entry: Add elif branch in `main()` function (around line 104-122)
- Wrapper: Add invocation in `n8n.bat` (maps CLI args to Python call)
- Testing: Optional helper in `cmd_test()` for verification

**New Docker Environment Variable:**
- Location: `docker-compose.yml` lines 11-18 (environment section)
- Pattern: Follow existing format (`KEY=value`)
- References: Used by n8n container on startup

**New Script Wrapper:**
- Location: Create new `.py` file in `scripts/` directory
- Pattern: Import from parent `n8n` module, wrap specific function
- Example: `scripts/notify.py` wraps `cmd_notify()` from `n8n` module

**Logging/Debugging:**
- n8n logs: `n8n-data/n8nEventLog.log` (auto-rotated by n8n)
- Python output: Print to stdout (normal) or stderr (errors)
- Workflow debugging: Use n8n UI at http://localhost:5678 to view node outputs

## Special Directories

**n8n-data/:**
- Purpose: All persistent state for n8n container
- Generated: Yes (created by n8n on first startup)
- Committed: No (git-ignored, contains user workflows and secrets)
- Mounted: As Docker volume to `/home/node/.n8n` in container
- Preservation: All data preserved across container restarts (until `docker-compose down -v`)

**.planning/codebase/:**
- Purpose: GSD analysis and planning documents
- Generated: Yes (created by GSD tools during analysis phases)
- Committed: Yes (source control for planning documentation)
- Read-only: Reference only; edited by GSD tools, not manually

**n8n-data/binaryData/:**
- Purpose: Attachment storage for workflow executions
- Generated: Yes (created by n8n when processing file attachments)
- Committed: No (binary files, environment-specific)

---

*Structure analysis: 2026-02-04*
