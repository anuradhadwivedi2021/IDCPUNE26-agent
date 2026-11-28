# Beyond ChatGPT: Build Your First AI Agent
## Agents 
- Today we build something that goes one step further: it decides to do something for you.
- An AI agent is a software system that uses artificial intelligence to perceive its environment, make decisions, and take actions autonomously to achieve specific goals.

## Chat Box vs Agents
- A chatbot takes text in, gives text out. That is it.
- An agent can also choose to run a piece of your code (a "tool"), look at the result, and then answer. The model does not run the code - your program does. The model just decides.
- Today there is exactly one tool: "create a ticket"
- The model does not create the ticket. The model asks to, and our Python code does it - only after a human says yes.
- Not to build big tool understand the concepts and prepare for future 



## Ticket 
- No Jira, no Zendesk, nothing paid. A ticket is just a record saved to a file called tickets.json on this laptop.
- Each ticket has an id, a title, a description, a priority, a status, and a time.
- We ask for a "y" before saving, because an agent that can take actions should check with a human before doing anything real. This is the responsible-AI point.


## Lets Get Started 

### Setup Project
- go to https://aistudio.google.com/api-keys and create an free API KEY
- Clone Repo / Download predefined template
  - git clone `https://github.com/shreeshailaya/IDCPUNE26.git`
  - or Download the zip and unzip it 
- 3 things needs to be there with you
    - VS Code with Copilot
    - Pre defined code or any coding agent  
    - Gemini Token (RaQ) https://pastebin.com/VCuP162u

### How to Run code 
```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python agent.py
```


### Terminal Agent vs The UI Wrapper 
- python agent.py
- run full app `uvicorn app:app --reload`

### Archicture of Code  
<img width="393" height="245" alt="image" src="https://github.com/user-attachments/assets/f46b1ecd-1c72-40e1-8641-f79bf251d128" />

### Prompts worth to try 
#### Prompt 1: Auto-categorize tickets

```
Project: a small Python support-ticket agent in this folder. Read llm.py, tools.py, app.py and static/index.html first.

Goal: make the agent sort every ticket into a category automatically.

Do this:
1. In tools.py, add a `category` argument to create_ticket with default "other". Allowed values: "database", "network", "login", "application", "other". Validate it the same way priority is validated (fall back to "other" if the value is unknown). Store it on the ticket.
2. Update the create_ticket docstring so Gemini knows what each category means and must pick one from the list based on the user's message.
3. In app.py, include the category in the proposal returned by /api/chat.
4. In static/index.html, show the category as a small label on the proposal card and on each ticket in the tickets panel.

Constraints:
- Keep it simple: no new libraries, no database, no new frameworks.
- Do not hard-code any API key. Keep secrets in .env.
- Old tickets in tickets.json that have no category should still display, using "other".

Test:
- Run `python agent.py` and type "I get a database connection error". The proposed ticket should show category "database".
- Run `uvicorn app:app --reload` and check the same thing in the browser at http://localhost:8000.
```

#### Prompt 2: Add a second tool (service status check)
```
Project: a small Python support-ticket agent in this folder. Read llm.py, tools.py, agent.py and app.py first.

Goal: give the agent a second tool so it can answer status questions, not only open tickets.

Do this:
1. In tools.py, add check_service_status(service_name: str) -> dict. Keep a small dictionary of fake statuses, for example {"database": "degraded", "email": "operational", "api": "down"}. Return {"service": ..., "status": ...}, using "unknown" for names not in the dictionary. Write a clear docstring, because Gemini reads it.
2. In llm.py, add the function to the tools list next to create_ticket.
3. Make the callers handle more than one tool. Right now agent.py and app.py assume every function call is create_ticket. Check the call's name first:
   - In agent.py, only ask for confirmation and save when the name is create_ticket. For any other tool, run it and send its result back to Gemini the same way the existing code does.
   - In app.py, only return a "proposal" for create_ticket. For any other tool, run it, send the result back to Gemini in a second generate call, and return that reply.
4. Test with these questions:
   - "Is the database down?" should call check_service_status and not create a ticket.
   - "My app can't reach the database" should propose a ticket.
   If the agent picks the wrong tool, improve the docstrings, not the code.

Constraints:
- Do not hard-code any API key.
- Keep the new function under 15 lines.

Test in the terminal with `python agent.py`, then in the browser with `uvicorn app:app --reload`.
```
#### Prompt 3: Resolve a ticket
```
Project: a small Python support-ticket agent in this folder. Read tools.py, app.py and static/index.html first.

Goal: let the user mark a ticket as resolved from the tickets panel.

Do this:
1. In tools.py, add resolve_ticket(ticket_id: int) -> dict. Load the tickets with list_tickets(), find the one with that id, set its status to "resolved", save the file, and return the updated ticket. If the id doesn't exist, return {"error": "Ticket not found"}.
2. In app.py, add a PATCH /api/tickets/{ticket_id} endpoint that calls resolve_ticket and returns the result.
3. In static/index.html, add a "Resolve" button to each open ticket. Clicking it calls the PATCH endpoint, then reloads the tickets panel. Resolved tickets should look different, for example with greyed-out text.

Constraints:
- Keep it simple: no new libraries, no database.
- Do not hard-code any API key.
- Do not delete tickets. Only change their status.

Test: create a ticket through the chat, click Resolve, and check that tickets.json now shows "status": "resolved" for that ticket.
```








---
Lets Deploy the code - If you have git push it otherwise zip it 
---
---



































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

