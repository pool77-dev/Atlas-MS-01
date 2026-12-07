import sys
import tempfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

from policy import PolicyStore
from validator import ActionValidator
from rate_limiter import RateLimiter
from audit import AuditLogger
from tool_gateway import ToolGateway
from payload_validator import PayloadValidator


POLICY_DIR = BASE_DIR.parent / "policies"


class TestGuardrails:

    def setup(self):
        self.policy = PolicyStore(POLICY_DIR)
        # In-process limiter is used only in isolated unit tests.
        # Production ToolGateway/GuardrailEngine use shared Redis.
        self.limiter = RateLimiter(self.policy)
        self.validator = ActionValidator(self.policy, self.limiter)

    def gateway(self):
        return ToolGateway(self.policy, rate_limiter=self.limiter)

    def test_engine_basic(self):
        self.setup()
        result = self.validator.validate("model.generate", {"prompt": "test"})
        assert result.allowed is True
        assert result.status == "authorized"

    def test_validator_rejects_invalid_nested_payload(self):
        self.setup()
        result = self.validator.validate(
            "model.generate", {"nested": {"unsupported": object()}}
        )
        assert result.allowed is False
        assert result.status == "denied"

    def test_denied_shell(self):
        self.setup()
        result = self.validator.validate(
            "system.shell", {"command": "echo test"}
        )
        assert result.allowed is False

    def test_denied_secrets(self):
        self.setup()
        gateway = self.gateway()
        result = gateway.authorize(
            "read_project_file",
            {"path": "~/atlas/security/secrets/test.txt"},
        )
        assert result["allowed"] is False
        assert result["status"] == "denied"

    def test_allowed_project_read(self):
        self.setup()
        gateway = self.gateway()
        result = gateway.authorize(
            "read_project_file",
            {"path": "~/atlas/projects/test.txt"},
        )
        assert result["allowed"] is True
        assert result["requires_approval"] is False

    def test_write_waits_for_human_approval(self):
        self.setup()
        gateway = self.gateway()
        result = gateway.authorize(
            "write_project_file",
            {
                "path": "~/atlas/projects/test.txt",
                "content": "test",
                "approved": True,
            },
        )
        assert result["allowed"] is False
        assert result["requires_approval"] is True
        assert result["pending_approval"] is True
        assert result["status"] == "pending_approval"

    def test_unknown_tool_denied(self):
        self.setup()
        gateway = self.gateway()
        result = gateway.authorize("delete_everything", {})
        assert result["allowed"] is False

    def test_path_traversal_denied(self):
        self.setup()
        gateway = self.gateway()
        result = gateway.authorize(
            "read_project_file",
            {"path": "~/atlas/projects/../security/secrets/test.txt"},
        )
        assert result["allowed"] is False

    def test_read_outside_global_roots_denied(self):
        self.setup()
        gateway = self.gateway()
        result = gateway.authorize("read_project_file", {"path": "/etc/passwd"})
        assert result["allowed"] is False

    def test_write_outside_global_roots_denied(self):
        self.setup()
        gateway = self.gateway()
        result = gateway.authorize(
            "write_project_file",
            {"path": "~/atlas/public/test.txt", "content": "x"},
        )
        assert result["allowed"] is False

    def test_nested_payload_validated(self):
        validator = PayloadValidator()
        valid, reason = validator.validate({"outer": {"inner": [1, {"ok": "yes"}]}})
        assert valid is True, reason
        valid, _ = validator.validate({"outer": {"inner": object()}})
        assert valid is False

    def test_non_finite_float_rejected(self):
        validator = PayloadValidator()
        valid, _ = validator.validate({"value": float("nan")})
        assert valid is False

    def test_rate_limit_scoped_by_principal(self):
        self.setup()
        # A distinct principal has an independent in-process window.
        assert self.limiter.check("model.generate", "agent-a") is True
        assert self.limiter.check("model.generate", "agent-b") is True

    def test_audit_logger(self):
        with tempfile.TemporaryDirectory() as tmp:
            logger = AuditLogger(Path(tmp))
            event = logger.record(
                action="test.guardrail",
                allowed=False,
                reason="Test event",
                source="atlas-test",
                status="denied",
                principal="test-agent",
            )
            assert event["action"] == "test.guardrail"
            assert event["allowed"] is False
            assert event["source"] == "atlas-test"
            assert event["principal"] == "test-agent"
            log_file = Path(tmp) / "guardrails.jsonl"
            assert log_file.exists()
            assert (log_file.stat().st_mode & 0o777) == 0o600


if __name__ == "__main__":
    tests = TestGuardrails()
    methods = [name for name in dir(tests) if name.startswith("test_")]
    passed = failed = 0
    for name in methods:
        try:
            getattr(tests, name)()
            print(f"PASS | {name}")
            passed += 1
        except Exception as exc:
            print(f"FAIL | {name} | {exc}")
            failed += 1
    print(f"\nPASS: {passed}\nFAIL: {failed}")
    if failed:
        raise SystemExit(1)
