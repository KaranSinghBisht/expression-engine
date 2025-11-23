from evaluator import Evaluator, evaluate_expression


def run(expr: str, env=None):
    ev = env or Evaluator()
    result = evaluate_expression(expr, ev)
    return result, ev


def main():
    ev = Evaluator()

    tests = [
        ("1+2*3", 7),
        ("(1+2)*3", 9),
        ("-5 + 3", -2),
        ("x = 5", 5),
        ("2*x + 3", 13),
        ("abs(-4) + max(1,7,3)", 11),
    ]

    for expr, expected in tests:
        value = evaluate_expression(expr, ev)
        assert value == expected, f"{expr}: expected {expected}, got {value}"
        print(f"[OK] {expr} = {value}")

    print("All tests passed.")


if __name__ == "__main__":
    main()
