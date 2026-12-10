import re
from dataclasses import dataclass

from .diagnostics import Diagnostic
from .tokens import SourcePosition, SourceSpan, Token, TokenKind


_IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_INTEGER = re.compile(r"[0-9]+")
_KEYWORDS = {kind.value: kind for kind in TokenKind if kind.value.isalpha()}
_SYMBOLS = {
    kind.value: kind
    for kind in TokenKind
    if not kind.value.isalpha()
    and kind not in (TokenKind.IDENT, TokenKind.INT_LIT, TokenKind.EOF)
}


@dataclass(frozen=True)
class LexResult:
    tokens: tuple[Token, ...]
    diagnostics: tuple[Diagnostic, ...]


class _Scanner:
    def __init__(self, source: str) -> None:
        self.source = source.replace("\r\n", "\n").replace("\r", "\n")
        self.index = 0
        self.line = 1
        self.column = 1
        self.tokens: list[Token] = []
        self.diagnostics: list[Diagnostic] = []

    def position(self) -> SourcePosition:
        return SourcePosition(self.line, self.column)

    def consume(self, end: int) -> SourceSpan:
        start = self.position()
        consumed = self.source[self.index:end]
        self.index = end
        newlines = consumed.count("\n")
        if newlines:
            self.line += newlines
            self.column = len(consumed) - consumed.rfind("\n")
        else:
            self.column += len(consumed)
        return SourceSpan(start, self.position())

    def emit(self, kind: TokenKind, end: int) -> None:
        lexeme = self.source[self.index:end]
        self.tokens.append(Token(kind, lexeme, self.consume(end)))

    def scan(self) -> LexResult:
        source = self.source
        while self.index < len(source):
            start = self.index
            char = source[start]
            pair = source[start:start + 2]

            if char in " \t\n":
                self.consume(start + 1)
            elif pair == "//":
                end = source.find("\n", start + 2)
                self.consume(len(source) if end == -1 else end)
            elif pair == "/*":
                end = source.find("*/", start + 2)
                if end == -1:
                    span = self.consume(start + 2)
                    self.diagnostics.append(
                        Diagnostic("lexical", span, "Unterminated block comment.")
                    )
                    self.consume(len(source))
                else:
                    self.consume(end + 2)
            elif match := _IDENTIFIER.match(source, start):
                kind = _KEYWORDS.get(match.group(), TokenKind.IDENT)
                self.emit(kind, match.end())
            elif match := _INTEGER.match(source, start):
                self.emit(TokenKind.INT_LIT, match.end())
            elif pair in _SYMBOLS:
                self.emit(_SYMBOLS[pair], start + len(pair))
            elif char in _SYMBOLS:
                self.emit(_SYMBOLS[char], start + 1)
            else:
                span = self.consume(start + 1)
                self.diagnostics.append(
                    Diagnostic("lexical", span, f"Invalid character {char!r}.")
                )

        self.emit(TokenKind.EOF, self.index)
        return LexResult(tuple(self.tokens), tuple(self.diagnostics))


def tokenize(source: str) -> LexResult:
    """Scan MiniC source and return tokens and lexical diagnostics."""
    return _Scanner(source).scan()