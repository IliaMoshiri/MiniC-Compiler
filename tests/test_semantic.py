import unittest

from minic.lexer import tokenize
from minic.program_parser import parse_program
from minic.semantic import analyze
from minic.tokens import TokenKind


class SemanticTest(unittest.TestCase):
    def analyze(self, source):
        lexed = tokenize(source)
        self.assertEqual(lexed.diagnostics, ())
        return analyze(parse_program(lexed.tokens))

    def test_annotates_expression_types_and_symbol_bindings(self):
        result = self.analyze("int f(int x) { bool b = x < 5; return x + 1; }")
        function = result.program.declarations[0]
        declaration, returned = function.body.statements
        self.assertEqual(result.diagnostics, ())
        self.assertIs(result.expression_types[declaration.initializer], TokenKind.BOOL)
        self.assertIs(result.expression_types[returned.value], TokenKind.INT)
        self.assertIs(
            result.resolution.bindings[returned.value.left],
            result.resolution.bindings[function.parameters[0].name],
        )

    def test_valid_arrays_loop_updates_calls_and_void_return(self):
        result = self.analyze(
            "void display(bool b) { print b; return; } "
            "void f() { int a[02] = {1, 2}; for (int i = 0; i < 2; i++) { "
            "a[i]++; display(a[i] == 2); if (i == 0) continue; break; } }"
        )
        self.assertEqual(result.diagnostics, ())

    def test_statement_checks(self):
        cases = (
            ("bool x = 1;", "Initializer requires bool"),
            ("int x; x = true;", "Assignment requires int"),
            ("if (1) return;", "If condition requires bool"),
            ("while (1) return;", "While condition requires bool"),
            ("for (; 1;) return;", "For condition requires bool"),
            ("final int x = 1; x = 2;", "Cannot modify constant"),
            ("final int x = 1; x++;", "Cannot modify constant"),
            ("bool x; x++;", "++ requires int"),
            ("int x; x++++;", "Expected a writable variable or array element"),
            ("break; continue;", "'break' is only allowed inside a loop"),
            ("return 1;", "A void function cannot return a value"),
        )
        for body, message in cases:
            with self.subTest(body=body):
                result = self.analyze(f"void f() {{ {body} }}")
                self.assertIn(message, result.diagnostics[0].message)

    def test_operator_and_array_checks(self):
        cases = (
            ("int f() { return true * 2; }", "cannot be applied to bool and int"),
            ("bool f() { return true == 1; }", "cannot be applied to bool and int"),
            ("bool f() { return not 1; }", "not requires bool"),
            ("int a[0];", "Array size must be positive"),
            ("int a[2] = {1};", "initializer must match"),
            ("bool a[1] = {1};", "initializer element requires bool"),
            ("int a[1]; int f() { return a[true]; }", "Array index requires int"),
            ("int x; int f() { return x[0]; }", "is not an array"),
            ("int a[1]; int f() { return a; }", "An array name must be indexed"),
        )
        for source, message in cases:
            with self.subTest(source=source):
                result = self.analyze(source)
                self.assertEqual(len(result.diagnostics), 1)
                self.assertIn(message, result.diagnostics[0].message)

    def test_function_checks(self):
        cases = (
            ("int f(int x) { return x; } int g() { return f(true); }", "Argument 1"),
            ("int f(int x) { return x; } int g() { return f(); }", "expects 1 arguments"),
            ("int x; int f() { return x(); }", "is not a function"),
            ("int f() { return true; }", "Return requires int"),
            ("int f() { return; }", "Return requires a value"),
            ("void f() {} int g() { int x = f(); }", "Initializer requires int, found void"),
            ("void f() {} void g() { print f(); }", "Cannot print a void expression"),
        )
        for source, message in cases:
            with self.subTest(source=source):
                result = self.analyze(source)
                self.assertEqual(len(result.diagnostics), 1)
                self.assertIn(message, result.diagnostics[0].message)

    def test_name_error_does_not_cascade_into_operator_error(self):
        result = self.analyze("int f() { return missing + 1; }")
        self.assertEqual(
            [diagnostic.message for diagnostic in result.diagnostics],
            ["Undefined name 'missing'."],
        )