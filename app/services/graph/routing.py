from langchain_core.messages import AIMessage
from langgraph.graph import END

from app.services.graph.constants import (
    NODE_AGENT,
    NODE_TOOL_SAFEGUARD,
    NODE_TOOLS,
)


def should_continue_after_safety(state) -> str:
    if not state["guardrail_state"].safety_check_passed:
        return END
    return NODE_AGENT


def should_continue_after_agent(state) -> str:
    last_message = state["messages"][-1]
    if isinstance(last_message, AIMessage) and last_message.tool_calls:
        return NODE_TOOL_SAFEGUARD
    return END


def should_continue_after_safeguard(state) -> str:
    last_message = state["messages"][-1]

    if isinstance(last_message, AIMessage) and last_message.tool_calls:
        return NODE_TOOLS
    return NODE_AGENT
