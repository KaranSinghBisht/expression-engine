from typing import Any, Dict, Callable, List

from lexer import TokenType
from ast_nodes import (
    AST,
    Number,
    Var,
    Assign,
    BinaryOp,
    UnaryOp,
    FuncCall,
)


class EvaluationError(Exception):
    """Errors raised while evaluating the AST."""
    pass


class Evaluator:
    """
    Walks the AST and evaluates it using a variable environment
    and a small set of pure built-in functions.
    """

    def __init__(self):
        self.env: Dict[str, Any] = {}
        self.functions: Dict[str, Callable[..., Any]] = {
            "max": max,
            "min": min,
            "abs": abs,
            # add more pure functions if needed
        }

    def eval(self, node: AST) -> Any:
        if isinstance(node, Number):
            return node.value

        if isinstance(node, Var):
            if node.name not in self.env:
                raise EvaluationError(f"Undefined variable '{node.name}'")
            return self.env[node.name]

        if isinstance(node, Assign):
            value = self.eval(node.expr)
            self.env[node.name] = value
            return value

        if isinstance(node, UnaryOp):
            val = self.eval(node.expr)
            if node.op.type == TokenType.PLUS:
                return +val
            if node.op.type == TokenType.MINUS:
                return -val
            raise EvaluationError(f"Unsupported unary operator {node.op.value}")

        if isinstance(node, BinaryOp):
            left = self.eval(node.left)
            right = self.eval(node.right)

            if node.op.type == TokenType.PLUS:
                return left + right
            if node.op.type == TokenType.MINUS:
                return left - right
            if node.op.type == TokenType.STAR:
                return left * right
            if node.op.type == TokenType.SLASH:
                if right == 0:
                    raise EvaluationError("Division by zero")
                return left / right

            raise EvaluationError(f"Unsupported binary operator {node.op.value}")

        if isinstance(node, FuncCall):
            if node.name not in self.functions:
                raise EvaluationError(f"Unknown function '{node.name}'")
            fn = self.functions[node.name]
            args: List[Any] = [self.eval(arg) for arg in node.args]
            try:
                return fn(*args)
            except Exception as e:
                raise EvaluationError(f"Error in function '{node.name}': {e}")

        raise EvaluationError(f"Unknown AST node type: {type(node)}")


def evaluate_expression(text: str, evaluator: Evaluator) -> Any:
    """
    Convenience helper: lex -> parse -> evaluate a single expression.
    Reuses the given Evaluator to preserve variable bindings.
    """
    from lexer import Lexer  # imported here to avoid circular imports
    from parser import Parser

    lexer = Lexer(text)
    parser = Parser(lexer)
    ast = parser.parse()
    return evaluator.eval(ast)
