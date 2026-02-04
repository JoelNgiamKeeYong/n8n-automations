# n8n Automations

Personal automation hub using n8n. Auto-starts on Windows boot.

## Quick Start

```
n8n.bat start    - Start n8n
n8n.bat stop     - Stop n8n
n8n.bat status   - Check status
```

Open http://localhost:5678 to manage workflows.

## Auto-Start on Boot

1. Enable "Start Docker Desktop when you sign in" in Docker settings
2. Run `install-startup.bat` once

## Included Workflows

| Workflow | Description |
|----------|-------------|
| Claude Code Notifier | Telegram alerts when Claude Code finishes |

## Adding New Workflows

1. Open http://localhost:5678
2. Create or import workflows
3. Optionally export to `workflows/` folder for backup

## Sending Notifications

From command line or scripts:
```
python n8n.py notify "Your message here"
```

## Files

```
n8n-automations/
├── n8n.py           - Control script
├── n8n.bat          - Windows wrapper
├── docker-compose.yml
├── workflows/       - Workflow backups
└── n8n-data/        - n8n database
```
