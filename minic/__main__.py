import json
import sys
from dataclasses import fields, is_dataclass
from pathlib import Path

from . import ast_nodes as ast
from .diagnostics import Diagnostic
from .lexer import tokenize
from .parser import ParseError
from .program_parser import parse_program
from .semantic import SemanticResult, analyze
from .symbols import Symbol
from .tokens import SourcePosition, TokenKind


def _position(position: SourcePosition) -> dict:
    return {"line": position.line, "column": position.column}


def _encode(value, result: SemanticResult):
    if isinstance(value, TokenKind):
        return value.value
    if isinstance(value, tuple):
        return [_encode(item, result) for item in value]
    if not is_dataclass(value):
        return value

    record = {
        "kind": type(value).__name__,
        "span": {"start": _position(value.span.start), "end": _position(value.span.end)},
    }
    for field in fields(value):
        if field.name != "span":
            key = "literal_kind" if field.name == "kind" else field.name
            record[key] = _encode(getattr(value, field.name), result)

    if isinstance(value, ast.Expr):
        expression_type = result.expression_types.get(value)
        if expression_type is not None:
            record["type"] = expression_type.value

    name = None
    if isinstance(value, ast.Identifier):
        name = value
    elif isinstance(value, ast.Decl):
        name = value.name
    elif isinstance(value, ast.CallExpr):
        name = value.callee
    elif isinstance(value, ast.ArrayAccess):
        name = value.array
    symbol = result.resolution.bindings.get(name)
    if symbol is not None:
        record["symbol_id"] = symbol.id
    return record


def _encode_symbol(symbol: Symbol, result: SemanticResult) -> dict:
    declaration = symbol.declaration
    record = {
        "id": symbol.id,
        "name": symbol.name,
        "entity": symbol.kind.value,
        "type": symbol.declared_type.value,
        "scope_id": symbol.scope_id,
        "declaration": _position(declaration.name.span.start),
    }
    if isinstance(declaration, ast.FunctionDecl):
        record["return_type"] = symbol.declared_type.value
        record["parameter_types"] = [
            parameter.declared_type.value for parameter in declaration.parameters
        ]
    if isinstance(declaration, ast.VarDecl) and declaration.array_size is not None:
        record["array_size"] = declaration.array_size.lexeme
    if isinstance(declaration, (ast.VarDecl, ast.ConstDecl)):
        if declaration.initializer is not None:
            record["initializer"] = _encode(declaration.initializer, result)
    return record


def _program_error(diagnostics: tuple[Diagnostic, ...]) -> int:
    payload = {
        "schema_version": 1,
        "status": "error",
        "diagnostics": [
            {**_position(item.span.start), "phase": item.phase, "message": item.message}
            for item in diagnostics
        ],
    }
    print(json.dumps(payload))
    return 1


def main(argv: list[str] | None = None) -> int:
    arguments = sys.argv[1:] if argv is None else argv
    if len(arguments) != 1:
        print("Usage: python -m minic <source-path>", file=sys.stderr)
        return 2

    path = Path(arguments[0])
    try:
        source = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        print(f"Source file is not valid UTF-8: {path}", file=sys.stderr)
        return 2
    except (OSError, ValueError) as error:
        print(f"Cannot read source file: {error}", file=sys.stderr)
        return 2

    lexed = tokenize(source)
    if lexed.diagnostics:
        return _program_error(lexed.diagnostics)
    try:
        program = parse_program(lexed.tokens)
    except ParseError as error:
        return _program_error((error.diagnostic,))

    result = analyze(program)
    if result.diagnostics:
        return _program_error(result.diagnostics)

    payload = {
        "schema_version": 1,
        "status": "ok",
        "diagnostics": [],
        "ast": _encode(result.program, result),
        "symbols": [_encode_symbol(symbol, result) for symbol in result.resolution.symbols],
    }
    print(json.dumps(payload))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())