# Beyond ChatGPT: Build Your First AI Agent

A tiny Python agent that chats with you and, when you report a problem, decides to
create a support ticket. It uses a free Google Gemini key and writes tickets to a
local `tickets.json` file. No paid tools, no frameworks.

The whole point: a chatbot only *talks*; an agent can *take an action*. Here the
action is creating a ticket.

There are two ways to run it:

- **Terminal** (`agent.py`) - best for the live-coding part of the workshop.
- **Web app** (`app.py` + `static/index.html`) - a page with a chat and a live
  tickets panel, meant for hosting on Dokploy.

## What is in here

| File | What it does |
| --- | --- |
| `agent.py` | Terminal chat loop. Talks to Gemini and runs the tool when asked. |
| `app.py` | FastAPI web app: chat + tickets panel, same agent idea over HTTP. |
| `static/index.html` | The single-page UI (chat on the left, tickets on the right). |
| `llm.py` | Shared Gemini client, system instruction, and tool wiring. |
| `tools.py` | The one tool: `create_ticket()` writes to `tickets.json`. |
| `.env.example` | Template for your secret key. Copy to `.env`. |
| `requirements.txt` | `google-genai`, `python-dotenv`, `fastapi`, `uvicorn`. |
| `Dockerfile` / `docker-compose.yml` | For hosting the web app (e.g. on Dokploy). |

## Setup (Windows / PowerShell)

1. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install the two libraries:

   ```powershell
   pip install -r requirements.txt
   ```

3. Create your `.env` from the template:

   ```powershell
   copy .env.example .env
   ```

4. Get a free key from [Google AI Studio](https://aistudio.google.com/apikey),
   then paste it into `.env` after `GEMINI_API_KEY=`.

5. Run the agent:

   ```powershell
   python agent.py
   ```

## Try it

Type these in the chat:

- `hello` — the agent just replies. No ticket is created.
- `My application is not working. I am getting a database connection error.` —
  the agent decides to create a ticket, shows you the draft, and asks you to
  confirm with `y` before saving.

Type `quit` to exit. Open `tickets.json` to see what was saved.

## Run the web app locally

With the venv active and `.env` filled in:

```powershell
uvicorn app:app --reload
```

Open http://localhost:8000. Chat on the left; when the agent proposes a ticket,
click **Create ticket** to approve it, and it appears in the panel on the right.

## Host on Dokploy

The web app ships as one container.

1. Push this folder to a Git repository Dokploy can reach.
2. In Dokploy, create a **Compose** application pointing at this repo (it uses
   `docker-compose.yml`).
3. Set the environment variables in Dokploy's **Environment** tab (do not commit
   the real key):
   - `GEMINI_API_KEY` - the shared free key.
   - `GEMINI_MODEL` - `gemini-2.5-flash`.
4. Deploy. Dokploy builds the image and routes its domain to port `8000`.

Tickets persist in the `tickets-data` Docker volume, so they survive restarts
and redeploys. To build and run it yourself first:

```powershell
docker compose up --build
```

