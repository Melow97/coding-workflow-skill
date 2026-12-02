import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

RUNNER = Path(__file__).resolve().parents[1] / "skills/coding-workflow/scripts/run_check.py"


def run_check(*command, options=()):
    return subprocess.run(
        [sys.executable, str(RUNNER), "--label", "demo", *options, "--", *command],
        capture_output=True, text=True, timeout=10,
    )


class RunnerTests(unittest.TestCase):
    def assert_status(self, result, status, exit_code, wrapper_code):
        self.assertEqual(result.returncode, wrapper_code)
        receipt = json.loads(result.stdout)
        self.assertEqual(receipt["label"], "demo")
        self.assertEqual(receipt["status"], status)
        self.assertEqual(receipt["exit_code"], exit_code)
        self.assertGreaterEqual(receipt["elapsed_ms"], 0)

    def test_passes_and_separates_logs(self):
        result = run_check(sys.executable, "-c", "print('check output')")
        self.assert_status(result, "passed", 0, 0)
        self.assertIn("check output", result.stderr)
        self.assertNotIn("check output", result.stdout)

    def test_preserves_nonzero_result(self):
        result = run_check(sys.executable, "-c", "raise SystemExit(7)")
        self.assert_status(result, "failed", 7, 7)

    def test_timeout_is_distinct_from_failure(self):
        result = run_check(sys.executable, "-c", "import time; time.sleep(5)", options=("--timeout", "1"))
        self.assert_status(result, "timed_out", None, 124)

    def test_missing_command_is_distinct_from_failure(self):
        result = run_check("coding-workflow-unavailable-test-command")
        self.assert_status(result, "start_error", None, 127)

    def test_runs_in_requested_directory(self):
        with tempfile.TemporaryDirectory() as path:
            marker = Path(path) / "expected.txt"
            marker.write_text("present", encoding="utf-8")
            result = run_check(
                sys.executable, "-c", "from pathlib import Path; assert Path('expected.txt').is_file()",
                options=("--cwd", path),
            )
        self.assert_status(result, "passed", 0, 0)

    def test_arguments_are_passed_literally(self):
        result = run_check(sys.executable, "-c", "import sys; print(sys.argv[1])", "a & b")
        self.assert_status(result, "passed", 0, 0)
        self.assertEqual(result.stderr.strip(), "a & b")


if __name__ == "__main__":
    unittest.main()
