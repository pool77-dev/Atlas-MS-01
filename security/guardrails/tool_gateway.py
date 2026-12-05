from pathlib import Path
import yaml

from payload_validator import PayloadValidator
from path_guard import PathGuard
from audit import AuditLogger


class ToolGateway:

    def __init__(self, policy_store):

        self.policy_store = policy_store
        self.payload_validator = PayloadValidator()

        base_dir = Path(__file__).resolve().parent.parent

        policy_file = (
            base_dir
            / "policies"
            / "tool-policy.yml"
        )

        audit_dir = base_dir / "audit" / "logs"

        with policy_file.open("r", encoding="utf-8") as f:
            self.tool_policy = yaml.safe_load(f) or {}

        self.audit = AuditLogger(audit_dir)

    def get_tool(self, tool_name):

        tools = self.tool_policy.get("tools", {})

        return tools.get(tool_name)

    def _deny(self, tool_name, reason, action=None):

        event_action = action or f"tool.{tool_name}"

        self.audit.record(
            action=event_action,
            allowed=False,
            reason=reason,
            source="atlas-tool-gateway",
        )

        return {
            "allowed": False,
            "tool": tool_name,
            "action": action,
            "requires_approval": False,
            "reason": reason,
        }

    def _allow(self, tool_name, action, requires_approval, reason):

        self.audit.record(
            action=action,
            allowed=True,
            reason=reason,
            source="atlas-tool-gateway",
        )

        return {
            "allowed": True,
            "tool": tool_name,
            "action": action,
            "requires_approval": requires_approval,
            "reason": reason,
        }

    def authorize(self, tool_name, payload=None):

        tool = self.get_tool(tool_name)

        if not tool:
            return self._deny(
                tool_name,
                "Unknown tool",
            )

        valid, reason = self.payload_validator.validate(payload)

        if not valid:
            return self._deny(
                tool_name,
                reason,
                tool.get("action"),
            )

        action = tool.get("action")

        if not self.policy_store.is_allowed(action):
            return self._deny(
                tool_name,
                "Tool action denied by policy",
                action,
            )

        if "path" in (payload or {}):

            roots = tool.get("allowed_roots", [])

            if roots:

                guard = PathGuard(roots)

                if not guard.is_allowed(payload["path"]):
                    return self._deny(
                        tool_name,
                        "Path denied by policy",
                        action,
                    )

        return self._allow(
            tool_name=tool_name,
            action=action,
            requires_approval=bool(
                tool.get("requires_approval", False)
            ),
            reason="Tool authorized by policy",
        )
