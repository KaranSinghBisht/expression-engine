from lexer import LexerError
from parser import ParserError
from evaluator import Evaluator, evaluate_expression, EvaluationError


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
    # If you want, you can also drop some quick smoke tests here
    repl()
