import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


_PROJECT_ROOT = Path(__file__).resolve().parents[1]


class CliTest(unittest.TestCase):
    def run_cli(self, *arguments):
        return subprocess.run(
            [sys.executable, "-B", "-m", "minic", *arguments],
            cwd=_PROJECT_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

    def run_source(self, source):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample program.mc"
            path.write_bytes(source)
            return self.run_cli(str(path))

    def test_success_outputs_annotated_ast_and_symbols(self):
        result = self.run_source(b"int f(int n) { int a[1] = {n}; return a[0]; }")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")
        self.assertTrue(result.stdout.endswith("\n"))
        payload = json.loads(result.stdout)
        self.assertEqual(payload["schema_version"], 1)
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["diagnostics"], [])
        function, parameter, array = payload["symbols"]
        declaration = payload["ast"]["declarations"][0]
        access = declaration["body"]["statements"][1]["value"]
        self.assertEqual(declaration["symbol_id"], function["id"])
        self.assertEqual(function["parameter_types"], ["int"])
        self.assertEqual(array["array_size"], "1")
        self.assertEqual(array["initializer"]["elements"][0]["symbol_id"], parameter["id"])
        self.assertEqual(access["symbol_id"], array["id"])
        self.assertEqual(access["type"], "int")
        self.assertEqual(access["index"]["kind"], "Literal")
        self.assertEqual(access["index"]["literal_kind"], "<integer>")

    def test_reports_first_failing_phase_without_ast(self):
        cases = (
            (b"int f() { @ return 0; }", "lexical"),
            (b"int f() { return 0 }", "syntax"),
            (b"int f() { return true; }", "semantic"),
        )
        for source, phase in cases:
            with self.subTest(phase=phase):
                result = self.run_source(source)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stderr, "")
                payload = json.loads(result.stdout)
                self.assertEqual(payload["status"], "error")
                self.assertEqual(payload["schema_version"], 1)
                self.assertNotIn("ast", payload)
                self.assertNotIn("symbols", payload)
                diagnostic, = payload["diagnostics"]
                self.assertEqual(diagnostic["phase"], phase)
                self.assertEqual(diagnostic["line"], 1)
                self.assertGreater(diagnostic["column"], 1)
                self.assertTrue(diagnostic["message"])

    def test_usage_error_uses_stderr(self):
        for arguments in ((), ("one.mc", "two.mc")):
            with self.subTest(arguments=arguments):
                result = self.run_cli(*arguments)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn("Usage:", result.stderr)

    def test_missing_input_uses_stderr(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_cli(str(Path(directory) / "missing.mc"))
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("Cannot read source file", result.stderr)

    def test_invalid_utf8_uses_stderr(self):
        result = self.run_source(b"\xff")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("not valid UTF-8", result.stderr)