import unittest

from minic.lexer import tokenize
from minic.program_parser import parse_program
from minic.symbols import RedeclarationError, SymbolKind, SymbolTable
from minic.tokens import TokenKind


class SymbolTableTest(unittest.TestCase):
    def parse(self, source):
        result = tokenize(source)
        self.assertEqual(result.diagnostics, ())
        return parse_program(result.tokens)

    def test_outer_name_is_visible_and_restored_after_shadowing(self):
        outer_decl, function = self.parse("int x; void f() { bool x; }").declarations
        inner_decl = function.body.statements[0]
        table = SymbolTable()
        outer = table.declare(outer_decl)

        with table.scope() as scope_id:
            self.assertIs(table.lookup("x"), outer)
            inner = table.declare(inner_decl)
            self.assertIs(table.lookup("x"), inner)
            self.assertEqual(inner.declared_type, TokenKind.BOOL)
            self.assertEqual(inner.scope_id, scope_id)

        self.assertIs(table.lookup("x"), outer)
        self.assertEqual(table.symbols, (outer, inner))

    def test_same_scope_redeclaration_keeps_original_record(self):
        first, second = self.parse("int x; bool x;").declarations
        table = SymbolTable()
        original = table.declare(first)

        with self.assertRaises(RedeclarationError) as error:
            table.declare(second)

        self.assertIs(error.exception.previous, original)
        self.assertIs(error.exception.declaration, second)
        self.assertIs(table.lookup("x"), original)
        self.assertEqual(table.symbols, (original,))

    def test_closed_scope_is_hidden_and_sibling_scope_gets_new_id(self):
        declaration = self.parse("int x;").declarations[0]
        table = SymbolTable()
        self.assertIsNone(table.lookup("x"))

        with table.scope() as first_scope:
            first = table.declare(declaration)
        self.assertIsNone(table.lookup("x"))

        with table.scope() as second_scope:
            second = table.declare(declaration)
            self.assertIs(table.lookup("x"), second)

        self.assertNotEqual(first_scope, second_scope)
        self.assertNotEqual(first.id, second.id)

    def test_exception_exits_scope(self):
        declaration = self.parse("int x;").declarations[0]
        table = SymbolTable()

        with self.assertRaisesRegex(RuntimeError, "stop"):
            with table.scope():
                table.declare(declaration)
                raise RuntimeError("stop")

        self.assertIsNone(table.lookup("x"))

    def test_records_preserve_function_signature_and_initializer(self):
        array, constant, function = self.parse(
            "int values[2] = {1, 2}; final bool enabled = true; int f(bool flag) { return 0; }"
        ).declarations
        table = SymbolTable()
        variable = table.declare(array)
        fixed_value = table.declare(constant)
        routine = table.declare(function)
        with table.scope():
            parameter = table.declare(function.parameters[0])

        self.assertEqual(
            [symbol.kind for symbol in table.symbols],
            [SymbolKind.VARIABLE, SymbolKind.CONSTANT, SymbolKind.FUNCTION, SymbolKind.PARAMETER],
        )
        self.assertEqual(variable.declaration.array_size.lexeme, "2")
        self.assertEqual(len(variable.declaration.initializer.elements), 2)
        self.assertEqual(fixed_value.declaration.initializer.lexeme, "true")
        self.assertEqual(routine.declared_type, TokenKind.INT)
        self.assertEqual(routine.declaration.parameters[0].declared_type, TokenKind.BOOL)
        self.assertEqual(parameter.name, "flag")
        self.assertIsNone(table.lookup("flag"))