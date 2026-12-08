"""CLI-утилита на базе argparse для выполнения вычислений (Ср. 8)."""

import argparse
import sys
from typing import Optional

from calculator import Calculator


def build_parser() -> argparse.ArgumentParser:
    """Создаёт и настраивает парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="cli_tool",
        description="Консольный калькулятор на базе argparse",
    )
    parser.add_argument(
        "operation",
        choices=["add", "sub", "mul", "div", "pow"],
        help="Арифметическая операция: add, sub, mul, div, pow",
    )
    parser.add_argument("a", type=float, help="Первый операнд")
    parser.add_argument("b", type=float, help="Второй операнд")
    parser.add_argument(
        "-p",
        "--precision",
        type=int,
        default=2,
        help="Количество знаков после запятой (по умолчанию 2)",
    )
    return parser


def run_cli(argv: Optional[list[str]] = None) -> int:
    """Разбирает аргументы CLI, выполняет операцию и возвращает код выхода."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.precision < 0:
        print("Ошибка: точность не может быть отрицательной", file=sys.stderr)
        return 1

    calc = Calculator()
    operations = {
        "add": calc.add,
        "sub": calc.subtract,
        "mul": calc.multiply,
        "div": calc.divide,
        "pow": calc.power,
    }

    try:
        raw_result = operations[args.operation](args.a, args.b)
    except ZeroDivisionError as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1

    formatted = f"{raw_result:.{args.precision}f}"
    print(f"Результат: {formatted}")
    return 0


if __name__ == "__main__":
    sys.exit(run_cli())