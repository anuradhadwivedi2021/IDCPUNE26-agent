"""Web version of the support agent, for hosting on Dokploy.

Same agent idea as the CLI (agent.py), but served over HTTP with a small web UI:
  - The chat asks Gemini what to do.
  - When Gemini wants to open a ticket, we send the draft back to the browser
    as a "proposal" instead of saving it straight away.
  - The user clicks "Create ticket" to confirm, and only then do we save it.
  - For harmless read-only tools (check_service_status) we just run them and
    send Gemini's answer back.
  - The tickets panel always shows what is on disk, and each open ticket has a
    "Resolve" button (a status change only, tickets are never deleted).

Keeping the human in the loop (the confirm click) is the whole point: an agent
can take actions, but a person approves the real one.
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from google.genai import types
from pydantic import BaseModel

from llm import generate
from tools import create_ticket, list_tickets, check_service_status, resolve_ticket

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(title="Build Your First AI Agent")

# Read-only tools that run right away, no confirmation needed.
SAFE_TOOLS = {"check_service_status": check_service_status}


class Turn(BaseModel):
    role: str  # "user" or "model"
    text: str


class ChatRequest(BaseModel):
    history: list[Turn]


class TicketRequest(BaseModel):
    title: str
    description: str
    priority: str = "medium"
    category: str = "other"


def _to_contents(history: list[Turn]):
    """Turn the browser's simple history into Gemini Content objects."""
    role_map = {"user": "user", "model": "model", "assistant": "model"}
    return [
        types.Content(role=role_map.get(t.role, "user"), parts=[types.Part(text=t.text)])
        for t in history
    ]


@app.post("/api/chat")
def chat(req: ChatRequest):
    """One agent turn. Either a plain reply, or a ticket proposal to confirm."""
    contents = _to_contents(req.history)
    response = generate(contents)

    if response.function_calls:
        call = response.function_calls[0]
        args = dict(call.args)

        # create_ticket: never run it here, send a proposal for the user to approve.
        if call.name == "create_ticket":
            return {
                "type": "proposal",
                "proposal": {
                    "title": args.get("title", ""),
                    "description": args.get("description", ""),
                    "priority": args.get("priority", "medium"),
                    "category": args.get("category", "other"),
                },
            }

        # Any other tool: run it, give the result back to Gemini, return its reply.
        tool = SAFE_TOOLS.get(call.name)
        result = tool(**args) if tool else {"error": f"Unknown tool: {call.name}"}
        contents.append(response.candidates[0].content)
        # The Gemini API only accepts roles "user" and "model".
        contents.append(
            types.Content(
                role="user",
                parts=[types.Part.from_function_response(name=call.name, response=result)],
            )
        )
        final = generate(contents)
        return {"type": "reply", "reply": final.text or "Done."}

    return {"type": "reply", "reply": response.text}


@app.get("/api/tickets")
def get_tickets():
    """List every saved ticket for the side panel."""
    return list_tickets()


@app.post("/api/tickets")
def post_ticket(req: TicketRequest):
    """Confirmed by the user: actually save the ticket."""
    return create_ticket(req.title, req.description, req.priority, req.category)


@app.patch("/api/tickets/{ticket_id}")
def patch_ticket(ticket_id: int):
    """Mark a ticket as resolved (status change only, tickets are never deleted)."""
    return resolve_ticket(ticket_id)


@app.get("/")
def index():
    return FileResponse(STATIC_DIR / "index.html")


app.mount("/", StaticFiles(directory=STATIC_DIR), name="static")