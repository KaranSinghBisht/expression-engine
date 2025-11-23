from dataclasses import dataclass
from typing import Any, List, Dict, Callable, Optional

# =========================
# Tokenizer (Lexer)
# =========================

class TokenType:
    NUMBER = "NUMBER"
    IDENT = "IDENT"
    PLUS = "PLUS"
    MINUS = "MINUS"
    STAR = "STAR"
    SLASH = "SLASH"
    LPAREN = "LPAREN"
    RPAREN = "RPAREN"
    ASSIGN = "ASSIGN"
    COMMA = "COMMA"
    EOF = "EOF"


@dataclass
class Token:
    type: str
    value: Any
    pos: int


class LexerError(Exception):
    """Errors raised during lexing/tokenization."""
    pass


class Lexer:
    """Converts an input string into a stream of tokens."""

    def __init__(self, text: str):
        self.text = text
        self.pos = 0
        self.current_char: Optional[str] = text[0] if text else None

    def advance(self):
        self.pos += 1
        if self.pos >= len(self.text):
            self.current_char = None
        else:
            self.current_char = self.text[self.pos]

    def skip_whitespace(self):
        while self.current_char is not None and self.current_char.isspace():
            self.advance()

    def number(self) -> "Token":
        """Parse integer or float literals."""
        start_pos = self.pos
        has_dot = False
        num_str = ""

        while self.current_char is not None and (
            self.current_char.isdigit() or self.current_char == "."
        ):
            if self.current_char == ".":
                if has_dot:
                    raise LexerError(f"Invalid number literal at position {self.pos}")
                has_dot = True
            num_str += self.current_char
            self.advance()

        value = float(num_str) if has_dot else int(num_str)
        return Token(TokenType.NUMBER, value, start_pos)

    def ident(self) -> "Token":
        """Parse identifiers (variable / function names)."""
        start_pos = self.pos
        ident_str = ""
        while self.current_char is not None and (
            self.current_char.isalnum() or self.current_char == "_"
        ):
            ident_str += self.current_char
            self.advance()
        return Token(TokenType.IDENT, ident_str, start_pos)

    def get_next_token(self) -> "Token":
        """Return the next token from the input."""
        while self.current_char is not None:
            if self.current_char.isspace():
                self.skip_whitespace()
                continue

            if self.current_char.isdigit():
                return self.number()

            if self.current_char.isalpha() or self.current_char == "_":
                return self.ident()

            if self.current_char == "+":
                self.advance()
                return Token(TokenType.PLUS, "+", self.pos - 1)

            if self.current_char == "-":
                self.advance()
                return Token(TokenType.MINUS, "-", self.pos - 1)

            if self.current_char == "*":
                self.advance()
                return Token(TokenType.STAR, "*", self.pos - 1)

            if self.current_char == "/":
                self.advance()
                return Token(TokenType.SLASH, "/", self.pos - 1)

            if self.current_char == "(":
                self.advance()
                return Token(TokenType.LPAREN, "(", self.pos - 1)

            if self.current_char == ")":
                self.advance()
                return Token(TokenType.RPAREN, ")", self.pos - 1)

            if self.current_char == "=":
                self.advance()
                return Token(TokenType.ASSIGN, "=", self.pos - 1)

            if self.current_char == ",":
                self.advance()
                return Token(TokenType.COMMA, ",", self.pos - 1)

            raise LexerError(
                f"Unexpected character '{self.current_char}' at position {self.pos}"
            )

        return Token(TokenType.EOF, None, self.pos)


# =========================
# AST Nodes
# =========================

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
    expr: "AST"


@dataclass
class BinaryOp(AST):
    left: "AST"
    op: Token  # token object (we just need .type and .value)
    right: "AST"


@dataclass
class UnaryOp(AST):
    op: Token
    expr: "AST"


@dataclass
class FuncCall(AST):
    name: str
    args: List["AST"]


# =========================
# Parser
# =========================

class ParserError(Exception):
    """Errors raised while parsing (building the AST)."""
    pass


class Parser:
    """Recursive-descent parser.

    Grammar (simplified):

      statement : IDENT ASSIGN expr
                | expr

      expr     : term ((PLUS | MINUS) term)*
      term     : factor ((STAR | SLASH) factor)*
      factor   : (PLUS | MINUS) factor
               | primary

      primary  : NUMBER
               | IDENT
               | IDENT LPAREN arg_list? RPAREN
               | LPAREN expr RPAREN

      arg_list : expr (COMMA expr)*
    """

    def __init__(self, lexer: Lexer):
        self.lexer = lexer
        self.current_token: Token = lexer.get_next_token()

    def error(self, msg: str):
        raise ParserError(msg + f" (at position {self.current_token.pos})")

    def eat(self, token_type: str):
        if self.current_token.type == token_type:
            self.current_token = self.lexer.get_next_token()
        else:
            self.error(f"Expected token {token_type}, got {self.current_token.type}")

    def parse(self) -> AST:
        node = self.statement()
        if self.current_token.type != TokenType.EOF:
            self.error("Unexpected extra input")
        return node

    def statement(self) -> AST:
        # Look ahead to detect assignment: IDENT ASSIGN ...
        if self.current_token.type == TokenType.IDENT:
            ident_token = self.current_token

            # manual one-token lookahead
            saved_pos = self.lexer.pos
            saved_char = self.lexer.current_char
            saved_token = self.current_token

            next_token = self.lexer.get_next_token()

            # restore lexer + token
            self.lexer.pos = saved_pos
            self.lexer.current_char = saved_char
            self.current_token = saved_token

            if next_token.type == TokenType.ASSIGN:
                var_name = ident_token.value
                self.eat(TokenType.IDENT)
                self.eat(TokenType.ASSIGN)
                expr = self.expr()
                return Assign(var_name, expr)

        return self.expr()

    def expr(self) -> AST:
        node = self.term()
        while self.current_token.type in (TokenType.PLUS, TokenType.MINUS):
            op = self.current_token
            if op.type == TokenType.PLUS:
                self.eat(TokenType.PLUS)
            else:
                self.eat(TokenType.MINUS)
            node = BinaryOp(left=node, op=op, right=self.term())
        return node

    def term(self) -> AST:
        node = self.factor()
        while self.current_token.type in (TokenType.STAR, TokenType.SLASH):
            op = self.current_token
            if op.type == TokenType.STAR:
                self.eat(TokenType.STAR)
            else:
                self.eat(TokenType.SLASH)
            node = BinaryOp(left=node, op=op, right=self.factor())
        return node

    def factor(self) -> AST:
        token = self.current_token
        if token.type in (TokenType.PLUS, TokenType.MINUS):
            # unary + / -
            if token.type == TokenType.PLUS:
                self.eat(TokenType.PLUS)
            else:
                self.eat(TokenType.MINUS)
            return UnaryOp(op=token, expr=self.factor())
        return self.primary()

    def primary(self) -> AST:
        token = self.current_token

        if token.type == TokenType.NUMBER:
            self.eat(TokenType.NUMBER)
            return Number(token.value)

        if token.type == TokenType.IDENT:
            name = token.value
            self.eat(TokenType.IDENT)

            # function call vs plain variable
            if self.current_token.type == TokenType.LPAREN:
                self.eat(TokenType.LPAREN)
                args: List[AST] = []
                if self.current_token.type != TokenType.RPAREN:
                    args.append(self.expr())
                    while self.current_token.type == TokenType.COMMA:
                        self.eat(TokenType.COMMA)
                        args.append(self.expr())
                self.eat(TokenType.RPAREN)
                return FuncCall(name=name, args=args)
            else:
                return Var(name=name)

        if token.type == TokenType.LPAREN:
            self.eat(TokenType.LPAREN)
            node = self.expr()
            if self.current_token.type != TokenType.RPAREN:
                self.error("Expected ')'")
            self.eat(TokenType.RPAREN)
            return node

        self.error(f"Unexpected token {token.type}")


# =========================
# Evaluator
# =========================

class EvaluationError(Exception):
    """Errors raised while evaluating the AST."""
    pass


class Evaluator:
    """Walks the AST and evaluates it using a variable environment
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


# =========================
# Public API + REPL
# =========================

def evaluate_expression(text: str, evaluator: Evaluator) -> Any:
    """Convenience helper: lex -> parse -> evaluate a single expression.
    Reuses the given Evaluator to preserve variable bindings.
    """
    lexer = Lexer(text)
    parser = Parser(lexer)
    ast = parser.parse()
    return evaluator.eval(ast)


def repl():
    print("Simple Expression Engine")
    print("Type 'quit' or 'exit' to leave.\n")

    evaluator = Evaluator()

    while True:
        try:
            line = input("> ").strip()
        except EOFError:
            break

        if not line:
            continue

        if line.lower() in ("quit", "exit"):
            break

        try:
            result = evaluate_expression(line, evaluator)
            print(result)
        except (LexerError, ParserError, EvaluationError) as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    repl()