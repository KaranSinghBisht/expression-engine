# Expression Engine

A small expression evaluation engine written in Python.

The engine implements a hand-written **lexer**, **recursive-descent parser**, and **AST-based interpreter**.  
It’s designed to be simple, safe (no `eval`/`exec`), and easy to extend with new operators and functions.

---

## Features

- Integer and floating-point literals
- Arithmetic operators with correct precedence:
  - `+`, `-`, `*`, `/`
- Parentheses: `( 1 + 2 ) * 3`
- Unary plus/minus: `-5 + 3`
- Variables and assignment:
  - `x = 5`
  - `2 * x + 3`
- Built-in pure functions:
  - `abs(x)`, `max(a, b, ...)`, `min(a, b, ...)`
- Clear error reporting:
  - Lexing errors (invalid characters / malformed numbers)
  - Parsing errors (unexpected tokens, unbalanced parentheses)
  - Evaluation errors (undefined variables, division by zero, bad function calls)

Everything is evaluated through an explicit AST, which is the same pattern used in many
interpreters, static analyzers, and symbolic execution engines.

---

## Project structure

```text
.
├── lexer.py        # Tokenization
├── ast_nodes.py    # AST node definitions
├── parser.py       # Recursive-descent parser
├── evaluator.py    # AST evaluator & public evaluate_expression()
├── main.py         # CLI / REPL entry point
└── README.md
```

## Usage

### Requirements
- Python 3.9+ (no external dependencies)

### Running the REPL
```bash
python main.py
```

Example session:
```
Simple Expression Engine
Type 'quit' or 'exit' to leave.

> 1+2*3
7
> (1+2)*3
9
> x = 5
5
> 2*x + 3
13
> abs(-4) + max(1, 7, 3)
11
> 1 / 0
Error: Division by zero
> quit
```

## Design Overview

1. **Lexing (`lexer.py`)**
   - Converts raw input text into tokens such as `NUMBER`, `IDENT`, `PLUS`, `MINUS`, `LPAREN`, etc.
   - Tracks positions for clearer error messages.
   - Invalid characters or malformed number literals raise `LexerError`.

2. **AST (`ast_nodes.py`)**
   - Expressions are represented by node types: `Number`, `Var`, `Assign`, `BinaryOp`, `UnaryOp`, `FuncCall`.
   - Easy to extend the language or add analysis passes later (e.g., constant folding, symbolic execution, static checks).

3. **Parsing (`parser.py`)**
   - Recursive-descent parser implementing the simplified grammar:
     ```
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
     ```
   - Syntax errors raise `ParserError` with the approximate position.

4. **Evaluation (`evaluator.py`)**
   - Walks the AST using:
     - a variable environment (`self.env`) for assignments
     - a dictionary of allowed built-in functions (`self.functions`)
   - Arithmetic errors (e.g., division by zero) and undefined variables raise `EvaluationError`.
   - The helper `evaluate_expression(text, evaluator)` runs the pipeline: text → tokens → AST → value.

5. **Entry point (`main.py`)**
   - Simple REPL that keeps variable state across commands and prints results or friendly errors.

## Possible Extensions

Some natural extensions (and where they would plug in):
- More operators (`^`, `%`, comparisons `<`, `>`, `==`): extend `TokenType`, `Lexer`, grammar rules in `Parser`, and cases in `Evaluator.eval`.
- Booleans and logical operators (`and`, `or`, `not`): add boolean literals and corresponding evaluation semantics.
- Static checks or symbolic evaluation: add additional visitors on the AST (e.g., to collect variable usage, compute constraints, or model control flow for smart contract analysis).
