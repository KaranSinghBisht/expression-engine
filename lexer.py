from dataclasses import dataclass
from typing import Any, Optional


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
    """
    Converts an input string into a stream of tokens.
    """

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

    def number(self) -> Token:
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

    def ident(self) -> Token:
        """Parse identifiers (variable / function names)."""
        start_pos = self.pos
        ident_str = ""
        while self.current_char is not None and (
            self.current_char.isalnum() or self.current_char == "_"
        ):
            ident_str += self.current_char
            self.advance()
        return Token(TokenType.IDENT, ident_str, start_pos)

    def get_next_token(self) -> Token:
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
