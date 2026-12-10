import unittest

from minic.lexer import tokenize
from minic.tokens import SourcePosition, SourceSpan, TokenKind


class LexerTest(unittest.TestCase):
    def test_keywords_and_identifiers(self):
        words = (
            "int bool void final if else while for return print true false "
            "and or not break continue If intValue _value2 String string"
        ).split()
        result = tokenize(" ".join(words))
        expected = [TokenKind(word) for word in words[:17]]
        expected.extend([TokenKind.IDENT] * 5)
        expected.append(TokenKind.EOF)
        self.assertEqual([token.kind for token in result.tokens], expected)
        self.assertEqual(result.diagnostics, ())

    def test_symbols_and_longest_match(self):
        symbols = (
            "++ -- == != <= >= + - * / % = < > ( ) [ ] { } , ;"
        ).split()
        result = tokenize(" ".join(symbols))
        self.assertEqual(
            [token.kind for token in result.tokens],
            [TokenKind(symbol) for symbol in symbols] + [TokenKind.EOF],
        )
        self.assertEqual(result.diagnostics, ())

    def test_integer_lexemes_and_numeric_prefix(self):
        result = tokenize("-007 123abc")
        self.assertEqual(
            [(token.kind, token.lexeme) for token in result.tokens],
            [
                (TokenKind.MINUS, "-"),
                (TokenKind.INT_LIT, "007"),
                (TokenKind.INT_LIT, "123"),
                (TokenKind.IDENT, "abc"),
                (TokenKind.EOF, ""),
            ],
        )
        self.assertEqual(result.diagnostics, ())

    def test_comments_and_source_spans(self):
        result = tokenize("// line\r\n/* first\rsecond */\n\tint")
        self.assertEqual([token.kind for token in result.tokens],
                         [TokenKind.INT, TokenKind.EOF])
        self.assertEqual(
            result.tokens[0].span,
            SourceSpan(SourcePosition(4, 2), SourcePosition(4, 5)),
        )
        self.assertEqual(
            result.tokens[1].span,
            SourceSpan(SourcePosition(4, 5), SourcePosition(4, 5)),
        )
        self.assertEqual(result.diagnostics, ())

    def test_line_comment_can_end_at_eof(self):
        result = tokenize("// comment")
        self.assertEqual([token.kind for token in result.tokens], [TokenKind.EOF])
        self.assertEqual(result.diagnostics, ())

    def test_unterminated_comment_points_to_opening_delimiter(self):
        result = tokenize("int\n /* comment\n")
        self.assertEqual(len(result.diagnostics), 1)
        self.assertEqual(
            result.diagnostics[0].span,
            SourceSpan(SourcePosition(2, 2), SourcePosition(2, 4)),
        )
        self.assertEqual(result.tokens[-1].span.start, SourcePosition(3, 1))

    def test_invalid_characters_reported_and_scanning_continues(self):
        result = tokenize("1.5 @ ! && || int")
        self.assertEqual(
            [item.span.start.column for item in result.diagnostics],
            [2, 5, 7, 9, 10, 12, 13],
        )
        self.assertTrue(all(item.phase == "lexical" for item in result.diagnostics))
        self.assertEqual(result.tokens[-2].kind, TokenKind.INT)

    def test_empty_input(self):
        result = tokenize("")
        self.assertEqual([token.kind for token in result.tokens], [TokenKind.EOF])
        self.assertEqual(result.tokens[0].span.start, SourcePosition(1, 1))
        self.assertEqual(result.diagnostics, ())