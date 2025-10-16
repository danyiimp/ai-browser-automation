from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, SystemMessage

from app.core.config import (
    GUARDRAIL_LLM_MODEL,
    GUARDRAIL_LLM_PROVIDER,
)
from app.core.prompts import get_safety_system_prompt
from app.services.safety_classifier.models import SafetyAssessment


class SafetyClassifier:
    def __init__(self):
        self.llm = init_chat_model(
            GUARDRAIL_LLM_MODEL,
            model_provider=GUARDRAIL_LLM_PROVIDER,
        )

    async def assess_safety(self, user_request: str) -> SafetyAssessment:
        messages = [
            SystemMessage(content=get_safety_system_prompt()),
            HumanMessage(
                content=f"Assess this browser automation request:\n\n{user_request}"
            ),
        ]

        structured_llm = self.llm.with_structured_output(SafetyAssessment)
        result = await structured_llm.ainvoke(messages)

        if not isinstance(result, SafetyAssessment):
            raise

        return result

    async def is_safe(self, user_request: str) -> bool:
        assessment = await self.assess_safety(user_request)
        return assessment.safe
