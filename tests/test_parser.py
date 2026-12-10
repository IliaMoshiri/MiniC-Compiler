import unittest

from minic.ast_nodes import ArrayAccess, BinaryExpr, CallExpr, GroupExpr, PostfixExpr
from minic.lexer import tokenize
from minic.parser import ParseError, Parser, parse_expression
from minic.tokens import SourcePosition, SourceSpan, TokenKind


class ExpressionParserTest(unittest.TestCase):
    def parse(self, source):
        result = tokenize(source)
        self.assertEqual(result.diagnostics, ())
        return parse_expression(result.tokens)

    def test_multiplication_binds_more_tightly_than_addition(self):
        expression = self.parse("a + b * 2")
        self.assertIsInstance(expression, BinaryExpr)
        self.assertEqual(expression.operator, TokenKind.PLUS)
        self.assertEqual(expression.left.name, "a")
        self.assertEqual(expression.right.operator, TokenKind.STAR)
        self.assertEqual(expression.right.right.lexeme, "2")

    def test_boolean_and_comparison_precedence(self):
        expression = self.parse("a and not b or x == y < z")
        self.assertEqual(expression.operator, TokenKind.OR)
        self.assertEqual(expression.left.operator, TokenKind.AND)
        self.assertEqual(expression.left.right.operator, TokenKind.NOT)
        self.assertEqual(expression.right.operator, TokenKind.EQ)
        self.assertEqual(expression.right.right.operator, TokenKind.LT)

    def test_subtraction_is_left_associative(self):
        expression = self.parse("a - b - c")
        self.assertEqual(expression.operator, TokenKind.MINUS)
        self.assertEqual(expression.left.operator, TokenKind.MINUS)
        self.assertEqual(expression.right.name, "c")

    def test_grouping_preserves_span(self):
        expression = self.parse("(a + b) * c")
        self.assertIsInstance(expression.left, GroupExpr)
        self.assertEqual(expression.left.expression.operator, TokenKind.PLUS)
        self.assertEqual(
            expression.left.span,
            SourceSpan(SourcePosition(1, 1), SourcePosition(1, 8)),
        )

    def test_call_arguments_include_nested_call_and_array_access(self):
        expression = self.parse("f(g(), a[i + 1])")
        self.assertIsInstance(expression, CallExpr)
        self.assertEqual(expression.callee.name, "f")
        nested_call, access = expression.arguments
        self.assertEqual(nested_call.arguments, ())
        self.assertIsInstance(access, ArrayAccess)
        self.assertEqual(access.array.name, "a")
        self.assertEqual(access.index.operator, TokenKind.PLUS)

    def test_postfix_binds_more_tightly_than_unary_minus(self):
        expression = self.parse("-a[i]++")
        self.assertEqual(expression.operator, TokenKind.MINUS)
        self.assertIsInstance(expression.operand, PostfixExpr)
        self.assertEqual(expression.operand.operator, TokenKind.INCREMENT)
        self.assertIsInstance(expression.operand.operand, ArrayAccess)

    def test_expression_leaves_statement_delimiter_for_caller(self):
        parser = Parser(tokenize("x + 1;").tokens)
        parser.parse_expression()
        self.assertEqual(parser.current.kind, TokenKind.SEMICOLON)

    def test_unexpected_operator_reports_its_position(self):
        with self.assertRaises(ParseError) as failure:
            self.parse("10 + * 5")
        diagnostic = failure.exception.diagnostic
        self.assertEqual(diagnostic.phase, "syntax")
        self.assertEqual(diagnostic.span.start, SourcePosition(1, 6))

    def test_malformed_expressions_are_rejected(self):
        for source in ("", "f(x,)", "a[1", "(x", "a = b", "1 2"):
            with self.subTest(source=source):
                with self.assertRaises(ParseError):
                    self.parse(source)