import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from harness.tool_registry import read_project_file


class ToolRegistryTests(unittest.TestCase):
    def test_invalid_payload_denied(self):
        self.assertFalse(read_project_file({'path': '/etc/passwd'})['ok'])
        self.assertFalse(read_project_file({'path': '../secret', 'extra': 1})['ok'])

    def test_outside_root_denied(self):
        with tempfile.NamedTemporaryFile() as f:
            self.assertFalse(read_project_file({'path': f.name})['ok'])

    def test_project_read_is_bounded_and_utf8(self):
        # Patch only the fixed roots for a hermetic unit test.
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            project = root / 'projects'
            project.mkdir()
            target = project / 'hello.txt'
            target.write_text('Atlas test', encoding='utf-8')
            with patch('harness.tool_registry.ROOT', root), patch(
                'harness.tool_registry.PROJECT_ROOTS', (project,)
            ):
                result = read_project_file({'path': str(target)})
            self.assertTrue(result['ok'])
            self.assertEqual(result['content'], 'Atlas test')


if __name__ == '__main__':
    unittest.main()
