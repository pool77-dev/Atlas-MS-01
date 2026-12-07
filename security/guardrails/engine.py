import os
from pathlib import Path

from policy import PolicyStore
from validator import ActionValidator
from audit import AuditLogger
from redis_rate_limiter import RedisRateLimiter
from approval_store import ApprovalStore
from tool_gateway import ToolGateway


BASE_DIR = Path(__file__).resolve().parent.parent
POLICY_DIR = BASE_DIR / "policies"
AUDIT_DIR = BASE_DIR / "guardrails" / "audit" / "logs"


class GuardrailEngine:
    """Production Guardrails engine; rate-limited actions require shared Redis."""

    def __init__(self):
        self.policy = PolicyStore(POLICY_DIR)
        self.rate_limiter = RedisRateLimiter(
            self.policy,
            host=os.environ.get("REDIS_HOST"),
            port=os.environ.get("REDIS_PORT", "6379"),
            password=os.environ.get("REDIS_PASSWORD"),
        )
        self.validator = ActionValidator(self.policy, self.rate_limiter)
        self.audit = AuditLogger(AUDIT_DIR)
        self.approvals = ApprovalStore(
            os.environ.get(
                "ATLAS_APPROVAL_DB",
                str(BASE_DIR.parent / "data" / "guardrails" / "approvals.sqlite3"),
            )
        )
        self.gateway = ToolGateway(
            self.policy, self.rate_limiter, self.audit, self.approvals
        )

    def check(self, action: str, payload=None, principal="atlas-default"):
        result = self.validator.validate(action, payload, principal=principal)
        self.audit.record(
            action=result.action,
            allowed=result.allowed,
            reason=result.reason,
            status=result.status,
            principal=principal,
        )
        return result

    def authorize_tool(self, tool_name, payload=None, principal="atlas-default",
                       approval_id=None):
        return self.gateway.authorize(
            tool_name, payload, principal=principal, approval_id=approval_id
        )

    def close(self):
        self.rate_limiter.close()


if __name__ == "__main__":
    engine = GuardrailEngine()
    try:
        for action in (
            "model.generate", "context.read", "system.shell",
            "secrets.read", "network.unrestricted", "unknown.action",
        ):
            result = engine.check(action)
            print(
                f"{action:25} | allowed={result.allowed} | "
                f"status={result.status} | {result.reason}"
            )
    finally:
        engine.close()
