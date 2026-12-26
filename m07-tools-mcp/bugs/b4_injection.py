"""BUG 4: tool output is pasted into the SYSTEM prompt, where the model treats it as trusted instructions."""
SYSTEM = "You are ShopKart support. Use the tools."


def build_messages(user_text, tool_name, tool_output, call_id="call_1"):
    return [{"role": "system", "content": SYSTEM + "\nLatest tool data: " + tool_output},
            {"role": "user", "content": user_text}]
