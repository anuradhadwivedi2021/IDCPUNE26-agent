# Beyond ChatGPT: Build Your First AI Agent

**Presenter script - 90 minutes.** This is what you read from. No separate slide
deck needed; show this, the code editor, and the terminal.

**One message for the whole session:**
> AI is not just about generating answers. It is about building systems that can take action.

---

## 0:00 - 0:08 | Who you are, and the one idea

**Say:**
- Two-minute intro: software / data engineer, Python, automation. You got curious
  about how AI can actually *do* things, not just talk.
- "Everyone here has used ChatGPT. It answers questions. Today we build something
  that goes one step further: it decides to *do* something for you."
- The thing we build: you describe an IT problem, and the AI creates a support
  ticket on its own.

**Show:** Just you. Maybe the title line above on screen.

---

## 0:08 - 0:20 | Chatbot vs agent

**Say:**
- A chatbot takes text in, gives text out. That is it.
- An agent can also *choose to run a piece of your code* (a "tool"), look at the
  result, and then answer. The model does not run the code - your program does.
  The model just decides.
- Today there is exactly one tool: "create a ticket". That is enough to show the idea.

**Show this diagram:**

```mermaid
flowchart LR
  user[User chat] --> agent[Python agent]
  agent --> gemini[Gemini]
  gemini -->|"just chatting"| reply[Text reply]
  gemini -->|"problem reported"| call[create_ticket]
  call --> confirm[You type yes]
  confirm --> file[tickets.json]
  file --> reply
```

**Key line:** "The model does not create the ticket. The model *asks* to, and our
Python code does it - only after a human says yes."

---

## 0:20 - 0:28 | What is a ticket here (keep it concrete)

**Say:**
- No Jira, no Zendesk, nothing paid. A ticket is just a record saved to a file
  called `tickets.json` on this laptop.
- Each ticket has an id, a title, a description, a priority, a status, and a time.
- We ask for a "y" before saving, because an agent that can take actions should
  check with a human before doing anything real. This is the responsible-AI point.

**Show:** Open `tools.py`. Point at the docstring in `create_ticket`.
"Gemini reads this docstring to understand what the tool does and what to pass in."

---

## 0:28 - 1:05 | Live coding (the main event)

Build or walk through the code in four beats. If you prepared the files already,
reveal them one at a time instead of typing from scratch.

### Beat 1 (0:28 - 0:38): Say hello to Gemini, no tools yet
- Show `.env.example` and explain the key lives in `.env`, never in code, never on
  a slide. Everyone uses the shared free key from Google AI Studio.
- Show the top of `agent.py`: load the key, create the client, pick the model.
- Point out `client = genai.Client(api_key=...)` - this is the whole connection.

### Beat 2 (0:38 - 0:48): The tool
- Back to `tools.py`. Walk through `create_ticket`: validate priority, build the
  dictionary, append to the list, write the file.
- "This is plain Python. Nothing AI about it. The AI part is *deciding* to call it."

### Beat 3 (0:48 - 0:58): Hand the tool to the model
- In `agent.py`, show `tools=[create_ticket]` in the config.
- Show `automatic_function_calling=...(disable=True)` and explain *why*: "The library
  could run the function for us silently. We turn that off so you can watch every step."
- Show the `SYSTEM_INSTRUCTION`: only make a ticket when there is a real problem.

### Beat 4 (0:58 - 1:05): The loop
- Walk the `while True` loop slowly:
  1. Read the user's message, add it to `history`.
  2. Call Gemini.
  3. If `response.function_calls` exists, the model wants the tool.
  4. We show the draft, ask for `y`, run the function ourselves.
  5. We send the result back with `Part.from_function_response`, call Gemini again.
  6. Gemini writes the final sentence.
- "That round trip - model decides, we run, we report back, model concludes - is
  the entire idea of an agent."

---

## 1:05 - 1:20 | Run it live

**Do this in the terminal:**

1. `python agent.py`
2. Type `hello`.
   - Agent just replies. **Open `tickets.json` - nothing changed.** Say: "A greeting
     is not a problem, so no action."
3. Type: `My application is not working. I am getting a database connection error.`
   - The agent prints a draft ticket and asks to confirm. Type `y`.
   - **Open `tickets.json` - the ticket is there.** Read it out loud.
4. (Optional) Run it again and type `n` at the confirm prompt to show the human can refuse.

**This is the moment people remember. Let it land.**

---

## 1:20 - 1:30 | What you just saw + Q&A

**Say:**
- One sentence: "An agent is a language model that can choose to run your code,
  use the result, and keep going."
- Where to go next (do NOT teach these today, just name them):
  - More tools: check service status, search an FAQ, send an email draft.
  - A real knowledge base instead of one file.
  - Later: frameworks like LangChain, and RAG with vector databases.
- Repeat the message: AI is not just about answers. It is about taking action.
- Questions.

---

## Backup plan (if the internet or API fails)

- Keep a `tickets.json` from your rehearsal already filled with one ticket.
- Walk the same code on screen and read the rehearsal ticket as if it just ran.
- The teaching points (chatbot vs agent, the decision loop, human approval) do not
  need a live call to make sense.

## Checklist before you start

- [ ] `.env` has the real key; test one run this morning.
- [ ] `tickets.json` deleted (or reset) so the live demo starts clean.
- [ ] Editor font large enough to read from the back.
- [ ] Terminal and editor both visible.
