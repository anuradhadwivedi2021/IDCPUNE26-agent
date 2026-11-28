"""The agent's tools: create a support ticket, and check a service's status.

Gemini reads the function name, the docstring, and the parameter names to decide
when and how to call these. Keep the docstrings clear - they are the tools' manual.
"""

import json
import os
from datetime import datetime
from pathlib import Path

# Where tickets are stored. Override with the TICKETS_FILE env var so a Docker
# volume can keep them outside the container. Defaults to next to this file.
TICKETS_FILE = Path(os.environ.get("TICKETS_FILE", Path(__file__).parent / "tickets.json"))
VALID_PRIORITIES = ("low", "medium", "high")
VALID_CATEGORIES = ("database", "network", "login", "application", "other")


def list_tickets():
    """Read every saved ticket, newest last. Empty list if none exist yet.

    Old tickets saved before categories existed get category "other".
    """
    if TICKETS_FILE.exists():
        tickets = json.loads(TICKETS_FILE.read_text(encoding="utf-8"))
        for t in tickets:
            t.setdefault("category", "other")
        return tickets
    return []


# Kept as an alias so older code/imports keep working.
_load_tickets = list_tickets


def create_ticket(
    title: str,
    description: str,
    priority: str = "medium",
    category: str = "other",
) -> dict:
    """Create a support ticket for a problem the user reported.

    Use this when the user reports a problem or error they are facing.
    Do NOT use it when they only ask whether a service is up or down.

    Args:
        title: A short summary of the problem, e.g. "Database connection error".
        description: The full details of the problem in the user's words.
        priority: How urgent the issue is. One of "low", "medium", or "high".
        category: What kind of problem it is. You MUST pick exactly one of
            these values based on the user's message:
            "database"    - database connection errors, slow or failing queries,
                            missing or corrupted data.
            "network"     - internet, Wi-Fi, VPN, DNS, timeouts, server unreachable.
            "login"       - cannot sign in, forgotten or expired password,
                            locked account, permission or access denied.
            "application" - an app crashes, freezes, shows errors, or a feature
                            is broken.
            "other"       - anything that does not clearly fit the above.

    Returns:
        The saved ticket as a dictionary, including its new id.
    """
    priority = priority.lower()
    if priority not in VALID_PRIORITIES:
        priority = "medium"

    category = (category or "other").lower()
    if category not in VALID_CATEGORIES:
        category = "other"

    tickets = list_tickets()
    ticket = {
        "id": len(tickets) + 1,
        "title": title,
        "description": description,
        "priority": priority,
        "category": category,
        "status": "open",
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    tickets.append(ticket)
    TICKETS_FILE.parent.mkdir(parents=True, exist_ok=True)
    TICKETS_FILE.write_text(json.dumps(tickets, indent=2), encoding="utf-8")
    return ticket


# Fake statuses for the demo. In real life this would call a monitoring system.
SERVICE_STATUS = {"database": "degraded", "email": "operational", "api": "down"}


def check_service_status(service_name: str) -> dict:
    """Look up whether a company service is currently up, down, or degraded.

    Use this when the user ASKS about a service's status, e.g. "Is the database
    down?" or "Is email working?". Do NOT use it to log a problem.

    Args:
        service_name: The service to check, e.g. "database", "email", or "api".

    Returns:
        A dict like {"service": "database", "status": "degraded"}. The status is
        "unknown" if the service name is not recognised.
    """
    name = service_name.strip().lower()
    return {"service": name, "status": SERVICE_STATUS.get(name, "unknown")}

def resolve_ticket(ticket_id: int) -> dict:
    """Mark a ticket as resolved. Called by the web UI, not by Gemini."""
    tickets = list_tickets()
    for ticket in tickets:
        if ticket["id"] == ticket_id:
            ticket["status"] = "resolved"
            TICKETS_FILE.write_text(json.dumps(tickets, indent=2), encoding="utf-8")
            return ticket
    return {"error": "Ticket not found"}