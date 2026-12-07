import json
import tempfile
import unittest
from pathlib import Path

from policy import (
    ForbiddenArgument,
    Policy,
    PolicyConfig,
    ToolNotAllowed,
)


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.log = Path(self.temp.name) / "audit.jsonl"

        self.policy = Policy(
            PolicyConfig(
                project_path="/home/atlas/atlas",
                allowed_tools=frozenset({"query_graph", "get_node"}),
                denied_tools=frozenset({"list_prs", "write_node"}),
                forbidden_args=frozenset({
                    "project_path",
                    "project_root",
                    "working_directory",
                    "repo_path",
                }),
                audit_log_path=self.log,
            )
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_allowed_tool(self):
        self.policy.check_tool_allowed("query_graph")

    def test_unknown_tool_rejected(self):
        with self.assertRaises(ToolNotAllowed):
            self.policy.check_tool_allowed("unknown_tool")

    def test_explicitly_denied_tool_rejected(self):
        with self.assertRaises(ToolNotAllowed):
            self.policy.check_tool_allowed("list_prs")

    def test_project_path_rejected_not_overridden(self):
        with self.assertRaises(ForbiddenArgument):
            self.policy.validate_args(
                "query_graph",
                {
                    "project_path": "/tmp/other-project",
                    "question": "test",
                },
            )

    def test_project_root_rejected(self):
        with self.assertRaises(ForbiddenArgument):
            self.policy.validate_args(
                "query_graph",
                {"project_root": "/etc"},
            )

    def test_normal_arguments_preserved(self):
        args = {"question": "find PolicyStore"}
        self.assertEqual(
            self.policy.validate_args("query_graph", args),
            args,
        )

    def test_rejection_is_audited_without_argument_value(self):
        secret_path = "/tmp/private-project"
        with self.assertRaises(ForbiddenArgument):
            self.policy.validate_args(
                "query_graph",
                {"project_path": secret_path},
            )

        lines = self.log.read_text(encoding="utf-8").splitlines()
        event = json.loads(lines[-1])

        self.assertEqual(event["event"], "arguments_rejected")
        self.assertNotIn(secret_path, self.log.read_text(encoding="utf-8"))

    def test_denied_tool_is_audited(self):
        with self.assertRaises(ToolNotAllowed):
            self.policy.check_tool_allowed("list_prs")

        content = self.log.read_text(encoding="utf-8")
        self.assertIn("tool_rejected", content)
        self.assertIn("list_prs", content)


if __name__ == "__main__":
    unittest.main(verbosity=2)
