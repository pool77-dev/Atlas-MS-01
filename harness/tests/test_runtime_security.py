import json
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "security" / "guardrails"))
sys.path.insert(0, str(ROOT))

from approval_store import ApprovalStore
from policy import PolicyStore
from redis_rate_limiter import RedisRateLimiter
from tool_gateway import ToolGateway
from harness.runtime import HarnessRuntime


class FakeRedis:
    def __init__(self):
        self.data = {}

    def eval(self, script, numkeys, key, now, cutoff, maximum, window_ms, member):
        now, cutoff, maximum = int(now), int(cutoff), int(maximum)
        entries = [item for item in self.data.get(key, [])
                   if item[0] > cutoff]
        if len(entries) >= maximum:
            self.data[key] = entries
            return 0
        entries.append((now, member))
        self.data[key] = entries
        return 1

    def close(self):
        pass


class RuntimeSecurityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.policy = PolicyStore(ROOT / "security" / "policies")
        self.redis = FakeRedis()
        self.limiter = RedisRateLimiter(self.policy, client=self.redis)
        self.approvals = ApprovalStore(self.base / "approvals.sqlite3")
        self.gateway = ToolGateway(
            self.policy, rate_limiter=self.limiter,
            approval_store=self.approvals,
        )

    def tearDown(self):
        self.tmp.cleanup()

    def test_shared_rate_limit_key_scoped_by_principal_and_action(self):
        limited_policy = type("P", (), {
            "rate_limits": {"limits": {"model.generate": {
                "max_requests": 1, "window_seconds": 60
            }}}
        })()
        limiter = RedisRateLimiter(limited_policy, client=self.redis)
        self.assertTrue(limiter.check("model.generate", "agent-a"))
        self.assertFalse(limiter.check("model.generate", "agent-a"))
        self.assertTrue(limiter.check("model.generate", "agent-b"))

    def test_redis_failure_fails_closed(self):
        class BrokenRedis:
            def eval(self, *args):
                raise ConnectionError("redis down")
        limiter = RedisRateLimiter(self.policy, client=BrokenRedis())
        # model.generate is rate-limited in policy.
        self.assertFalse(limiter.check("model.generate", "agent-a"))
        self.assertEqual(limiter.last_error, "ConnectionError")

    def test_approval_is_exact_and_one_time(self):
        payload = {"path": "~/atlas/projects/report.txt", "content": "approved text"}
        pending = self.gateway.authorize(
            "write_project_file", payload, principal="odres-agent"
        )
        self.assertEqual(pending["status"], "pending_approval")
        request_id = pending["approval_id"]
        ok, _ = self.approvals.approve(request_id, "human-operator")
        self.assertTrue(ok)

        altered = dict(payload, content="changed after approval")
        mismatch = self.gateway.authorize(
            "write_project_file", altered, principal="odres-agent",
            approval_id=request_id,
        )
        self.assertFalse(mismatch["allowed"])
        self.assertIn("binding_mismatch", mismatch["reason"])

        authorized = self.gateway.authorize(
            "write_project_file", payload, principal="odres-agent",
            approval_id=request_id,
        )
        self.assertTrue(authorized["allowed"])
        self.assertEqual(authorized["status"], "authorized")

        replay = self.gateway.authorize(
            "write_project_file", payload, principal="odres-agent",
            approval_id=request_id,
        )
        self.assertFalse(replay["allowed"])

    def test_agent_cannot_self_approve_with_payload_flag(self):
        result = self.gateway.authorize(
            "write_project_file",
            {"path": "~/atlas/projects/x.txt", "content": "x", "approved": True},
            principal="agent-a",
        )
        self.assertFalse(result["allowed"])
        self.assertEqual(result["status"], "pending_approval")

    def test_harness_executes_only_guarded_declared_tools(self):
        runtime = HarnessRuntime(
            {"read_project_file": lambda payload: {"read": payload["path"]}},
            policy_dir=ROOT / "security" / "policies",
            approval_db=self.base / "runtime-approvals.sqlite3",
            audit_dir=self.base / "audit",
            redis_client=self.redis,
        )
        agent = {
            "tools": {"allowed": ["read_project_file"]},
            "limits": {"max_steps": 20, "max_tool_calls": 30, "timeout_seconds": 300},
        }
        result = runtime.run(agent, [{
            "tool": "read_project_file",
            "payload": {"path": "~/atlas/projects/readme.txt"},
        }], principal="test-agent", verifier=lambda output: True)
        self.assertEqual(result["status"], "completed")
        self.assertTrue(result["results"][0]["verified"])
        runtime.close()

    def test_redis_rate_limit_recovers_after_connection_returns(self):
        class SwitchableRedis:
            available = False
            def eval(self, *args):
                if not self.available:
                    raise ConnectionError("temporarily unavailable")
                return 1

        limited_policy = type("P", (), {
            "rate_limits": {"limits": {"model.generate": {
                "max_requests": 2, "window_seconds": 60
            }}}
        })()
        backend = SwitchableRedis()
        limiter = RedisRateLimiter(limited_policy, client=backend)
        self.assertFalse(limiter.check("model.generate", "recovery-agent"))
        backend.available = True
        self.assertTrue(limiter.check("model.generate", "recovery-agent"))

    def test_end_to_end_human_approval_then_tool_execution(self):
        executed = []
        runtime = HarnessRuntime(
            {"write_project_file": lambda payload: executed.append(payload["content"]) or "written"},
            policy_dir=ROOT / "security" / "policies",
            approval_db=self.base / "e2e-approvals.sqlite3",
            audit_dir=self.base / "e2e-audit",
            redis_client=self.redis,
        )
        agent = {
            "tools": {"allowed": ["write_project_file"]},
            "limits": {"max_steps": 20, "max_tool_calls": 30, "timeout_seconds": 300},
        }
        step = {
            "tool": "write_project_file",
            "payload": {"path": "~/atlas/projects/approved.txt", "content": "human-approved"},
        }
        pending = runtime.run(
            agent, [step], principal="e2e-agent",
            verifier=lambda output: output == "written",
        )
        self.assertEqual(pending["status"], "pending_approval")
        self.assertEqual(executed, [])

        request_id = pending["approval_id"]
        approved, _ = runtime.approvals.approve(request_id, "human-operator")
        self.assertTrue(approved)

        resumed_step = dict(step, approval_id=request_id)
        completed = runtime.run(
            agent, [resumed_step], principal="e2e-agent",
            verifier=lambda output: output == "written",
        )
        self.assertEqual(completed["status"], "completed")
        self.assertEqual(executed, ["human-approved"])
        runtime.close()

    def test_harness_rejects_undeclared_tool(self):
        runtime = HarnessRuntime(
            {"read_project_file": lambda payload: "should not run"},
            policy_dir=ROOT / "security" / "policies",
            approval_db=self.base / "runtime-approvals2.sqlite3",
            audit_dir=self.base / "audit2",
            redis_client=self.redis,
        )
        result = runtime.run(
            {"tools": {"allowed": []}, "limits": {}},
            [{"tool": "read_project_file", "payload": {}}],
        )
        self.assertEqual(result["status"], "tool_not_declared")
        runtime.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
