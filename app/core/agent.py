from langchain_core.tools import tool
from langchain_mcp_adapters.tools import load_mcp_tools
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt

from app.core.config import MAX_AGENT_ITERATIONS
from app.core.prompts import get_system_prompt
from app.services.graph.builder import create_agent as build_agent_graph
from app.services.playwright_service import PlaywrightMCPClient


@tool
def human_assistance(query: str) -> str:
    """Ask human for input/decision when you need their guidance to continue.

    Use when you need user's decision or input to proceed with task execution.
    After receiving response, CONTINUE the task - do not stop or complete.

    Args:
        query: Your question or request for the user

    Returns:
        User's response - use it to continue task execution
    """

    human_response = interrupt({"query": query})
    return human_response["data"]


async def create_agent(
    client: PlaywrightMCPClient, max_iterations=MAX_AGENT_ITERATIONS
):
    if not client.session:
        raise RuntimeError("Client session not initialized")

    checkpointer = InMemorySaver()

    tools = await load_mcp_tools(client.session)
    tools.append(human_assistance)

    recursion_limit = 2 * max_iterations + 1

    agent = build_agent_graph(
        tools=tools,
        system_prompt=get_system_prompt(),
        checkpointer=checkpointer,
    ).with_config(recursion_limit=recursion_limit)

    return agent
