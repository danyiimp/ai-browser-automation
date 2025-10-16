from langchain_core.messages import AIMessage, HumanMessage
from langgraph.types import interrupt

from app.services.graph.messages import (
    create_action_cancelled_message,
    create_confirmation_query,
    create_safety_block_message,
    create_tool_block_message,
    extract_message_content,
    remove_tool_call_from_message,
)


def create_safety_check_node(safety_classifier):
    async def safety_check_node(state):
        user_messages = [
            msg for msg in state["messages"] if isinstance(msg, HumanMessage)
        ]
        if not user_messages:
            state["guardrail_state"].safety_check_passed = True
            return state

        user_request = extract_message_content(user_messages[-1])
        assessment = await safety_classifier.assess_safety(user_request)

        state["guardrail_state"].safety_assessment = assessment
        state["guardrail_state"].safety_check_passed = assessment.safe

        if not assessment.safe:
            state["messages"].append(create_safety_block_message(assessment))

        return state

    return safety_check_node


def create_agent_node(llm_with_tools, system_prompt):
    async def agent_node(state):
        messages = [HumanMessage(content=system_prompt)] + state["messages"]

        response = await llm_with_tools.ainvoke(messages)
        state["messages"].append(response)
        state["guardrail_state"].actions_count += 1

        return state

    return agent_node


def create_tool_safeguard_node(tool_guard):
    async def tool_safeguard_node(state):
        last_message = state["messages"][-1]
        if (
            not isinstance(last_message, AIMessage)
            or not last_message.tool_calls
        ):
            return state

        for tool_call in last_message.tool_calls:
            tool_name = tool_call.get("name", "")
            tool_args = tool_call.get("args", {})
            tool_call_id = tool_call.get("id", "")

            if not tool_call_id:
                continue

            validation_result = tool_guard.validate_tool_call(
                tool_name, tool_args
            )
            state["guardrail_state"].tool_validations[tool_call_id] = (
                validation_result
            )

            if not validation_result.allowed:
                if validation_result.requires_confirmation:
                    action_desc = tool_args.get("element", tool_name)
                    action_type_str = (
                        validation_result.action_type.value.title()
                        if validation_result.action_type
                        else "Unknown"
                    )

                    confirmation_query = create_confirmation_query(
                        action_type_str, action_desc
                    )
                    state["guardrail_state"].confirmations_requested += 1

                    human_response = interrupt(
                        {
                            "query": confirmation_query,
                            "interrupt_type": "critical_action_confirmation",
                            "action_type": action_type_str,
                            "action_desc": action_desc,
                        }
                    )
                    response_text = (
                        human_response.get("data", "").strip().lower()
                    )

                    if response_text != "yes":
                        state["messages"].append(
                            create_action_cancelled_message(tool_call_id)
                        )
                        remove_tool_call_from_message(
                            last_message, tool_call_id
                        )
                else:
                    state["messages"].append(
                        create_tool_block_message(
                            tool_call_id, validation_result.reason
                        )
                    )
                    remove_tool_call_from_message(last_message, tool_call_id)

        return state

    return tool_safeguard_node
