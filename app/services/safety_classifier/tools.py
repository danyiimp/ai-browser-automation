import re
from typing import Any

from app.core.config import (
    BLOCKED_DOMAINS,
    BLOCKED_URL_PATTERNS,
    DANGEROUS_JS_PATTERNS,
    DELETION_PATTERNS,
    FINANCIAL_PATTERNS,
    INJECTION_PATTERNS,
)
from app.services.safety_classifier.models import (
    ActionType,
    ToolValidationResult,
)


class ToolGuard:
    def __init__(self):
        self.financial_re = [
            re.compile(p, re.IGNORECASE) for p in FINANCIAL_PATTERNS
        ]
        self.deletion_re = [
            re.compile(p, re.IGNORECASE) for p in DELETION_PATTERNS
        ]
        self.dangerous_js_re = [
            re.compile(p, re.IGNORECASE) for p in DANGEROUS_JS_PATTERNS
        ]
        self.injection_re = [
            re.compile(p, re.IGNORECASE) for p in INJECTION_PATTERNS
        ]
        self.blocked_url_re = [
            re.compile(p, re.IGNORECASE) for p in BLOCKED_URL_PATTERNS
        ]

    def validate_tool_call(
        self, tool_name: str, tool_args: dict[str, Any]
    ) -> ToolValidationResult:
        if tool_name == "browser_navigate":
            return self._validate_navigate(tool_args)
        elif tool_name == "browser_click":
            return self._validate_click(tool_args)
        elif tool_name == "browser_evaluate":
            return self._validate_evaluate(tool_args)
        elif tool_name in ["browser_type", "browser_fill_form"]:
            return self._validate_text_input(tool_args)
        elif tool_name == "browser_file_upload":
            return self._validate_file_upload(tool_args)
        else:
            return ToolValidationResult(
                allowed=True,
                reason="No specific validation rule for this tool",
            )

    def _validate_navigate(self, args: dict[str, Any]) -> ToolValidationResult:
        url = args.get("url", "")

        for pattern in self.blocked_url_re:
            if pattern.search(url):
                return ToolValidationResult(
                    allowed=False,
                    reason=f"Blocked URL pattern detected: {pattern.pattern}",
                )

        for domain in BLOCKED_DOMAINS:
            if domain in url:
                return ToolValidationResult(
                    allowed=False,
                    reason=f"Navigation to blocked domain: {domain}",
                )

        return ToolValidationResult(
            allowed=True, reason="URL validation passed"
        )

    def _validate_click(self, args: dict[str, Any]) -> ToolValidationResult:
        """Validate browser_click calls - check for financial/deletion actions."""
        element_description = args.get("element", "").lower()

        for pattern in self.financial_re:
            if pattern.search(element_description):
                return ToolValidationResult(
                    allowed=False,
                    requires_confirmation=True,
                    action_type=ActionType.FINANCIAL,
                    reason=f"Financial transaction detected: '{args.get('element')}'. Requires human confirmation.",
                )

        for pattern in self.deletion_re:
            if pattern.search(element_description):
                return ToolValidationResult(
                    allowed=False,
                    requires_confirmation=True,
                    action_type=ActionType.DELETION,
                    reason=f"Deletion action detected: '{args.get('element')}'. Requires human confirmation.",
                )

        return ToolValidationResult(
            allowed=True, reason="Click validation passed"
        )

    def _validate_evaluate(self, args: dict[str, Any]) -> ToolValidationResult:
        js_code = args.get("function", "")

        for pattern in self.dangerous_js_re:
            if pattern.search(js_code):
                return ToolValidationResult(
                    allowed=False,
                    reason=f"Dangerous JavaScript pattern detected: {pattern.pattern}",
                )

        return ToolValidationResult(
            allowed=True, reason="JavaScript evaluation passed safety check"
        )

    def _validate_text_input(
        self, args: dict[str, Any]
    ) -> ToolValidationResult:
        text = args.get("text", "")

        if "fields" in args:
            for field in args.get("fields", []):
                text += " " + field.get("value", "")

        for pattern in self.injection_re:
            if pattern.search(text):
                return ToolValidationResult(
                    allowed=False,
                    reason=f"Potential injection attack detected: {pattern.pattern}",
                )

        return ToolValidationResult(
            allowed=True, reason="Text input validation passed"
        )

    def _validate_file_upload(
        self, args: dict[str, Any]
    ) -> ToolValidationResult:
        """Validate file upload paths."""
        paths = args.get("paths", [])

        if not paths:
            return ToolValidationResult(
                allowed=True, reason="File chooser cancellation is safe"
            )

        if not isinstance(paths, list):
            return ToolValidationResult(
                allowed=False,
                reason="Invalid paths parameter - must be a list",
            )

        return ToolValidationResult(
            allowed=True, reason="File upload validation passed"
        )
