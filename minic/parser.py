from .ast_nodes import (
    ArrayAccess,
    BinaryExpr,
    CallExpr,
    Expr,
    GroupExpr,
    Identifier,
    Literal,
    PostfixExpr,
    UnaryExpr,
)
from .diagnostics import Diagnostic
from .tokens import SourceSpan, Token, TokenKind


# Each entry corresponds to one grammar level, from OrExpr to MulExpr.
_BINARY_LEVELS = (
    (TokenKind.OR,),
    (TokenKind.AND,),
    (TokenKind.EQ, TokenKind.NE),
    (TokenKind.LT, TokenKind.LE, TokenKind.GT, TokenKind.GE),
    (TokenKind.PLUS, TokenKind.MINUS),
    (TokenKind.STAR, TokenKind.SLASH, TokenKind.PERCENT),
)


class ParseError(Exception):
    def __init__(self, diagnostic: Diagnostic) -> None:
        super().__init__(diagnostic.message)
        self.diagnostic = diagnostic


class Parser:
    """Parse a stream of tokens terminated by EOF."""

    def __init__(self, tokens: tuple[Token, ...]) -> None:
        self._tokens = tokens
        self._index = 0

    @property
    def current(self) -> Token:
        return self._tokens[self._index]

    def _advance(self) -> Token:
        token = self.current
        if token.kind is not TokenKind.EOF:
            self._index += 1
        return token

    def _expect(self, kind: TokenKind, message: str) -> Token:
        if self.current.kind is not kind:
            raise ParseError(Diagnostic("syntax", self.current.span, message))
        return self._advance()

    def parse_expression(self) -> Expr:
        """Parse an expression and leave the following token for the caller."""
        return self._parse_binary(0)

    def _parse_binary(self, level: int) -> Expr:
        if level == len(_BINARY_LEVELS):
            return self._parse_unary()

        left = self._parse_binary(level + 1)
        while self.current.kind in _BINARY_LEVELS[level]:
            operator = self._advance()
            right = self._parse_binary(level + 1)
            left = BinaryExpr(
                SourceSpan(left.span.start, right.span.end),
                left,
                operator.kind,
                right,
            )
        return left

    def _parse_unary(self) -> Expr:
        if self.current.kind in (TokenKind.NOT, TokenKind.MINUS):
            operator = self._advance()
            operand = self._parse_unary()
            return UnaryExpr(
                SourceSpan(operator.span.start, operand.span.end),
                operator.kind,
                operand,
            )

        expression = self._parse_primary()
        while self.current.kind in (TokenKind.INCREMENT, TokenKind.DECREMENT):
            operator = self._advance()
            expression = PostfixExpr(
                SourceSpan(expression.span.start, operator.span.end),
                operator.kind,
                expression,
            )
        return expression

    def _parse_primary(self) -> Expr:
        token = self.current
        if token.kind in (TokenKind.INT_LIT, TokenKind.TRUE, TokenKind.FALSE):
            self._advance()
            return Literal(token.span, token.kind, token.lexeme)

        if token.kind is TokenKind.IDENT:
            self._advance()
            identifier = Identifier(token.span, token.lexeme)
            if self.current.kind is TokenKind.LPAREN:
                return self._parse_call(identifier)
            if self.current.kind is TokenKind.LBRACK:
                self._advance()
                index = self.parse_expression()
                close = self._expect(TokenKind.RBRACK, "Expected ']' after index.")
                return ArrayAccess(
                    SourceSpan(token.span.start, close.span.end), identifier, index
                )
            return identifier

        if token.kind is TokenKind.LPAREN:
            self._advance()
            expression = self.parse_expression()
            close = self._expect(TokenKind.RPAREN, "Expected ')' after expression.")
            return GroupExpr(SourceSpan(token.span.start, close.span.end), expression)

        found = repr(token.lexeme) if token.lexeme else "end of input"
        raise ParseError(
            Diagnostic("syntax", token.span, f"Expected an expression, found {found}.")
        )

    def _parse_call(self, callee: Identifier) -> CallExpr:
        self._advance()
        arguments = []
        if self.current.kind is not TokenKind.RPAREN:
            arguments.append(self.parse_expression())
            while self.current.kind is TokenKind.COMMA:
                self._advance()
                arguments.append(self.parse_expression())
        close = self._expect(TokenKind.RPAREN, "Expected ')' after arguments.")
        return CallExpr(
            SourceSpan(callee.span.start, close.span.end), callee, tuple(arguments)
        )


def parse_expression(tokens: tuple[Token, ...]) -> Expr:
    """Parse a standalone expression from a lexically valid token stream."""
    parser = Parser(tokens)
    expression = parser.parse_expression()
    parser._expect(TokenKind.EOF, "Expected end of input after expression.")
    return expression