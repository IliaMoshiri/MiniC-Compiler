from dataclasses import dataclass

from . import ast_nodes as ast
from .diagnostics import Diagnostic
from .name_resolution import ResolutionResult, resolve_names
from .symbols import SymbolKind
from .tokens import TokenKind as Kind


_LOGICAL = (Kind.AND, Kind.OR)
_EQUALITY = (Kind.EQ, Kind.NE)
_RELATIONAL = (Kind.LT, Kind.LE, Kind.GT, Kind.GE)


@dataclass(frozen=True)
class SemanticResult:
    program: ast.Program
    resolution: ResolutionResult
    expression_types: dict[ast.Expr, Kind]
    diagnostics: tuple[Diagnostic, ...]


class _TypeChecker:
    def __init__(self, resolution: ResolutionResult) -> None:
        self.bindings = resolution.bindings
        self.types: dict[ast.Expr, Kind] = {}
        self.diagnostics = list(resolution.diagnostics)

    def error(self, node, message: str) -> None:
        self.diagnostics.append(Diagnostic("semantic", node.span, message))

    def require(self, expression: ast.Expr, expected: Kind, context: str) -> bool:
        actual = self.infer(expression)
        if actual is None:
            return False
        if actual is not expected:
            self.error(expression, f"{context} requires {expected.value}, found {actual.value}.")
            return False
        return True

    def infer(self, expression: ast.Expr) -> Kind | None:
        result = self._infer(expression)
        if result is not None:
            self.types[expression] = result
        return result

    def _infer(self, expression: ast.Expr) -> Kind | None:
        match expression:
            case ast.Literal(kind=kind):
                return Kind.INT if kind is Kind.INT_LIT else Kind.BOOL
            case ast.Identifier():
                symbol = self.bindings.get(expression)
                if symbol is None:
                    return None
                declaration = symbol.declaration
                if isinstance(declaration, ast.FunctionDecl):
                    self.error(expression, "A function name must be called.")
                elif isinstance(declaration, ast.VarDecl) and declaration.array_size is not None:
                    self.error(expression, "An array name must be indexed.")
                else:
                    return symbol.declared_type
                return None
            case ast.GroupExpr(expression=inner):
                return self.infer(inner)
            case ast.UnaryExpr(operator=operator, operand=operand):
                expected = Kind.BOOL if operator is Kind.NOT else Kind.INT
                return expected if self.require(operand, expected, operator.value) else None
            case ast.PostfixExpr(operator=operator, operand=operand):
                actual = self.writable_type(operand)
                if actual is None:
                    return None
                if actual is not Kind.INT:
                    self.error(operand, f"{operator.value} requires int, found {actual.value}.")
                    return None
                return Kind.INT
            case ast.BinaryExpr():
                return self._binary(expression)
            case ast.ArrayAccess(array=array, index=index):
                valid_index = self.require(index, Kind.INT, "Array index")
                symbol = self.bindings.get(array)
                if symbol is None:
                    return None
                declaration = symbol.declaration
                if not isinstance(declaration, ast.VarDecl) or declaration.array_size is None:
                    self.error(array, f"Name '{array.name}' is not an array.")
                    return None
                return symbol.declared_type if valid_index else None
            case ast.CallExpr():
                return self._call(expression)
            case _:
                raise TypeError(f"Unsupported expression: {type(expression).__name__}")

    def _binary(self, expression: ast.BinaryExpr) -> Kind | None:
        left = self.infer(expression.left)
        right = self.infer(expression.right)
        if left is None or right is None:
            return None
        operator = expression.operator
        if operator in _EQUALITY:
            valid = left is right and left in (Kind.INT, Kind.BOOL)
        else:
            expected = Kind.BOOL if operator in _LOGICAL else Kind.INT
            valid = left is expected and right is expected
        if not valid:
            self.error(
                expression,
                f"Operator '{operator.value}' cannot be applied to {left.value} and {right.value}.",
            )
            return None
        return Kind.BOOL if operator in _LOGICAL + _EQUALITY + _RELATIONAL else Kind.INT

    def _call(self, expression: ast.CallExpr) -> Kind | None:
        arguments = [self.infer(argument) for argument in expression.arguments]
        symbol = self.bindings.get(expression.callee)
        if symbol is None:
            return None
        function = symbol.declaration
        if not isinstance(function, ast.FunctionDecl):
            self.error(expression.callee, f"Name '{symbol.name}' is not a function.")
            return None
        if len(arguments) != len(function.parameters):
            self.error(
                expression,
                f"Function '{symbol.name}' expects {len(function.parameters)} arguments "
                f"but received {len(arguments)}.",
            )
            return None
        valid = True
        for number, (argument, actual, parameter) in enumerate(
            zip(expression.arguments, arguments, function.parameters), start=1
        ):
            if actual is None:
                valid = False
            elif actual is not parameter.declared_type:
                self.error(
                    argument,
                    f"Argument {number} of '{symbol.name}' requires "
                    f"{parameter.declared_type.value}, found {actual.value}.",
                )
                valid = False
        return function.declared_type if valid else None

    def writable_type(self, target: ast.Expr) -> Kind | None:
        actual = self.infer(target)
        if not isinstance(target, (ast.Identifier, ast.ArrayAccess)):
            if actual is not None:
                self.error(target, "Expected a writable variable or array element.")
            return None
        if isinstance(target, ast.Identifier):
            symbol = self.bindings.get(target)
            if symbol is not None and symbol.kind is SymbolKind.CONSTANT:
                self.error(target, f"Cannot modify constant '{symbol.name}'.")
                return None
        return actual

    def _check_array(self, declaration: ast.VarDecl, size: ast.Literal) -> None:
        self.infer(size)
        length = size.lexeme.lstrip("0")
        if not length:
            self.error(size, "Array size must be positive.")
        initializer = declaration.initializer
        if isinstance(initializer, ast.ArrayInitializer):
            if length and length != str(len(initializer.elements)):
                self.error(initializer, "Array initializer must match the declared size.")
            for element in initializer.elements:
                self.require(element, declaration.declared_type, "Array initializer element")

    def visit(self, node: ast.Decl | ast.Stmt, return_type=Kind.VOID, loop_depth=0) -> None:
        match node:
            case ast.FunctionDecl(declared_type=kind, body=body):
                self.visit(body, kind)
            case ast.VarDecl(array_size=ast.Literal() as size):
                self._check_array(node, size)
            case ast.VarDecl(initializer=ast.Expr() as value) | ast.ConstDecl(initializer=value):
                self.require(value, node.declared_type, "Initializer")
            case ast.VarDecl():
                pass
            case ast.Block(statements=statements):
                for statement in statements:
                    self.visit(statement, return_type, loop_depth)
            case ast.AssignStmt(target=target, value=value):
                expected = self.writable_type(target)
                if expected is None:
                    self.infer(value)
                else:
                    self.require(value, expected, "Assignment")
            case ast.ExprStmt(expression=expression):
                actual = self.infer(expression)
                if actual is Kind.VOID and not isinstance(expression, ast.CallExpr):
                    self.error(expression, "A void result is allowed only in a standalone call.")
            case ast.PrintStmt(expression=expression):
                if self.infer(expression) is Kind.VOID:
                    self.error(expression, "Cannot print a void expression.")
            case ast.ReturnStmt(value=value):
                if value is None:
                    if return_type is not Kind.VOID:
                        self.error(node, f"Return requires a value of type {return_type.value}.")
                elif return_type is Kind.VOID:
                    self.infer(value)
                    self.error(value, "A void function cannot return a value.")
                else:
                    self.require(value, return_type, "Return")
            case ast.IfStmt(condition=condition, then_branch=then, else_branch=otherwise):
                self.require(condition, Kind.BOOL, "If condition")
                self.visit(then, return_type, loop_depth)
                if otherwise is not None:
                    self.visit(otherwise, return_type, loop_depth)
            case ast.WhileStmt(condition=condition, body=body):
                self.require(condition, Kind.BOOL, "While condition")
                self.visit(body, return_type, loop_depth + 1)
            case ast.ForStmt(initializer=initializer, condition=condition, post=post, body=body):
                if initializer is not None:
                    self.visit(initializer, return_type, loop_depth)
                if condition is not None:
                    self.require(condition, Kind.BOOL, "For condition")
                if isinstance(post, ast.AssignStmt):
                    self.visit(post, return_type, loop_depth)
                elif post is not None:
                    self.infer(post)
                self.visit(body, return_type, loop_depth + 1)
            case ast.BreakStmt() | ast.ContinueStmt():
                if loop_depth == 0:
                    keyword = "break" if isinstance(node, ast.BreakStmt) else "continue"
                    self.error(node, f"'{keyword}' is only allowed inside a loop.")
            case _:
                raise TypeError(f"Unsupported declaration or statement: {type(node).__name__}")


def analyze(program: ast.Program) -> SemanticResult:
    resolution = resolve_names(program)
    checker = _TypeChecker(resolution)
    for declaration in program.declarations:
        checker.visit(declaration)
    diagnostics = sorted(
        checker.diagnostics, key=lambda item: (item.span.start.line, item.span.start.column)
    )
    return SemanticResult(program, resolution, checker.types, tuple(diagnostics))