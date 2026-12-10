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


@dataclass(frozen=True)
class Stmt:
    span: SourceSpan


@dataclass(frozen=True)
class Decl:
    span: SourceSpan
    declared_type: TokenKind
    name: Identifier


@dataclass(frozen=True)
class ArrayInitializer:
    span: SourceSpan
    elements: tuple[Expr, ...]


@dataclass(frozen=True)
class VarDecl(Decl):
    array_size: Literal | None
    initializer: Expr | ArrayInitializer | None


@dataclass(frozen=True)
class ConstDecl(Decl):
    initializer: Expr


@dataclass(frozen=True)
class Parameter(Decl):
    pass


@dataclass(frozen=True)
class Block(Stmt):
    statements: tuple[Stmt | VarDecl | ConstDecl, ...]


@dataclass(frozen=True)
class FunctionDecl(Decl):
    parameters: tuple[Parameter, ...]
    body: Block


@dataclass(frozen=True)
class Program:
    span: SourceSpan
    declarations: tuple[VarDecl | ConstDecl | FunctionDecl, ...]


@dataclass(frozen=True)
class AssignStmt(Stmt):
    target: Identifier | ArrayAccess
    value: Expr


@dataclass(frozen=True)
class ExprStmt(Stmt):
    expression: Expr


@dataclass(frozen=True)
class IfStmt(Stmt):
    condition: Expr
    then_branch: Stmt | VarDecl | ConstDecl
    else_branch: Stmt | VarDecl | ConstDecl | None


@dataclass(frozen=True)
class WhileStmt(Stmt):
    condition: Expr
    body: Stmt | VarDecl | ConstDecl


@dataclass(frozen=True)
class ForStmt(Stmt):
    initializer: VarDecl | AssignStmt | None
    condition: Expr | None
    post: AssignStmt | PostfixExpr | None
    body: Stmt | VarDecl | ConstDecl


@dataclass(frozen=True)
class ReturnStmt(Stmt):
    value: Expr | None


@dataclass(frozen=True)
class PrintStmt(Stmt):
    expression: Expr


@dataclass(frozen=True)
class BreakStmt(Stmt):
    pass


@dataclass(frozen=True)
class ContinueStmt(Stmt):
    pass