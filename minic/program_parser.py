from dataclasses import replace

from . import ast_nodes as ast
from .diagnostics import Diagnostic
from .parser import ParseError, Parser
from .tokens import SourceSpan, Token, TokenKind


_VALUE_TYPES = (TokenKind.INT, TokenKind.BOOL)
_LVALUES = (ast.Identifier, ast.ArrayAccess)


class ProgramParser(Parser):
    def parse_program(self) -> ast.Program:
        start = self.current.span.start
        declarations = []
        while self.current.kind is not TokenKind.EOF:
            declarations.append(self._parse_global())
        return ast.Program(
            SourceSpan(start, self.current.span.end), tuple(declarations)
        )

    def _parse_type(self, allow_void: bool = False) -> Token:
        if self.current.kind in _VALUE_TYPES:
            return self._advance()
        if allow_void and self.current.kind is TokenKind.VOID:
            return self._advance()
        raise ParseError(Diagnostic("syntax", self.current.span, "Expected a type."))

    def _parse_name(self) -> ast.Identifier:
        token = self._expect(TokenKind.IDENT, "Expected an identifier.")
        return ast.Identifier(token.span, token.lexeme)

    def _parse_global(self) -> ast.VarDecl | ast.ConstDecl | ast.FunctionDecl:
        if self.current.kind is TokenKind.FINAL:
            return self._parse_const()
        type_token = self._parse_type(allow_void=True)
        name = self._parse_name()
        if self.current.kind is TokenKind.LPAREN:
            return self._parse_function(type_token, name)
        if type_token.kind is TokenKind.VOID:
            raise ParseError(
                Diagnostic("syntax", type_token.span, "Only functions can have type void.")
            )
        return self._end_statement(self._parse_var_core(type_token, name))

    def _parse_function(self, type_token: Token, name: ast.Identifier) -> ast.FunctionDecl:
        self._advance()
        parameters = []
        if self.current.kind is not TokenKind.RPAREN:
            parameters.append(self._parse_parameter())
            while self.current.kind is TokenKind.COMMA:
                self._advance()
                parameters.append(self._parse_parameter())
        self._expect(TokenKind.RPAREN, "Expected ')' after parameter list.")
        body = self._parse_block()
        return ast.FunctionDecl(
            SourceSpan(type_token.span.start, body.span.end),
            type_token.kind, name, tuple(parameters), body,
        )

    def _parse_parameter(self) -> ast.Parameter:
        type_token = self._parse_type()
        name = self._parse_name()
        return ast.Parameter(
            SourceSpan(type_token.span.start, name.span.end), type_token.kind, name
        )

    def _parse_var_core(self, type_token: Token, name: ast.Identifier) -> ast.VarDecl:
        size = None
        initializer = None
        end = name.span.end
        if self.current.kind is TokenKind.LBRACK:
            self._advance()
            number = self._expect(TokenKind.INT_LIT, "Expected an integer array size.")
            size = ast.Literal(number.span, number.kind, number.lexeme)
            end = self._expect(TokenKind.RBRACK, "Expected ']' after array size.").span.end
        if self.current.kind is TokenKind.ASSIGN:
            self._advance()
            initializer = (
                self.parse_expression() if size is None else self._parse_array_initializer()
            )
            end = initializer.span.end
        return ast.VarDecl(
            SourceSpan(type_token.span.start, end),
            type_token.kind, name, size, initializer,
        )

    def _parse_array_initializer(self) -> ast.ArrayInitializer:
        opening = self._expect(TokenKind.LBRACE, "Expected '{' before array initializer.")
        elements = [self.parse_expression()]
        while self.current.kind is TokenKind.COMMA:
            self._advance()
            elements.append(self.parse_expression())
        closing = self._expect(TokenKind.RBRACE, "Expected '}' after array initializer.")
        return ast.ArrayInitializer(
            SourceSpan(opening.span.start, closing.span.end), tuple(elements)
        )

    def _parse_const(self) -> ast.ConstDecl:
        start = self._advance().span.start
        type_token = self._parse_type()
        name = self._parse_name()
        self._expect(TokenKind.ASSIGN, "Expected '=' in constant declaration.")
        value = self.parse_expression()
        return self._end_statement(
            ast.ConstDecl(SourceSpan(start, value.span.end), type_token.kind, name, value)
        )

    def _end_statement(self, node):
        end = self._expect(TokenKind.SEMICOLON, "Expected ';' at end of statement.")
        return replace(node, span=SourceSpan(node.span.start, end.span.end))

    def _parse_block(self) -> ast.Block:
        opening = self._expect(TokenKind.LBRACE, "Expected '{' to start a block.")
        statements = []
        while self.current.kind not in (TokenKind.RBRACE, TokenKind.EOF):
            statements.append(self._parse_statement())
        closing = self._expect(TokenKind.RBRACE, "Expected '}' to close the block.")
        return ast.Block(SourceSpan(opening.span.start, closing.span.end), tuple(statements))

    def _parse_statement(self) -> ast.Stmt | ast.VarDecl | ast.ConstDecl:
        token = self.current
        if token.kind in _VALUE_TYPES:
            return self._end_statement(self._parse_var_core(self._advance(), self._parse_name()))
        if token.kind is TokenKind.FINAL:
            return self._parse_const()
        if token.kind is TokenKind.LBRACE:
            return self._parse_block()
        if token.kind is TokenKind.FOR:
            return self._parse_for()
        if token.kind in (TokenKind.IF, TokenKind.WHILE):
            return self._parse_conditional()
        if token.kind in (TokenKind.BREAK, TokenKind.CONTINUE):
            self._advance()
            node_type = ast.BreakStmt if token.kind is TokenKind.BREAK else ast.ContinueStmt
            return self._end_statement(node_type(token.span))
        if token.kind is TokenKind.RETURN:
            self._advance()
            value = None if self.current.kind is TokenKind.SEMICOLON else self.parse_expression()
            return self._end_statement(ast.ReturnStmt(token.span, value))
        if token.kind is TokenKind.PRINT:
            self._advance()
            return self._end_statement(ast.PrintStmt(token.span, self.parse_expression()))
        expression = self.parse_expression()
        if self.current.kind is TokenKind.ASSIGN:
            return self._end_statement(self._parse_assignment(expression))
        return self._end_statement(ast.ExprStmt(expression.span, expression))

    def _parse_assignment(self, target: ast.Expr) -> ast.AssignStmt:
        if not isinstance(target, _LVALUES):
            raise ParseError(Diagnostic("syntax", target.span, "Expected an assignment target."))
        self._expect(TokenKind.ASSIGN, "Expected '=' after assignment target.")
        value = self.parse_expression()
        return ast.AssignStmt(SourceSpan(target.span.start, value.span.end), target, value)

    def _parse_conditional(self) -> ast.IfStmt | ast.WhileStmt:
        keyword = self._advance()
        self._expect(TokenKind.LPAREN, "Expected '(' before condition.")
        condition = self.parse_expression()
        self._expect(TokenKind.RPAREN, "Expected ')' after condition.")
        body = self._parse_statement()
        if keyword.kind is TokenKind.WHILE:
            return ast.WhileStmt(SourceSpan(keyword.span.start, body.span.end), condition, body)
        else_branch = None
        if self.current.kind is TokenKind.ELSE:
            self._advance()
            else_branch = self._parse_statement()
        end = body.span.end if else_branch is None else else_branch.span.end
        return ast.IfStmt(SourceSpan(keyword.span.start, end), condition, body, else_branch)

    def _parse_for(self) -> ast.ForStmt:
        start = self._advance().span.start
        self._expect(TokenKind.LPAREN, "Expected '(' after for.")
        initializer = None
        if self.current.kind in _VALUE_TYPES:
            initializer = self._parse_var_core(self._advance(), self._parse_name())
        elif self.current.kind is not TokenKind.SEMICOLON:
            initializer = self._parse_assignment(self.parse_expression())
        self._expect(TokenKind.SEMICOLON, "Expected ';' after for initializer.")

        condition = None
        if self.current.kind is not TokenKind.SEMICOLON:
            condition = self.parse_expression()
        self._expect(TokenKind.SEMICOLON, "Expected ';' after for condition.")

        post = None
        if self.current.kind is not TokenKind.RPAREN:
            post = self._parse_for_post()
        self._expect(TokenKind.RPAREN, "Expected ')' after for header.")
        body = self._parse_statement()
        return ast.ForStmt(SourceSpan(start, body.span.end), initializer, condition, post, body)

    def _parse_for_post(self) -> ast.AssignStmt | ast.PostfixExpr:
        expression = self.parse_expression()
        if self.current.kind is TokenKind.ASSIGN:
            return self._parse_assignment(expression)
        if isinstance(expression, ast.PostfixExpr) and isinstance(expression.operand, _LVALUES):
            return expression
        raise ParseError(
            Diagnostic("syntax", expression.span, "Expected an assignment or postfix update.")
        )


def parse_program(tokens: tuple[Token, ...]) -> ast.Program:
    """Parse a complete program from a lexically valid token stream."""
    return ProgramParser(tokens).parse_program()