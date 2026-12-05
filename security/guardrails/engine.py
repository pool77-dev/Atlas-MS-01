from pathlib import Path

from policy import PolicyStore
from validator import ActionValidator
from audit import AuditLogger
from rate_limiter import RateLimiter


BASE_DIR = Path(__file__).resolve().parent.parent

POLICY_DIR = BASE_DIR / "policies"
AUDIT_DIR = BASE_DIR / "audit" / "logs"


class GuardrailEngine:
    def __init__(self):
        self.policy = PolicyStore(POLICY_DIR)
        self.rate_limiter = RateLimiter(self.policy)
        self.validator = ActionValidator(
            self.policy,
            self.rate_limiter,
        )
        self.audit = AuditLogger(AUDIT_DIR)

    def check(self, action: str, payload=None):
        result = self.validator.validate(action, payload)

        self.audit.record(
            action=result.action,
            allowed=result.allowed,
            reason=result.reason,
        )

        return result


if __name__ == "__main__":
    engine = GuardrailEngine()

    tests = [
        "model.generate",
        "context.read",
        "system.shell",
        "secrets.read",
        "network.unrestricted",
        "unknown.action",
    ]

    for action in tests:
        result = engine.check(action)

        print(
            f"{action:25} "
            f"allowed={result.allowed} "
            f"reason={result.reason}"
        )
