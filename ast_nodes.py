from dataclasses import dataclass
from typing import Any, List


@dataclass
class AST:
    """Base class for all AST nodes."""
    pass


@dataclass
class Number(AST):
    value: Any


@dataclass
class Var(AST):
    name: str


@dataclass
class Assign(AST):
    name: str
    expr: AST


@dataclass
class BinaryOp(AST):
    left: AST
    op: Any  # token object (we just need .type and .value)
    right: AST


@dataclass
class UnaryOp(AST):
    op: Any
    expr: AST


@dataclass
class FuncCall(AST):
    name: str
    args: List[AST]
