"""A tiny AI agent that chats, checks service status, and can create a ticket.

The whole idea in one file:
  1. You type a message.
  2. Gemini decides: just reply, OR call a tool (create_ticket / check_service_status).
  3. For create_ticket we show the draft and ask for a "y" first.
  4. We run the tool ourselves, hand the result back to Gemini, and it
     writes the final answer.

Automatic function calling is turned OFF on purpose, so the room can SEE
each step instead of it happening invisibly inside the library.
"""

from google.genai import types

from llm import generate
from tools import create_ticket, check_service_status


def run_tool_with_confirmation(function_call) -> dict:
    """Show the draft ticket, ask for confirmation, then run the tool."""
    args = dict(function_call.args)
    print("\n  [Agent wants to create a ticket]")
    print(f"    title       : {args.get('title')}")
    print(f"    description : {args.get('description')}")
    print(f"    priority    : {args.get('priority', 'medium')}")
    print(f"    category    : {args.get('category', 'other')}")

    answer = input("  Create this ticket? (y/n): ").strip().lower()
    if answer != "y":
        return {"status": "cancelled", "reason": "The user declined to create the ticket."}

    ticket = create_ticket(**args)
    print(f"  [Saved ticket #{ticket['id']} to tickets.json]\n")
    return ticket


def run_tool(function_call) -> dict:
    """Pick the right tool by name. Only create_ticket needs a human 'y'."""
    if function_call.name == "create_ticket":
        return run_tool_with_confirmation(function_call)

    if function_call.name == "check_service_status":
        args = dict(function_call.args)
        result = check_service_status(**args)
        print(f"\n  [Agent checked service status] {result}\n")
        return result

    return {"error": f"Unknown tool: {function_call.name}"}


def main():
    print("Support agent ready. Describe a problem, or just say hi. Type 'quit' to exit.\n")
    history = []

    while True:
        user_text = input("You: ").strip()
        if user_text.lower() in ("quit", "exit"):
            print("Goodbye.")
            break
        if not user_text:
            continue

        history.append(types.Content(role="user", parts=[types.Part(text=user_text)]))
        response = generate(history)

        # Did Gemini ask to use a tool?
        if response.function_calls:
            call = response.function_calls[0]
            # Keep the model's tool request in the conversation.
            history.append(response.candidates[0].content)

            result = run_tool(call)

            # Hand the tool's result back so Gemini can write the final answer.
            # NOTE: the Gemini API only accepts the roles "user" and "model",
            # so the function result is sent with role="user".
            history.append(
                types.Content(
                    role="user",
                    parts=[types.Part.from_function_response(name=call.name, response=result)],
                )
            )
            response = generate(history)

        history.append(response.candidates[0].content)
        print(f"Agent: {response.text}\n")


if __name__ == "__main__":
    main()