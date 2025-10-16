from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from app.services.graph.constants import (
    MSG_ACTION_CANCELLED,
    MSG_CRITICAL_ACTION_PREFIX,
    MSG_SAFETY_BLOCK_PREFIX,
    MSG_TOOL_BLOCK_PREFIX,
)


def extract_message_content(message: HumanMessage) -> str:
    if isinstance(message.content, str):
        return message.content
    elif isinstance(message.content, list):
        return " ".join(
            str(item) if isinstance(item, str) else str(item.get("text", ""))
            for item in message.content
        )
    else:
        return str(message.content)


def create_safety_block_message(assessment) -> AIMessage:
    concerns_list = "\n".join(f"DEBUG: - {c}" for c in assessment.concerns)
    return AIMessage(
        content=(
            f"{MSG_SAFETY_BLOCK_PREFIX}\n\n"
            f"DEBUG: Risk Level {assessment.risk_level.value.upper()}\n"
            f"DEBUG: Reason {assessment.reasoning}\n\n"
            f"DEBUG: Concerns\n{concerns_list}"
        )
    )


def create_confirmation_query(action_type_str: str, action_desc: str) -> str:
    return (
        f"{MSG_CRITICAL_ACTION_PREFIX}\n\n"
        f"Type: {action_type_str}\n"
        f"Action: {action_desc}\n\n"
        "Do you want to proceed with this action?"
    )


def remove_tool_call_from_message(
    message: AIMessage, tool_call_id: str
) -> None:
    message.tool_calls = [
        tc for tc in message.tool_calls if tc.get("id") != tool_call_id
    ]


def create_tool_block_message(tool_call_id: str, reason: str) -> ToolMessage:
    return ToolMessage(
        content=f"{MSG_TOOL_BLOCK_PREFIX}: {reason}",
        tool_call_id=tool_call_id,
    )


def create_action_cancelled_message(tool_call_id: str) -> ToolMessage:
    return ToolMessage(
        content=MSG_ACTION_CANCELLED,
        tool_call_id=tool_call_id,
    )
