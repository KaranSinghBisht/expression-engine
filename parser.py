from typing import List

from lexer import Lexer, Token, TokenType
from ast_nodes import (
    AST,
    Number,
    Var,
    Assign,
    BinaryOp,
    UnaryOp,
    FuncCall,
)


class ParserError(Exception):
    """Errors raised while parsing (building the AST)."""
    pass


class Parser:
    """
    Recursive-descent parser.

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
