from collections import Counter
from dataclasses import dataclass

from . import ast_nodes as ast
from .diagnostics import Diagnostic
from .symbols import RedeclarationError, Symbol, SymbolTable


@dataclass(frozen=True)
class ResolutionResult:
    symbols: tuple[Symbol, ...]
    bindings: dict[ast.Identifier, Symbol]
    diagnostics: tuple[Diagnostic, ...]


class _Resolver:
    def __init__(self) -> None:
        self.table = SymbolTable()
        self.bindings: dict[ast.Identifier, Symbol] = {}
        self.diagnostics: list[Diagnostic] = []
        self.pending: list[Counter[str]] = []

    def _error(self, name: ast.Identifier, message: str) -> None:
        self.diagnostics.append(Diagnostic("semantic", name.span, message))

    def _declare(
        self, declaration: ast.VarDecl | ast.ConstDecl | ast.FunctionDecl | ast.Parameter
    ) -> None:
        try:
            self.bindings[declaration.name] = self.table.declare(declaration)
        except RedeclarationError as error:
            self._error(declaration.name, str(error))

    def _bind(self, name: ast.Identifier) -> None:
        symbol = self.table.lookup(name.name)
        if symbol is not None:
            self.bindings[name] = symbol
        elif any(scope[name.name] for scope in self.pending):
            self._error(name, f"Name '{name.name}' used before declaration.")
        else:
            self._error(name, f"Undefined name '{name.name}'.")

    def _visit_region(self, nodes: tuple[ast.Decl | ast.Stmt, ...]) -> None:
        # Pending declarations affect diagnostics only, never lookup.
        pending = Counter(node.name.name for node in nodes if isinstance(node, ast.Decl))
        self.pending.append(pending)
        try:
            for node in nodes:
                self._visit(node)
                if isinstance(node, ast.Decl):
                    pending[node.name.name] -= 1
        finally:
            self.pending.pop()

    def _visit_body(self, body: ast.Stmt | ast.VarDecl | ast.ConstDecl) -> None:
        if isinstance(body, ast.Block):
            self._visit(body)
        else:
            with self.table.scope():
                self._visit_region((body,))

    def _visit(self, node: ast.Decl | ast.Stmt) -> None:
        match node:
            case ast.FunctionDecl(parameters=parameters, body=body):
                self._declare(node)
                with self.table.scope():
                    for parameter in parameters:
                        self._declare(parameter)
                    self._visit_region(body.statements)
            case ast.VarDecl(initializer=ast.ArrayInitializer(elements=elements)):
                for element in elements:
                    self._visit_expression(element)
                self._declare(node)
            case ast.VarDecl(initializer=value) | ast.ConstDecl(initializer=value):
                self._visit_expression(value)
                self._declare(node)
            case ast.Block(statements=statements):
                with self.table.scope():
                    self._visit_region(statements)
            case ast.AssignStmt(target=target, value=value):
                self._visit_expression(target)
                self._visit_expression(value)
            case ast.ExprStmt(expression=value) | ast.PrintStmt(expression=value):
                self._visit_expression(value)
            case ast.ReturnStmt(value=value):
                self._visit_expression(value)
            case ast.IfStmt(condition=condition, then_branch=then, else_branch=otherwise):
                self._visit_expression(condition)
                self._visit_body(then)
                if otherwise is not None:
                    self._visit_body(otherwise)
            case ast.WhileStmt(condition=condition, body=body):
                self._visit_expression(condition)
                self._visit_body(body)
            case ast.ForStmt(initializer=initializer, condition=condition, post=post, body=body):
                with self.table.scope():
                    if initializer is not None:
                        self._visit_region((initializer,))
                    self._visit_expression(condition)
                    if isinstance(post, ast.AssignStmt):
                        self._visit(post)
                    else:
                        self._visit_expression(post)
                    self._visit_body(body)
            case ast.BreakStmt() | ast.ContinueStmt():
                pass
            case _:
                raise TypeError(f"Unsupported declaration or statement: {type(node).__name__}")

    def _visit_expression(self, expression: ast.Expr | None) -> None:
        match expression:
            case ast.Identifier():
                self._bind(expression)
            case ast.CallExpr(callee=callee, arguments=arguments):
                self._bind(callee)
                for argument in arguments:
                    self._visit_expression(argument)
            case ast.ArrayAccess(array=array, index=index):
                self._bind(array)
                self._visit_expression(index)
            case ast.BinaryExpr(left=left, right=right):
                self._visit_expression(left)
                self._visit_expression(right)
            case ast.UnaryExpr(operand=operand) | ast.PostfixExpr(operand=operand):
                self._visit_expression(operand)
            case ast.GroupExpr(expression=inner):
                self._visit_expression(inner)
            case ast.Literal() | None:
                pass
            case _:
                raise TypeError(f"Unsupported expression: {type(expression).__name__}")


def resolve_names(program: ast.Program) -> ResolutionResult:
    resolver = _Resolver()
    resolver._visit_region(program.declarations)
    return ResolutionResult(
        resolver.table.symbols, resolver.bindings, tuple(resolver.diagnostics)
    )