from dataclasses import dataclass

from . import ast_nodes as ast
from .diagnostics import Diagnostic
from .parser import ParseError
from .program_parser import ProgramParser
from .tokens import SourceSpan, Token, TokenKind as Kind


_GLOBAL_START = (Kind.INT, Kind.BOOL, Kind.VOID, Kind.FINAL)
_STATEMENT_START = (
    Kind.INT, Kind.BOOL, Kind.FINAL, Kind.IF, Kind.WHILE, Kind.FOR,
    Kind.RETURN, Kind.PRINT, Kind.BREAK, Kind.CONTINUE,
)


@dataclass(frozen=True)
class SyntaxResult:
    program: ast.Program | None
    diagnostics: tuple[Diagnostic, ...]


class _RecoveringParser(ProgramParser):
    def __init__(self, tokens: tuple[Token, ...]) -> None:
        super().__init__(tokens)
        self.diagnostics: list[Diagnostic] = []

    def parse_program(self) -> ast.Program:
        start = self.current.span.start
        declarations = []
        while self.current.kind is not Kind.EOF:
            entry = self._index
            try:
                declarations.append(self._parse_global())
            except ParseError as error:
                self.diagnostics.append(error.diagnostic)
                self._synchronize(entry, in_block=False)
        return ast.Program(
            SourceSpan(start, self.current.span.end), tuple(declarations)
        )

    def _parse_block(self) -> ast.Block:
        opening = self._expect(Kind.LBRACE, "Expected '{' to start a block.")
        statements = []
        while self.current.kind not in (Kind.RBRACE, Kind.EOF):
            entry = self._index
            try:
                statements.append(self._parse_statement())
            except ParseError as error:
                self.diagnostics.append(error.diagnostic)
                self._synchronize(entry, in_block=True)
        closing = self._expect(Kind.RBRACE, "Expected '}' to close the block.")
        return ast.Block(
            SourceSpan(opening.span.start, closing.span.end), tuple(statements)
        )

    def _synchronize(self, entry: int, *, in_block: bool) -> None:
        starters = _STATEMENT_START if in_block else _GLOBAL_START
        # Semicolons inside a malformed for header are not statement boundaries.
        header_depth = 0
        if in_block and self._tokens[entry].kind is Kind.FOR:
            consumed = self._tokens[entry:self._index]
            header_depth = sum(token.kind is Kind.LPAREN for token in consumed)
            header_depth -= sum(token.kind is Kind.RPAREN for token in consumed)

        while self.current.kind is not Kind.EOF:
            kind = self.current.kind
            if in_block and kind is Kind.RBRACE:
                return
            if self._index > entry and kind in starters:
                return
            if kind is Kind.SEMICOLON and header_depth <= 0:
                self._advance()
                return
            if kind is Kind.LBRACE:
                self._skip_braced_region()
                return
            if header_depth > 0:
                if kind is Kind.LPAREN:
                    header_depth += 1
                elif kind is Kind.RPAREN:
                    header_depth -= 1
            self._advance()

    def _skip_braced_region(self) -> None:
        depth = 1
        self._advance()
        while depth and self.current.kind is not Kind.EOF:
            kind = self._advance().kind
            if kind is Kind.LBRACE:
                depth += 1
            elif kind is Kind.RBRACE:
                depth -= 1


def parse_with_recovery(tokens: tuple[Token, ...]) -> SyntaxResult:
    """Parse a lexically valid stream and discard the AST if recovery reports errors."""
    parser = _RecoveringParser(tokens)
    program = parser.parse_program()
    diagnostics = tuple(
        sorted(parser.diagnostics, key=lambda item: (item.span.start.line, item.span.start.column))
    )
    return SyntaxResult(None if diagnostics else program, diagnostics)