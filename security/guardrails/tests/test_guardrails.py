import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

from policy import PolicyStore
from validator import ActionValidator
from rate_limiter import RateLimiter
from audit import AuditLogger
from tool_gateway import ToolGateway


POLICY_DIR = BASE_DIR.parent / "policies"
AUDIT_DIR = BASE_DIR.parent / "audit" / "logs"


class TestGuardrails:

    def test_engine_basic(self):
        policy = PolicyStore(POLICY_DIR)
        limiter = RateLimiter(policy)
        validator = ActionValidator(policy, limiter)

        result = validator.validate(
            "model.generate",
            {"prompt": "test"}
        )

        assert result.allowed is True

    def test_denied_shell(self):
        policy = PolicyStore(POLICY_DIR)
        limiter = RateLimiter(policy)
        validator = ActionValidator(policy, limiter)

        result = validator.validate(
            "system.shell",
            {"command": "echo test"}
        )

        assert result.allowed is False

    def test_denied_secrets(self):
        policy = PolicyStore(POLICY_DIR)
        gateway = ToolGateway(policy)

        result = gateway.authorize(
            "read_project_file",
            {"path": "~/atlas/security/secrets/test.txt"}
        )

        assert result["allowed"] is False

    def test_allowed_project_read(self):
        policy = PolicyStore(POLICY_DIR)
        gateway = ToolGateway(policy)

        result = gateway.authorize(
            "read_project_file",
            {"path": "~/atlas/projects/test.txt"}
        )

        assert result["allowed"] is True
        assert result["requires_approval"] is False

    def test_write_requires_approval(self):
        policy = PolicyStore(POLICY_DIR)
        gateway = ToolGateway(policy)

        result = gateway.authorize(
            "write_project_file",
            {
                "path": "~/atlas/projects/test.txt",
                "content": "test"
            }
        )

        assert result["allowed"] is True
        assert result["requires_approval"] is True

    def test_unknown_tool_denied(self):
        policy = PolicyStore(POLICY_DIR)
        gateway = ToolGateway(policy)

        result = gateway.authorize(
            "delete_everything",
            {}
        )

        assert result["allowed"] is False

    def test_audit_logger(self):
        test_dir = AUDIT_DIR / "test"
        logger = AuditLogger(test_dir)

        event = logger.record(
            action="test.guardrail",
            allowed=False,
            reason="Test event",
            source="atlas-test",
        )

        assert event["action"] == "test.guardrail"
        assert event["allowed"] is False
        assert event["source"] == "atlas-test"

        log_file = test_dir / "guardrails.jsonl"
        assert log_file.exists()

        log_file.unlink()
        test_dir.rmdir()

    def test_path_traversal_denied(self):
        policy = PolicyStore(POLICY_DIR)
        gateway = ToolGateway(policy)

        result = gateway.authorize(
            "read_project_file",
            {"path": "~/atlas/projects/../security/secrets/test.txt"}
        )

        assert result["allowed"] is False


if __name__ == "__main__":
    tests = TestGuardrails()

    methods = [
        name for name in dir(tests)
        if name.startswith("test_")
    ]

    passed = 0
    failed = 0

    for name in methods:
        try:
            getattr(tests, name)()
            print(f"PASS | {name}")
            passed += 1
        except Exception as exc:
            print(f"FAIL | {name} | {exc}")
            failed += 1

    print()
    print(f"PASS: {passed}")
    print(f"FAIL: {failed}")

    if failed:
        raise SystemExit(1)
