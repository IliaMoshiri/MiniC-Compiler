from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from enum import Enum

from . import ast_nodes as ast
from .tokens import TokenKind


class SymbolKind(Enum):
    VARIABLE = "variable"
    CONSTANT = "constant"
    FUNCTION = "function"
    PARAMETER = "parameter"


_SYMBOL_KINDS = {
    ast.VarDecl: SymbolKind.VARIABLE,
    ast.ConstDecl: SymbolKind.CONSTANT,
    ast.FunctionDecl: SymbolKind.FUNCTION,
    ast.Parameter: SymbolKind.PARAMETER,
}


@dataclass(frozen=True)
class Symbol:
    id: int
    scope_id: int
    kind: SymbolKind
    declaration: ast.Decl

    @property
    def name(self) -> str:
        return self.declaration.name.name

    @property
    def declared_type(self) -> TokenKind:
        return self.declaration.declared_type


class RedeclarationError(Exception):
    def __init__(self, declaration: ast.Decl, previous: Symbol) -> None:
        super().__init__(f"Name '{previous.name}' is already declared in this scope.")
        self.declaration = declaration
        self.previous = previous


@dataclass
class _Scope:
    id: int
    names: dict[str, Symbol]


class SymbolTable:
    def __init__(self) -> None:
        self._scopes = [_Scope(0, {})]
        self._next_scope_id = 1
        self._symbols: list[Symbol] = []

    @property
    def symbols(self) -> tuple[Symbol, ...]:
        """Return all declarations registered so far, in registration order."""
        return tuple(self._symbols)

    @contextmanager
    def scope(self) -> Iterator[int]:
        """Open a nested scope for the duration of the with block."""
        scope = _Scope(self._next_scope_id, {})
        self._next_scope_id += 1
        self._scopes.append(scope)
        try:
            yield scope.id
        finally:
            self._scopes.pop()

    def declare(
        self, declaration: ast.VarDecl | ast.ConstDecl | ast.FunctionDecl | ast.Parameter
    ) -> Symbol:
        scope = self._scopes[-1]
        name = declaration.name.name
        previous = scope.names.get(name)
        if previous is not None:
            raise RedeclarationError(declaration, previous)

        symbol = Symbol(
            len(self._symbols), scope.id, _SYMBOL_KINDS[type(declaration)], declaration
        )
        scope.names[name] = symbol
        self._symbols.append(symbol)
        return symbol

    def lookup(self, name: str) -> Symbol | None:
        for scope in reversed(self._scopes):
            symbol = scope.names.get(name)
            if symbol is not None:
                return symbol
        return None