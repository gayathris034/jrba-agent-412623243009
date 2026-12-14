"""Helper functions for the Kurinji support agent (Task 4 fixes)."""
# AI-assisted (ChatGPT); generated for this project and tested locally.
import json
import math
import re


def parse_tool_call(text):
    """Extract the first complete JSON object from model text."""
    start = text.find("{")
    if start == -1:
        return None
    depth = 0
    in_string = False
    escaped = False
    for index in range(start, len(text)):
        char = text[index]
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            continue
        if char == '"':
            in_string = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                data = json.loads(text[start:index + 1])
                return data["name"], data.get("arguments", {})
    return None


def trim_history(messages, max_messages):
    if not messages or max_messages <= 0:
        return messages[:1] if messages else []
    if len(messages) <= max_messages:
        return list(messages)
    if max_messages == 1:
        return [messages[0]]
    return [messages[0]] + list(messages[-(max_messages - 1):])


def should_stop(step, max_steps, response):
    return not response.get("tool_calls") or step >= max_steps


def is_repeated_call(previous, current):
    if previous is None:
        return False
    return previous.get("name") == current.get("name") and previous.get("arguments", {}) == current.get("arguments", {})


def estimate_tokens(text):
    return math.ceil(len(text) / 4)


def redact_phone(text):
    return re.sub(r"\b[6-9]\d{9}\b", lambda m: "XXXXXX" + m.group(0)[-4:], text)
