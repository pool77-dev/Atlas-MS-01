from pathlib import Path
import os

from audit import AuditLogger
from path_guard import PathGuard
from payload_validator import PayloadValidator
from redis_rate_limiter import RedisRateLimiter
from validator import ActionValidator


class ToolGateway:
    def __init__(self, policy_store, rate_limiter=None, audit_logger=None, approval_store=None):
        self.policy_store = policy_store
        self.approval_store = approval_store
        self.payload_validator = PayloadValidator()
        self.rate_limiter = rate_limiter or RedisRateLimiter(
            policy_store,
            host=os.environ.get("REDIS_HOST"),
            port=os.environ.get("REDIS_PORT", "6379"),
            password=os.environ.get("REDIS_PASSWORD"),
        )
        self.action_validator = ActionValidator(policy_store, self.rate_limiter)

        base_dir = Path(__file__).resolve().parent.parent
        audit_dir = base_dir / "guardrails" / "audit" / "logs"
        self.audit = audit_logger or AuditLogger(audit_dir)

    def get_tool(self, tool_name):
        return self.policy_store.get_tool(tool_name)

    def _result(
        self, tool_name, action, allowed, requires_approval, status, reason,
        principal="atlas-default",
    ):
        self.audit.record(
            action=action or f"tool.{tool_name}",
            allowed=allowed,
            reason=reason,
            source="atlas-tool-gateway",
            status=status,
            tool=tool_name,
            principal=principal,
        )
        return {
            "allowed": allowed,
            "tool": tool_name,
            "action": action,
            "requires_approval": requires_approval,
            "pending_approval": status == "pending_approval",
            "status": status,
            "reason": reason,
        }

    def authorize(self, tool_name, payload=None, principal="atlas-default", approval_id=None):
        tool = self.get_tool(tool_name)
        if not isinstance(tool, dict):
            return self._result(
                tool_name, None, False, False, "denied", "Unknown tool", principal
            )

        valid, reason = self.payload_validator.validate(payload)
        if not valid:
            return self._result(
                tool_name, tool.get("action"), False, False, "denied", reason, principal
            )

        action = tool.get("action")
        if not isinstance(action, str) or not action:
            return self._result(
                tool_name, None, False, False, "denied",
                "Tool has no valid action mapping", principal
            )

        # A tool cannot weaken the action-level approval requirement.
        requires_approval = (
            bool(tool.get("requires_approval", False))
            or self.policy_store.requires_approval(action)
        )

        # Enforce both the global path policy and the narrower tool-specific roots.
        if isinstance(payload, dict) and "path" in payload:
            access = "write" if action == "document.write" else "read"
            global_roots = self.policy_store.allowed_paths_for(access)
            tool_roots = tool.get("allowed_roots", [])
            if tool_roots:
                effective_roots = []
                for global_root in global_roots:
                    global_path = Path(global_root).expanduser().resolve()
                    for tool_root in tool_roots:
                        tool_path = Path(tool_root).expanduser().resolve()
                        if tool_path == global_path or global_path in tool_path.parents:
                            effective_roots.append(tool_path)
                        elif global_path in tool_path.parents:
                            effective_roots.append(global_path)
            else:
                effective_roots = global_roots

            guard = PathGuard(effective_roots, self.policy_store.denied_paths())
            if not guard.is_allowed(payload["path"]):
                return self._result(
                    tool_name, action, False, requires_approval, "denied",
                    "Path denied by global or tool policy", principal
                )

        validation = self.action_validator.validate(
            action, payload, principal=principal
        )
        if validation.pending_approval:
            if approval_id and self.approval_store is not None:
                consumed, approval_reason = self.approval_store.consume(
                    approval_id, action, tool_name, principal, payload
                )
                if not consumed:
                    return self._result(
                        tool_name, action, False, True, "denied",
                        f"Human approval rejected: {approval_reason}", principal
                    )
                return self._result(
                    tool_name, action, True, False, "authorized",
                    "Exact human approval consumed", principal
                )

            request_id = None
            if self.approval_store is not None:
                request_id = self.approval_store.request(
                    action, tool_name, principal, payload
                )
            result = self._result(
                tool_name, action, False, True, "pending_approval",
                validation.reason, principal
            )
            if request_id:
                result["approval_id"] = request_id
            return result
        if not validation.allowed:
            return self._result(
                tool_name, action, False, requires_approval, "denied",
                validation.reason, principal
            )

        # Tool-level approval flags are also fail-closed, even if the action file
        # was accidentally configured without requires_approval.
        if requires_approval:
            request_id = None
            if self.approval_store is not None:
                request_id = self.approval_store.request(
                    action, tool_name, principal, payload
                )
            result = self._result(
                tool_name, action, False, True, "pending_approval",
                "Human approval required; no trusted approval has been supplied",
                principal
            )
            if request_id:
                result["approval_id"] = request_id
            return result

        return self._result(
            tool_name, action, True, False, "authorized",
            "Tool authorized by policy", principal
        )
