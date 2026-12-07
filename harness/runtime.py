from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Callable, Any

ROOT = Path(__file__).resolve().parents[1]
GUARDRAILS_DIR = ROOT / "security" / "guardrails"
if str(GUARDRAILS_DIR) not in sys.path:
    sys.path.insert(0, str(GUARDRAILS_DIR))

from policy import PolicyStore
from tool_gateway import ToolGateway
from approval_store import ApprovalStore
from redis_rate_limiter import RedisRateLimiter
from audit import AuditLogger


class HarnessRuntime:
    """Bounded executor: each registered tool call must pass Guardrails."""

    HARD_MAX_STEPS = 20
    HARD_MAX_TOOL_CALLS = 30
    HARD_TIMEOUT_SECONDS = 300

    def __init__(
        self,
        tool_handlers: dict[str, Callable[[dict[str, Any]], Any]],
        policy_dir: Path | None = None,
        approval_db: Path | None = None,
        audit_dir: Path | None = None,
        redis_client=None,
        redis_host=None,
        redis_port=6379,
        redis_password=None,
    ):
        self.policy = PolicyStore(policy_dir or ROOT / "security" / "policies")
        self.audit = AuditLogger(audit_dir or GUARDRAILS_DIR / "audit" / "logs")
        self.approvals = ApprovalStore(
            approval_db or ROOT / "data" / "guardrails" / "approvals.sqlite3"
        )
        self.limiter = RedisRateLimiter(
            self.policy, client=redis_client, host=redis_host,
            port=redis_port, password=redis_password,
        )
        self.gateway = ToolGateway(
            self.policy, rate_limiter=self.limiter,
            audit_logger=self.audit, approval_store=self.approvals,
        )
        self.tool_handlers = dict(tool_handlers)

    def run(self, agent: dict, steps: list[dict], principal="atlas-default",
            verifier: Callable[[Any], bool] | None = None):
        started = time.monotonic()
        agent = agent.get("agent", agent) if isinstance(agent, dict) else {}
        limits = agent.get("limits", {}) if isinstance(agent, dict) else {}
        max_steps = min(int(limits.get("max_steps", 20)), self.HARD_MAX_STEPS)
        max_calls = min(int(limits.get("max_tool_calls", 30)), self.HARD_MAX_TOOL_CALLS)
        timeout = min(int(limits.get("timeout_seconds", 300)), self.HARD_TIMEOUT_SECONDS)
        max_steps = max(1, max_steps)
        max_calls = max(1, max_calls)
        timeout = max(1, timeout)
        declared_tools = set((agent.get("tools") or {}).get("allowed", []))
        results = []
        calls = 0

        self.audit.record("harness.start", True, "Execution started",
                          source="atlas-harness", principal=principal)

        if not isinstance(steps, list):
            return self._stop("invalid_plan", results, "Steps must be a list", principal)

        for index, step in enumerate(steps[:max_steps], start=1):
            if time.monotonic() - started >= timeout:
                return self._stop("timeout", results, "Harness time budget exceeded", principal)
            if index > max_steps:
                return self._stop("step_budget_exceeded", results, "Step budget exceeded", principal)
            if not isinstance(step, dict):
                return self._stop("invalid_step", results, "Each step must be an object", principal)

            tool = step.get("tool")
            payload = step.get("payload", {})
            approval_id = step.get("approval_id")

            if not isinstance(tool, str) or not tool:
                return self._stop("invalid_tool", results, "Missing tool name", principal)
            if tool not in declared_tools:
                return self._stop("tool_not_declared", results,
                                  "Tool is not declared in the agent contract", principal)
            # The global Atlas agent policy requires verification. The agent
            # cannot disable this requirement in its own contract.
            if not callable(verifier):
                return self._stop(
                    "verification_unavailable", results,
                    "No trusted verification function is registered; execution stopped",
                    principal,
                )
            if calls >= max_calls:
                return self._stop("tool_call_budget_exceeded", results,
                                  "Tool-call budget exceeded", principal)
            calls += 1

            auth = self.gateway.authorize(
                tool, payload, principal=principal, approval_id=approval_id
            )
            if auth["status"] == "pending_approval":
                results.append({"step": index, "authorization": auth})
                self.audit.record("harness.pending_approval", False,
                                  "Human approval required", source="atlas-harness",
                                  status="pending_approval", tool=tool,
                                  principal=principal)
                return {
                    "status": "pending_approval", "results": results,
                    "approval_id": auth.get("approval_id"),
                    "steps_completed": index - 1, "tool_calls": calls,
                }
            if not auth["allowed"]:
                results.append({"step": index, "authorization": auth})
                return self._stop("guardrails_denied", results, auth["reason"], principal)

            handler = self.tool_handlers.get(tool)
            if not callable(handler):
                return self._stop("tool_handler_unavailable", results,
                                  "No trusted executor is registered for this tool", principal)
            try:
                output = handler(payload)
            except Exception as exc:
                self.audit.record("harness.tool_error", False, type(exc).__name__,
                                  source="atlas-harness", tool=tool,
                                  principal=principal)
                return self._stop("tool_error", results,
                                  f"Tool failed: {type(exc).__name__}", principal)

            verified = bool(verifier(output))
            results.append({
                "step": index, "tool": tool, "status": "completed",
                "output": output, "verified": verified,
            })
            self.audit.record("harness.step", verified,
                              "Tool completed" if verified else "Verification failed",
                              source="atlas-harness",
                              status="completed" if verified else "verification_failed",
                              tool=tool, principal=principal)
            if not verified:
                return self._stop("verification_failed", results,
                                  "Step verification failed; execution stopped", principal)

        if len(steps) > max_steps:
            return self._stop("step_budget_exceeded", results,
                              "Step budget exceeded", principal)
        self.audit.record("harness.finish", True, "Execution completed",
                          source="atlas-harness", status="completed",
                          principal=principal)
        return {
            "status": "completed", "results": results,
            "steps_completed": len(results), "tool_calls": calls,
        }

    def _stop(self, status, results, reason, principal):
        self.audit.record("harness.stop", False, reason,
                          source="atlas-harness", status=status,
                          principal=principal)
        return {"status": status, "reason": reason, "results": results}

    def close(self):
        self.limiter.close()
