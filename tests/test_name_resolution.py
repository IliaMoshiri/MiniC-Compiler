import unittest

from minic.lexer import tokenize
from minic.name_resolution import resolve_names
from minic.program_parser import parse_program
from minic.tokens import SourcePosition


class NameResolutionTest(unittest.TestCase):
    def resolve(self, source):
        lexed = tokenize(source)
        self.assertEqual(lexed.diagnostics, ())
        program = parse_program(lexed.tokens)
        return program, resolve_names(program)

    def test_shadowing_and_outer_name_in_initializer(self):
        program, result = self.resolve("int x; void f() { { bool x = x; print x; } print x; }")
        outer, function = program.declarations
        block, outer_print = function.body.statements
        inner, inner_print = block.statements
        self.assertEqual(result.diagnostics, ())
        self.assertIs(result.bindings[inner.initializer], result.bindings[outer.name])
        self.assertIs(result.bindings[inner_print.expression], result.bindings[inner.name])
        self.assertIs(result.bindings[outer_print.expression], result.bindings[outer.name])

    def test_undeclared_and_later_names_have_distinct_diagnostics(self):
        _, result = self.resolve("void f() {\n  x = 1;\n  int x;\n  y = x;\n}")
        self.assertEqual(
            [diagnostic.message for diagnostic in result.diagnostics],
            ["Name 'x' used before declaration.", "Undefined name 'y'."],
        )
        self.assertEqual(
            [diagnostic.span.start for diagnostic in result.diagnostics],
            [SourcePosition(2, 3), SourcePosition(4, 3)],
        )

    def test_parameter_and_function_body_share_scope(self):
        program, result = self.resolve("int f(int x) { bool x; return x; }")
        function = program.declarations[0]
        duplicate, returned = function.body.statements
        self.assertEqual(len(result.diagnostics), 1)
        self.assertIn("already declared", result.diagnostics[0].message)
        self.assertNotIn(duplicate.name, result.bindings)
        self.assertIs(
            result.bindings[returned.value], result.bindings[function.parameters[0].name]
        )

    def test_self_recursion_is_visible_but_forward_call_is_not(self):
        program, result = self.resolve(
            "int first(int n) { return first(n) + second(); } int second() { return 0; }"
        )
        first = program.declarations[0]
        expression = first.body.statements[0].value
        self.assertIs(result.bindings[expression.left.callee], result.bindings[first.name])
        self.assertIs(
            result.bindings[expression.left.arguments[0]], result.bindings[first.parameters[0].name]
        )
        self.assertNotIn(expression.right.callee, result.bindings)
        self.assertEqual(
            [diagnostic.message for diagnostic in result.diagnostics],
            ["Name 'second' used before declaration."],
        )

    def test_for_initializer_is_visible_in_header_and_body_only(self):
        program, result = self.resolve(
            "void f() { for (int i = 0; i < 3; i++) print i; print i; }"
        )
        loop, outside = program.declarations[0].body.statements
        symbol = result.bindings[loop.initializer.name]
        self.assertIs(result.bindings[loop.condition.left], symbol)
        self.assertIs(result.bindings[loop.post.operand], symbol)
        self.assertIs(result.bindings[loop.body.expression], symbol)
        self.assertNotIn(outside.expression, result.bindings)
        self.assertEqual([d.message for d in result.diagnostics], ["Undefined name 'i'."])

    def test_unbraced_body_scope_does_not_leak(self):
        _, result = self.resolve("void f() { if (true) int x; else print x; print x; }")
        self.assertEqual(
            [diagnostic.message for diagnostic in result.diagnostics],
            ["Undefined name 'x'.", "Undefined name 'x'."],
        )

    def test_array_initializer_and_access_are_resolved(self):
        program, result = self.resolve("int i = 0; int a[1] = {i}; int f() { return a[i]; }")
        index, array, function = program.declarations
        access = function.body.statements[0].value
        self.assertEqual(result.diagnostics, ())
        self.assertIs(result.bindings[array.initializer.elements[0]], result.bindings[index.name])
        self.assertIs(result.bindings[access.array], result.bindings[array.name])
        self.assertIs(result.bindings[access.index], result.bindings[index.name])