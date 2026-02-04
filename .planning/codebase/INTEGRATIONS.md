# External Integrations

**Analysis Date:** 2026-02-04

## APIs & External Services

**Messaging:**
- Telegram - Sends formatted notifications to chat
  - SDK/Client: n8n-nodes-base.telegram (built-in node)
  - Auth: Telegram Bot Token (stored in n8n credentials as `telegram-creds`)
  - Chat ID: 257660726 (hardcoded in workflow, stored in `workflows/claude-notifier-workflow.json`)
  - Implementation: Sends markdown-formatted messages with emoji categorization

**Webhooks:**
- Internal n8n Webhook - Receives JSON notifications from external sources
  - Path: `/webhook/claude-notify`
  - Method: POST
  - Port: 5678
  - Implementation: `n8n-nodes-base.webhook` node
  - URL format: `http://localhost:5678/webhook/claude-notify`

## Data Storage

**Databases:**
- SQLite (embedded in n8n container)
  - Connection: Container-internal
  - File: `n8n-data/database.sqlite`
  - Stores: Workflows, execution history, credentials
  - Client: Built-in n8n SQLite driver

**File Storage:**
- Local filesystem only
  - Workflow backups: `workflows/` directory
  - n8n config: `n8n-data/` volume
  - Persistent via Docker volume mount: `./n8n-data:/home/node/.n8n`

**Caching:**
- None - No explicit caching layer

## Authentication & Identity

**Auth Provider:**
- None for n8n UI (disabled via `N8N_BASIC_AUTH_ACTIVE=false`)
- Telegram Bot Token - Credentials stored encrypted in n8n database
  - Credential ID: `telegram-creds`
  - Stored in: n8n credentials system (encrypted at `n8n-data/`)

## Monitoring & Observability

**Error Tracking:**
- None integrated - Errors logged only in n8n event logs

**Logs:**
- n8n event logs: `n8n-data/n8nEventLog*.log`
- Log rotation: Multiple log files (n8nEventLog-1.log, n8nEventLog-2.log, etc.)
- Crash journal: `n8n-data/crash.journal`

## CI/CD & Deployment

**Hosting:**
- Docker Desktop (Windows local development)
- Docker Compose orchestration

**CI Pipeline:**
- None - Manual workflow deployment via n8n UI or JSON import

**Container Registry:**
- Docker Hub: `n8nio/n8n:latest`

**Deployment Method:**
- Docker Compose (`docker-compose.yml`)
- Auto-restart policy: `unless-stopped`

## Environment Configuration

**Required env vars:**
- `GENERIC_TIMEZONE` - Regional timezone for workflow execution (default: America/New_York)
- `TZ` - Container system timezone

**Optional env vars:**
- `N8N_BASIC_AUTH_ACTIVE` - Enable/disable HTTP auth (default: false)
- `EXECUTIONS_DATA_PRUNE` - Enable execution history pruning (default: true)
- `EXECUTIONS_DATA_MAX_AGE` - Days to retain execution data (default: 168)
- `EXECUTIONS_DATA_SAVE_ON_SUCCESS` - Persist successful executions (default: false)
- `EXECUTIONS_DATA_SAVE_ON_ERROR` - Persist failed executions (default: all)

**Secrets location:**
- Telegram Bot Token: n8n encrypted credentials (stored in `n8n-data/`)
- Encryption Key: `n8n-data/config` (JSON file with `encryptionKey`)

## Webhooks & Callbacks

**Incoming:**
- `POST /webhook/claude-notify` - Receives JSON notification messages
  - Expected payload: `{ "message": "string" }`
  - Example caller: `n8n.py notify "message text"`
  - Returns: Webhook response on receipt

**Outgoing:**
- None - n8n sends notifications out via Telegram but does not call external APIs

## Workflow Data Flow

**Claude Code Notifier Workflow** (`workflows/claude-notifier-workflow.json`):
1. Webhook receives POST with message JSON
2. Code node categorizes message:
   - Analyzes message text for keywords (done, error, permission, input needed)
   - Assigns emoji and priority level
   - Summarizes if message > 300 chars
3. Telegram node sends formatted message:
   - Format: `{emoji} *{title}*\n\n{summary}`
   - Parse mode: Markdown
   - Chat ID: 257660726

**Control Script Message Flow** (`n8n.py`):
1. `python n8n.py notify "message"` invoked
2. HTTP POST to `http://localhost:5678/webhook/claude-notify`
3. JSON payload: `{"message": "message text"}`
4. Webhook processes and sends Telegram notification

---

*Integration audit: 2026-02-04*
