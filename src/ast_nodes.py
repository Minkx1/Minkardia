"""
Abstract Syntax Tree nodes structures for parser.
"""

from dataclasses import dataclass, field
from typing import Literal as LiteralType
from typing import Any

from .tokens import Token


__all__: list[str] = ["ASTNode", "NullStatement", "BlockStatement", "Literal", "Identifier", "BinaryOperation", "BinaryOperation", "UnaryOperation", "BooleanOperation", "AssignmentStatement", "IfStatement", "WhileStatement", "ForStatement", "FunctionDeclarationStatement", "FunctionCallStatement"]

class ASTNode:
    ROOT: "ASTNode | None" = None

    def to_json(self) -> dict[str, Any]:
        raise NotImplementedError

class NullStatement(ASTNode):
    """Placeholder statment"""
    def to_json(self) -> dict[str, Any]:
        return {"type": "Null Statement"}


@dataclass
class BlockStatement(ASTNode):  # {do1; do2; do3}
    statements: list[ASTNode]

    def to_json(self) -> dict[str, Any]:
        return {
            "type": "Block Statement",
            "body": [s.to_json() for s in self.statements],
        }


@dataclass
class Literal(ASTNode):
    type: LiteralType["Numeric", "String", "Boolean"]
    value: int | float | str | bool
    json: dict[str, Any] = field(default_factory=dict[str, Any])

    def __post_init__(self):
        match self.type:
            case "Numeric":
                if isinstance(self.value, Token):
                    self.value = self.value.value
                elif not isinstance(self.value, (float, int)):
                    raise TypeError("Unsupported Literal[Numeric] value type.")
                self.json = {"type": "Literal[Numeric]", "value": self.value}

            case "String":
                if isinstance(self.value, Token):
                    self.value = self.value.value
                elif not isinstance(self.value, str):
                    raise TypeError("Unsupported Literal[String] value type.")
                self.json = {"type": "Literal[String]", "value": self.value}

            case "Boolean":
                if not isinstance(self.value, bool):
                    raise TypeError("Unsupported Literal[Boolean] value type.")
                self.json = {"type": "Literal[Boolean]", "value": self.value}

            case _:
                raise ParserError(f"Unknown Literal type: {self.type}.")

    def to_json(self) -> dict[str, Any]:
        return self.json


@dataclass
class Identifier(ASTNode):
    value: str

    def __init__(self, token_or_str: Token | str):
        self.value = (
            token_or_str.value if isinstance(token_or_str, Token) else token_or_str
        )

    def to_json(self):
        return {"type": "Identifier", "value": self.value}


@dataclass
class BinaryOperation(ASTNode):
    """+, -, *, /, %"""

    left: ASTNode
    op: Token
    right: ASTNode

    def to_json(self) -> dict[str, Any]:
        return {
            "type": "Binary Expression",
            "operator": self.op.value,
            "left": self.left.to_json(),
            "right": self.right.to_json(),
        }


@dataclass
class UnaryOperation(ASTNode):
    """Unary operators: -, +, !"""

    op: Token
    operand: ASTNode

    def to_json(self) -> dict[str, Any]:
        return {
            "type": "Unary Expression",
            "operator": self.op.value,
            "operand": self.operand.to_json(),
        }


@dataclass
class BooleanOperation(ASTNode):
    op1: ASTNode
    operation: str
    op2: ASTNode

    def __init__(self, op1: ASTNode, operation: Token, op2: ASTNode):
        self.op1 = op1
        self.operation = operation.value
        self.op2 = op2

    def to_json(self) -> dict[str, Any]:
        return {
            "type": "Boolean Expression",
            "Expression": {
                "Operation": self.operation,
                "Operand1": self.op1.to_json(),
                "Operand2": self.op2.to_json(),
            },
        }


@dataclass
class AssignmentStatement(ASTNode):
    target: Identifier
    value: ASTNode

    def to_json(self) -> dict[str, Any]:
        return {
            "type": "Assignment",
            "target": self.target.to_json(),
            "value": self.value.to_json(),
        }


class IfStatement(ASTNode):
    def __init__(
        self,
        condition: BooleanOperation,
        body: BlockStatement,
        elif_list: list[tuple[ASTNode, BlockStatement]] | None = None,
        else_body: BlockStatement | None = None,
    ):
        self.condition = condition
        self.body = body
        self.elif_list = elif_list or []
        self.else_body = else_body

    def to_json(self) -> dict[str, Any]:
        j: dict[str, Any] = {
            "type": "If Statement",
            "If": {
                "condition": self.condition.to_json(),
                "body": self.body.to_json(),
            },
        }
        if self.elif_list:
            j["Elif"] = [
                {"condition": c.to_json(), "body": b.to_json()}
                for c, b in self.elif_list
            ]
        if self.else_body:
            j["Else"] = self.else_body.to_json()

        return j


@dataclass
class WhileStatement(ASTNode):
    condition: BooleanOperation
    body: BlockStatement

    def to_json(self) -> dict[str, Any]:
        return {
            "type": "While Statement",
            "condition": self.condition.to_json(),
            "body": self.body.to_json(),
        }

@dataclass
class ForStatement(ASTNode):
    itterator_assignment: AssignmentStatement
    condition: BooleanOperation
    increment: AssignmentStatement
    body: BlockStatement

    def to_json(self) -> dict[str, Any]:
        return {
            "type": "For Statement",
            "itterator": self.itterator_assignment.to_json(),
            "condition": self.condition.to_json(),
            "increment": self.increment.to_json(),
            "body": self.body.to_json(),
        }


@dataclass
class FunctionDeclarationStatement(ASTNode):
    name: Identifier
    body: BlockStatement
    args: list[ASTNode]
    kwargs: dict[str, ASTNode] = field(default_factory=dict[str, ASTNode])

    def to_json(self) -> dict[str, Any]:
        return {
            "type": "Function Declaration Statement",
            "name": self.name,
            "args": [a.to_json() for a in self.args],
            "kwargs": {k: v.to_json() for k, v in self.kwargs.items()},
            "body": self.body.to_json(),
        }


@dataclass
class FunctionCallStatement(ASTNode):
    name: str
    args: list[ASTNode]
    kwargs: dict[str, ASTNode] = field(default_factory=dict[str, ASTNode])

    def to_json(self) -> dict[str, Any]:
        return {
            "type": "Function Call",
            "name": self.name,
            "args": [a.to_json() for a in self.args],
            "kwargs": {k: v.to_json() for k, v in self.kwargs.items()},
        }
