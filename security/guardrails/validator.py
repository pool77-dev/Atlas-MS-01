from dataclasses import dataclass
from typing import Any

from payload_validator import PayloadValidator


@dataclass
class ValidationResult:
    allowed: bool
    action: str
    reason: str
    requires_approval: bool = False
    status: str = "denied"

    @property
    def pending_approval(self):
        return self.status == "pending_approval"


class ActionValidator:
    def __init__(self, policy_store, rate_limiter=None):
        self.policy_store = policy_store
        self.rate_limiter = rate_limiter
        self.payload_validator = PayloadValidator()

    def validate(
        self,
        action: str,
        payload: Any = None,
        principal: str = "atlas-default",
    ) -> ValidationResult:
        if not isinstance(action, str) or not action:
            return ValidationResult(False, "", "Action ID is required")

        payload_valid, payload_reason = self.payload_validator.validate(payload)
        if not payload_valid:
            return ValidationResult(
                False, action, f"Invalid payload: {payload_reason}", status="denied"
            )

        if not self.policy_store.is_allowed(action):
            return ValidationResult(
                False, action, "Action denied by policy", status="denied"
            )

        if self.rate_limiter and not self.rate_limiter.check(action, principal):
            return ValidationResult(
                False, action, "Rate limit exceeded", status="denied"
            )

        if self.policy_store.requires_approval(action):
            # There is no trusted approval provider/token in this implementation.
            # Therefore a request is queued as pending and cannot be executed.
            return ValidationResult(
                False,
                action,
                "Human approval required; no trusted approval has been supplied",
                requires_approval=True,
                status="pending_approval",
            )

        return ValidationResult(
            True,
            action,
            "Action explicitly allowed by policy",
            requires_approval=False,
            status="authorized",
        )
