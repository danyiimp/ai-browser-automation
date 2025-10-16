from enum import Enum

from pydantic import BaseModel, Field


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class SafetyAssessment(BaseModel):
    safe: bool = Field(description="Whether the request is safe to execute")
    risk_level: RiskLevel = Field(description="Risk level of the request")
    reasoning: str = Field(description="Explanation of the safety assessment")
    concerns: list[str] = Field(
        default_factory=list,
        description="Specific security concerns identified",
    )


class ActionType(str, Enum):
    FINANCIAL = "financial"
    DELETION = "deletion"
    SYSTEM_MODIFICATION = "system_modification"


class ToolValidationResult(BaseModel):
    allowed: bool = Field(description="Whether the tool call is allowed")
    requires_confirmation: bool = Field(
        default=False,
        description="Whether human confirmation is required",
    )
    action_type: ActionType | None = Field(
        default=None, description="Type of action if confirmation required"
    )
    reason: str = Field(description="Reason for the validation result")
    modified_args: dict | None = Field(
        default=None,
        description="Modified arguments if sanitization was applied",
    )


class GuardrailState(BaseModel):
    safety_check_passed: bool = False
    safety_assessment: SafetyAssessment | None = None
    tool_validations: dict[str, ToolValidationResult] = Field(
        default_factory=dict
    )
    actions_count: int = 0
    navigations_count: int = 0
    confirmations_requested: int = 0
