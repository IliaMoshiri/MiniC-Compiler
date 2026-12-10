import unittest

from minic import ast_nodes as ast
from minic.lexer import tokenize
from minic.parser import ParseError
from minic.program_parser import parse_program


class ProgramParserTest(unittest.TestCase):
    def parse(self, source):
        result = tokenize(source)
        self.assertEqual(result.diagnostics, ())
        return parse_program(result.tokens)

    def test_global_and_function_declarations(self):
        program = self.parse("final int limit = 3; int f(int n) { return f(n - 1); }")
        constant, function = program.declarations
        self.assertIsInstance(constant, ast.ConstDecl)
        self.assertEqual(function.parameters[0].name.name, "n")
        self.assertIsInstance(function.body.statements[0].value, ast.CallExpr)

    def test_array_initializer_and_index_assignment(self):
        program = self.parse("void f() { int a[2] = {1, 2}; a[0] = 4; }")
        declaration, assignment = program.declarations[0].body.statements
        self.assertEqual(declaration.array_size.lexeme, "2")
        self.assertEqual(len(declaration.initializer.elements), 2)
        self.assertIsInstance(assignment.target, ast.ArrayAccess)

    def test_for_header_and_empty_header(self):
        program = self.parse("void f() { for (int j = 0; j < 3; j++) {} for (;;) break; }")
        loop, empty_loop = program.declarations[0].body.statements
        self.assertIsInstance(loop.initializer, ast.VarDecl)
        self.assertIsInstance(loop.post, ast.PostfixExpr)
        self.assertIsNone(empty_loop.initializer)
        self.assertIsNone(empty_loop.condition)
        self.assertIsNone(empty_loop.post)
        self.assertIsInstance(empty_loop.body, ast.BreakStmt)

    def test_for_assignment_header_and_continue(self):
        program = self.parse("void f() { for (i = 0; true; i = i + 1) continue; }")
        loop = program.declarations[0].body.statements[0]
        self.assertIsInstance(loop.initializer, ast.AssignStmt)
        self.assertIsInstance(loop.post, ast.AssignStmt)
        self.assertIsInstance(loop.body, ast.ContinueStmt)

    def test_else_attaches_to_nearest_if(self):
        program = self.parse("void f() { if (a) if (b) return; else print 1; }")
        outer = program.declarations[0].body.statements[0]
        self.assertIsNone(outer.else_branch)
        self.assertIsInstance(outer.then_branch.else_branch, ast.PrintStmt)

    def test_empty_program(self):
        self.assertEqual(self.parse("").declarations, ())

    def test_invalid_declaration_and_statement_forms(self):
        sources = (
            "void x;",
            "int f(void x) {}",
            "void f() { int 123abc = 10; }",
            "void f() { int x = 10 return; }",
            "void f() { if (true { return; } }",
            "int f(int a { return a; }",
            "void f() { int x[1] = {1,}; }",
            "void f() { a + b = c; }",
            "void f() { for (;; f()) {} }",
        )
        for source in sources:
            with self.subTest(source=source):
                with self.assertRaises(ParseError) as failure:
                    self.parse(source)
                self.assertEqual(failure.exception.diagnostic.phase, "syntax")