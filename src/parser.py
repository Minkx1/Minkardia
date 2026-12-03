from dataclasses import dataclass
from typing import Any

from .ast_nodes import *
from .tokens import TokenType, Token

class ParserError(Exception): ...

@dataclass
class AbstractSyntaxTree(ASTNode):
    """Full programm representation as a list of commands(statements) grouped into an `Abstract Syntax Tree`"""
    statements: list[ASTNode]

    def __post_init__(self):
        if ASTNode.ROOT:
            raise ParserError(
                "Unintentional behavior: More than 1 `AbstractSyntaxTree` ASTNodes were created."
            )

        ASTNode.ROOT = self

    def push_statements(self, *stmts: ASTNode):
        self.statements.extend(stmts)

    def to_json(self) -> dict[str, Any]:
        return {"type": "Program", "body": [s.to_json() for s in self.statements]}


class Parser:
    """Syntax Analayzer that generates Abstract Syntax Tree from list of tokens"""
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self._pos = 0

        self.abstract_syntax_tree = None

    @property
    def cur_tok(self):
        return (
            self.tokens[self._pos] if self._pos < len(self.tokens) else self.tokens[-1] # <- EOF token
        )

    def peek_tok(self, step: int = 1) -> Token:
        """Returns next token in list"""
        if self._pos + step < len(self.tokens):
            return self.tokens[self._pos + step]
        else:
            raise EOFError

    def advance(self, step: int = 1) -> Token:
        self._pos += step
        return self.cur_tok

    def expect(self, *tok_types: TokenType) -> Token:
        if self.cur_tok.type in tok_types:
            t = self.cur_tok
            self.advance()
            return t
        raise ParserError(
            f"Expected {[t.name for t in tok_types]}, got {self.cur_tok.type.name} @ {self.cur_tok.pos}"
        )

    # --- MAIN ENTER POINT ---
    def parse_program(self) -> AbstractSyntaxTree:
        """Main entrypoint of parser, that builds AST from program and returns it."""
        self.statements: list[ASTNode] = []
        while not self.cur_tok.eof:
            stmt = self.parse_statement()
            if stmt:
                self.statements.append(stmt)

        self.abstract_syntax_tree = AbstractSyntaxTree(self.statements)

        return self.abstract_syntax_tree

    def parse_statement(self) -> ASTNode|None:
        """Method is used to parse statements - main instructions.
        Statements are `Assignments`, `Function calls`, `If statements` etc.
        """
        stmt = None
        tok = self.cur_tok

        # if tok.type == TokenType.IF:
        #     return self.parse_if()

        # elif tok.type == TokenType.WHILE:
        #     return self.parse_while()

        # elif tok.type == TokenType.IDENTIFIER:
        #     stmt = self.parse_identifier()

        # elif ...: ...

        self.expect(TokenType.SEMICOLON) # Semicolon at the end of each statement
        return stmt

    def parse_identifier(self) -> ASTNode:
        """Parses statements starting w/ identifiers, such as:
            - Assignment
            - Call
        """
        if self.cur_tok.type != TokenType.IDENTIFIER:
            raise ParserError(f"Unexpected behaviour: expected IDENTIFIER token.type, but got: {self.cur_tok}")

        if self.peek_tok().type == TokenType.ASSIGN:
            self.advance(2)
            return AssignmentStatement(Identifier(self.cur_tok), self.parse_expression())

        return NullStatement()

    def parse_expression(self) -> ASTNode:
        ...