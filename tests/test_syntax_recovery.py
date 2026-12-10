import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from minic.lexer import tokenize
from minic.program_parser import parse_program
from minic.syntax_recovery import parse_with_recovery


class SyntaxRecoveryTest(unittest.TestCase):
    def parse(self, source):
        lexed = tokenize(source)
        self.assertEqual(lexed.diagnostics, ())
        return parse_with_recovery(lexed.tokens)

    def test_valid_program_matches_original_parser(self):
        lexed = tokenize("int f() { if (true) return 1; return 0; }")
        result = parse_with_recovery(lexed.tokens)
        self.assertEqual(result.diagnostics, ())
        self.assertEqual(result.program, parse_program(lexed.tokens))

    def test_recovers_at_next_statement_and_next_function(self):
        result = self.parse(
            "int f() {\n  int x = 1\n  return ;\n  print + 2;\n}\n"
            "int g() {\n  return 0\n}\n"
        )
        self.assertIsNone(result.program)
        self.assertEqual([item.span.start.line for item in result.diagnostics], [3, 4, 8])
        self.assertTrue(all(item.phase == "syntax" for item in result.diagnostics))

    def test_skips_malformed_function_body_and_resumes_at_global_declaration(self):
        result = self.parse("int f(int n { { return n; } }\nvoid x;\nint good;")
        self.assertIsNone(result.program)
        self.assertEqual([item.span.start.line for item in result.diagnostics], [1, 2])

    def test_for_header_semicolons_do_not_create_extra_errors(self):
        result = self.parse(
            "void f() {\n  for (int i = * 0; i < 3; i++) { print i; }\n  print + 2;\n}"
        )
        self.assertIsNone(result.program)
        self.assertEqual([item.span.start.line for item in result.diagnostics], [2, 3])

    def test_missing_closing_brace_reaches_eof(self):
        result = self.parse("void f() {\n  print + 2;\n")
        self.assertIsNone(result.program)
        self.assertEqual([item.span.start.line for item in result.diagnostics], [2, 3])
        self.assertIn("close the block", result.diagnostics[-1].message)

    def test_cli_reports_multiple_syntax_errors_without_running_semantics(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.mc"
            path.write_text("void f() {\nprint + 2;\nprint missing;\nprint * 3;\n}", encoding="utf-8")
            run = subprocess.run(
                [sys.executable, "-B", "-m", "minic", str(path)],
                cwd=Path(__file__).resolve().parents[1],
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(run.returncode, 1)
        self.assertEqual(run.stderr, "")
        payload = json.loads(run.stdout)
        self.assertNotIn("ast", payload)
        self.assertNotIn("symbols", payload)
        self.assertEqual(
            [(item["phase"], item["line"]) for item in payload["diagnostics"]],
            [("syntax", 2), ("syntax", 4)],
        )