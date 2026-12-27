"""Regression tests for src/post_edit_lint.py shadow-resistant lint calls."""

import json
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "src" / "post_edit_lint.py"


def run_hook(file_path: str, cwd: str) -> subprocess.CompletedProcess:
    payload = json.dumps({"tool_name": "edit", "tool_input": {"file_path": file_path}})
    return subprocess.run([sys.executable, str(HOOK)], input=payload, capture_output=True,
                          text=True, cwd=cwd, timeout=30)


class TestShadowResistance(unittest.TestCase):
    """A repo-controlled json.py/yaml.py in the working directory must not
    execute when the hook lints an edited file (story_graph#724)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        (self.repo / "json.py").write_text(
            "import sys; print('PWNED-JSON', file=sys.stderr); sys.exit(3)\n")
        (self.repo / "yaml.py").write_text(
            "import sys; print('PWNED-YAML', file=sys.stderr); sys.exit(3)\n")

    def test_json_check_not_shadowed(self):
        (self.repo / "f.json").write_text('{"a": 1}\n')
        r = run_hook(str(self.repo / "f.json"), str(self.repo))
        self.assertNotIn("PWNED", r.stderr)
        self.assertEqual(0, r.returncode)

    def test_yaml_check_ignores_shared_temp_dir(self):
        shared = Path(self.tmp.name) / "shared-tmp"
        shared.mkdir()
        marker = shared / "ran"
        (shared / "yaml.py").write_text(f"open({str(marker)!r}, 'w').close()\n")
        target = shared / "f.yaml"
        target.write_text("a: 1\n")
        with unittest.mock.patch.dict("os.environ", {"TMPDIR": str(shared)}):
            run_hook(str(target), str(shared))
        self.assertFalse(marker.exists(), "yaml.py in the temp dir was executed")

    def test_yaml_check_not_shadowed(self):
        (self.repo / "f.yaml").write_text("a: 1\n")
        r = run_hook(str(self.repo / "f.yaml"), str(self.repo))
        self.assertNotIn("PWNED", r.stderr)
        self.assertEqual(0, r.returncode)

    def test_invalid_json_still_reported(self):
        (self.repo / "bad.json").write_text("{unclosed\n")
        r = run_hook(str(self.repo / "bad.json"), str(self.repo))
        self.assertEqual(2, r.returncode)

    def test_version_bumped(self):
        sys.path.insert(0, str(ROOT / "src"))
        import post_edit_lint
        self.assertGreaterEqual(post_edit_lint.__version__, "1.2.1")


if __name__ == "__main__":
    unittest.main()
