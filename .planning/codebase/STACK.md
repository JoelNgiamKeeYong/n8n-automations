# Technology Stack

**Analysis Date:** 2026-02-04

## Languages

**Primary:**
- Python 3.x - Control scripts, automation logic (`n8n.py`, `scripts/notify.py`)
- JavaScript/Node.js - n8n runtime environment (container-based)
- JSON - Workflow definitions and configuration (`workflows/claude-notifier-workflow.json`)

**Secondary:**
- Bash - Windows batch scripting via `.bat` files

## Runtime

**Environment:**
- Docker (containerized) - Primary runtime for n8n service
- Python 3 - Local control script execution
- Node.js (embedded in n8n container) - Workflow execution and code nodes

**Package Manager:**
- Docker Compose - Container orchestration
- pip (implicit) - Python standard library only (no external packages)

## Frameworks

**Core:**
- n8n (n8nio/n8n:latest) - Workflow automation platform and orchestration engine
  - Latest version pulled from Docker Hub
  - Container-based deployment

**Scripting:**
- Python standard library only - No external dependencies for `n8n.py`

## Key Dependencies

**Critical:**
- Docker - Required for running n8n container
- Docker Desktop - Windows environment requirement
- docker-compose CLI - Container orchestration

**Infrastructure:**
- SQLite - Embedded database for n8n workflows and execution history (`n8n-data/database.sqlite`)
- Node.js - Runtime inside n8n container for code execution nodes

## Configuration

**Environment:**
- Timezone: America/New_York (configurable via `docker-compose.yml`)
- Authentication: Disabled (`N8N_BASIC_AUTH_ACTIVE=false`)
- Execution data pruning enabled to manage disk space

**Key Environment Variables:**
- `N8N_BASIC_AUTH_ACTIVE` - HTTP Basic Auth toggle
- `GENERIC_TIMEZONE` - Workflow timezone context
- `TZ` - Container system timezone
- `EXECUTIONS_DATA_PRUNE` - Auto-pruning of execution history
- `EXECUTIONS_DATA_MAX_AGE` - Retention period (168 hours = 7 days)
- `EXECUTIONS_DATA_SAVE_ON_SUCCESS` - Disabled to reduce storage
- `EXECUTIONS_DATA_SAVE_ON_ERROR` - Stores all error execution data

**Build:**
- `docker-compose.yml` - Service configuration and volume mappings
- Container ports: 5678 (n8n UI)
- Volume mount: `./n8n-data:/home/node/.n8n` - Persistent data

## Platform Requirements

**Development:**
- Windows OS (primary platform based on `.bat` files)
- Docker Desktop installed and running
- Python 3.x (local system)
- Command-line access (PowerShell or Command Prompt)

**Production:**
- Docker runtime environment
- Port 5678 available for n8n UI
- 7GB+ disk space for n8n data (with pruning enabled)
- Network connectivity to external services (Telegram, etc.)

---

*Stack analysis: 2026-02-04*
