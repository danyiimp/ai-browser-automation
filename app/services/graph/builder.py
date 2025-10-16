from typing import Annotated, TypedDict

from langchain.chat_models import init_chat_model
from langchain_core.messages import BaseMessage
from langchain_core.tools import BaseTool
from langgraph.graph import StateGraph, add_messages
from langgraph.graph.state import CompiledStateGraph
from langgraph.prebuilt import ToolNode

from app.core.config import LLM_MODEL, LLM_PROVIDER
from app.services.graph.constants import (
    NODE_AGENT,
    NODE_SAFETY_CHECK,
    NODE_TOOL_SAFEGUARD,
    NODE_TOOLS,
)
from app.services.graph.nodes import (
    create_agent_node,
    create_safety_check_node,
    create_tool_safeguard_node,
)
from app.services.graph.routing import (
    should_continue_after_agent,
    should_continue_after_safeguard,
    should_continue_after_safety,
)
from app.services.safety_classifier.models import GuardrailState
from app.services.safety_classifier.service import SafetyClassifier
from app.services.safety_classifier.tools import ToolGuard


class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    guardrail_state: GuardrailState


def create_agent(
    tools: list[BaseTool],
    system_prompt: str,
    checkpointer=None,
) -> CompiledStateGraph:
    llm = init_chat_model(LLM_MODEL, model_provider=LLM_PROVIDER)
    llm_with_tools = llm.bind_tools(tools)

    safety_classifier = SafetyClassifier()
    tool_guard = ToolGuard()

    safety_check_node = create_safety_check_node(safety_classifier)
    agent_node = create_agent_node(llm_with_tools, system_prompt)
    tool_safeguard_node = create_tool_safeguard_node(tool_guard)
    tool_node = ToolNode(tools)

    workflow = StateGraph(AgentState)

    workflow.add_node(NODE_SAFETY_CHECK, safety_check_node)
    workflow.add_node(NODE_AGENT, agent_node)
    workflow.add_node(NODE_TOOL_SAFEGUARD, tool_safeguard_node)
    workflow.add_node(NODE_TOOLS, tool_node)

    workflow.set_entry_point(NODE_SAFETY_CHECK)
    workflow.add_conditional_edges(
        NODE_SAFETY_CHECK, should_continue_after_safety
    )
    workflow.add_conditional_edges(NODE_AGENT, should_continue_after_agent)
    workflow.add_conditional_edges(
        NODE_TOOL_SAFEGUARD, should_continue_after_safeguard
    )
    workflow.add_edge(NODE_TOOLS, NODE_AGENT)

    return workflow.compile(checkpointer=checkpointer)
