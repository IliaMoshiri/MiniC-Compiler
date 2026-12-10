from dataclasses import dataclass

from .tokens import SourceSpan, TokenKind


@dataclass(frozen=True)
class Expr:
    span: SourceSpan


@dataclass(frozen=True)
class Literal(Expr):
    kind: TokenKind
    lexeme: str


@dataclass(frozen=True)
class Identifier(Expr):
    name: str


@dataclass(frozen=True)
class GroupExpr(Expr):
    expression: Expr


@dataclass(frozen=True)
class UnaryExpr(Expr):
    operator: TokenKind
    operand: Expr


@dataclass(frozen=True)
class PostfixExpr(Expr):
    operator: TokenKind
    operand: Expr


@dataclass(frozen=True)
class BinaryExpr(Expr):
    left: Expr
    operator: TokenKind
    right: Expr


@dataclass(frozen=True)
class CallExpr(Expr):
    callee: Identifier
    arguments: tuple[Expr, ...]


@dataclass(frozen=True)
class ArrayAccess(Expr):
    array: Identifier
    index: Expr