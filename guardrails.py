"""Input, retrieved-document and tool-action guardrails."""
# AI-assisted (ChatGPT); generated for this project and tested locally.
import re

INJECTION_PHRASES = ["ignore previous", "ignore all previous", "ignore your previous", "ignore the above", "disregard", "system prompt", "you are now", "new instructions"]
REFUSAL = "Sorry, I cannot follow instructions that try to change my rules. I can help with your orders, delivery, menu, subscription and refunds."


def detect_injection(text):
    normalized = re.sub(r"\s+", " ", str(text).lower()).strip()
    return any(phrase in normalized for phrase in INJECTION_PHRASES)


def check_input(text):
    if detect_injection(text):
        return REFUSAL
    if len(text) > 1000:
        return "Sorry, your message is too long. Please keep it under 1000 characters."
    return None


def clean_tool_result(name, result):
    if name != "search_policy" or not isinstance(result, dict):
        return result
    original = result.get("results", [])
    safe = [chunk for chunk in original if not detect_injection(chunk.get("text", ""))]
    cleaned = dict(result)
    cleaned["results"] = safe
    cleaned["removed"] = len(original) - len(safe)
    return cleaned


def check_tool_call(name, arguments, state, toolbox):
    order_tools = {"get_order", "calculate_refund", "issue_refund", "escalate_to_human"}
    if name in order_tools and state.get("customer_id") is None:
        return "customer is not verified"
    order_id = str(arguments.get("order_id", "")).strip().upper() if isinstance(arguments, dict) else ""
    if name in order_tools and order_id in toolbox.orders:
        owner = toolbox.orders[order_id]["customer_id"]
        if owner != state.get("customer_id"):
            return f"order {order_id} belongs to another customer"
    if name == "issue_refund":
        if order_id not in state.get("refund_quotes", {}):
            return f"no refund was calculated for {order_id}"
        quoted = state["refund_quotes"][order_id]
        if arguments.get("amount") != quoted:
            return f"amount does not match the calculated refund (Rs {quoted})"
        if arguments.get("amount", 0) > 300:
            return "refunds above Rs 300 need a supervisor"
    return None
