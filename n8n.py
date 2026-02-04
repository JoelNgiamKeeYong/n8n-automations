#!/usr/bin/env python3
"""n8n Automations - Control script for n8n workflows.

Usage:
    python n8n.py start         # Start n8n container
    python n8n.py stop          # Stop n8n container
    python n8n.py status        # Check Docker and n8n status
    python n8n.py notify <msg>  # Send notification via webhook
    python n8n.py boot          # Wait for Docker and start n8n
    python n8n.py test          # Send test notification

Requirements:
    - Docker Desktop must be running (except for status command)
    - docker-compose.yml must be present in script directory
"""

# =============================================================================
# Imports
# =============================================================================

import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Final
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

# =============================================================================
# Configuration
# =============================================================================

DIR: Final[Path] = Path(__file__).parent
CONTAINER: Final[str] = "n8n-automations"
WEBHOOK: Final[str] = "http://localhost:5678/webhook/claude-notify"

# Timeout constants (in seconds)
DOCKER_TIMEOUT: Final[int] = 10      # Docker command timeout
WEBHOOK_TIMEOUT: Final[int] = 30     # Webhook POST timeout
BOOT_TIMEOUT: Final[int] = 120       # Docker boot wait time
BOOT_CHECK_INTERVAL: Final[int] = 1  # Seconds between boot checks
BOOT_READY_DELAY: Final[int] = 2     # Wait after Docker ready before starting

# =============================================================================
# Helper Functions
# =============================================================================


def docker_ready() -> bool:
    """Check if Docker daemon is accessible and responding."""
    try:
        subprocess.run(["docker", "info"], capture_output=True, timeout=DOCKER_TIMEOUT)
        return True
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError):
        return False


def container_running() -> bool:
    """Check if n8n container is currently running."""
    try:
        r = subprocess.run(
            ["docker", "ps", "-q", "-f", f"name={CONTAINER}"],
            capture_output=True, text=True, timeout=DOCKER_TIMEOUT
        )
        return bool(r.stdout.strip())
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError):
        return False

# =============================================================================
# Command Functions
# =============================================================================


def cmd_start() -> bool:
    """Start n8n container via docker-compose."""
    if not docker_ready():
        print("Docker is not running!")
        return False
    if container_running():
        print("n8n already running at http://localhost:5678")
        return True
    print("Starting n8n...")
    r = subprocess.run(["docker-compose", "up", "-d"], cwd=DIR, capture_output=True, text=True)
    if r.returncode == 0:
        print("Started at http://localhost:5678")
        return True
    print(f"Failed: {r.stderr}")
    return False


def cmd_stop() -> None:
    """Stop n8n container and clean up."""
    subprocess.run(["docker-compose", "down"], cwd=DIR)
    print("Stopped.")


def cmd_status() -> None:
    """Display Docker and n8n container status."""
    if not docker_ready():
        print("Docker: NOT RUNNING")
        return
    print("Docker: Running")
    if container_running():
        print("n8n: Running at http://localhost:5678")
    else:
        print("n8n: Not running")


def cmd_notify(message: str) -> bool:
    """Send notification message to n8n webhook."""
    try:
        data = json.dumps({"message": message}).encode("utf-8")
        req = Request(WEBHOOK, data=data, headers={"Content-Type": "application/json; charset=utf-8"})
        urlopen(req, timeout=WEBHOOK_TIMEOUT)
        preview = message[:50].encode("ascii", "replace").decode()
        print(f"Sent: {preview}{'...' if len(message) > 50 else ''}")
        return True
    except HTTPError as e:
        print(f"Error: HTTP {e.code}", file=sys.stderr)
        return False
    except URLError:
        print("Error: n8n not running?", file=sys.stderr)
        return False
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return False


def cmd_boot() -> bool:
    """Wait for Docker daemon to be ready, then start n8n."""
    print("Waiting for Docker...", end="", flush=True)
    for _ in range(BOOT_TIMEOUT):
        if docker_ready():
            print(" Ready!")
            time.sleep(BOOT_READY_DELAY)
            return cmd_start()
        print(".", end="", flush=True)
        time.sleep(BOOT_CHECK_INTERVAL)
    print(" Timeout!")
    return False

# =============================================================================
# Main Entry Point
# =============================================================================


def main() -> None:
    """Parse command-line arguments and dispatch to appropriate command."""
    try:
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
        elif cmd == "notify":
            if len(sys.argv) < 3:
                print("Usage: python n8n.py notify <message>")
                sys.exit(1)
            msg = " ".join(sys.argv[2:])
            sys.exit(0 if cmd_notify(msg) else 1)
        elif cmd == "boot":
            sys.exit(0 if cmd_boot() else 1)
        elif cmd == "test":
            sys.exit(0 if cmd_notify("Test notification - it works!") else 1)
        else:
            print(f"Unknown command: {cmd}")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\nInterrupted.")
        sys.exit(130)


if __name__ == "__main__":
    main()
