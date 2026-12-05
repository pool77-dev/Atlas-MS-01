from dataclasses import dataclass
from typing import Any


@dataclass
class ValidationResult:
    allowed: bool
    action: str
    reason: str
    requires_approval: bool = False


class ActionValidator:
    def __init__(self, policy_store, rate_limiter=None):
        self.policy_store = policy_store
        self.rate_limiter = rate_limiter

    def validate(self, action: str, payload: Any = None) -> ValidationResult:
        if not action:
            return ValidationResult(
                allowed=False,
                action="",
                reason="Action ID is required",
            )

        if not self.policy_store.is_allowed(action):
            return ValidationResult(
                allowed=False,
                action=action,
                reason="Action denied by policy",
            )

        if self.rate_limiter and not self.rate_limiter.check(action):
            return ValidationResult(
                allowed=False,
                action=action,
                reason="Rate limit exceeded",
            )

        return ValidationResult(
            allowed=True,
            action=action,
            reason="Action explicitly allowed by policy",
            requires_approval=self.policy_store.requires_approval(action),
        )
