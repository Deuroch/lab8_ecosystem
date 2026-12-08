"""Модульные тесты калькулятора, написанные по методологии TDD (Ср. 4)."""

import pytest
from calculator import Calculator


def test_basic_arithmetic() -> None:
    """Проверяет сложение, вычитание, умножение, деление и степень."""
    calc = Calculator()
    assert calc.add(10, 5) == 15
    assert calc.subtract(10, 5) == 5
    assert calc.multiply(4, 2.5) == 10.0
    assert calc.divide(9, 2) == 4.5
    assert calc.power(2, 3) == 8


def test_division_by_zero() -> None:
    """Проверяет выброс ZeroDivisionError при делении на ноль."""
    calc = Calculator()
    with pytest.raises(ZeroDivisionError):
        calc.divide(10, 0)


def test_calculation_history() -> None:
    """Проверяет запись и очистку истории вычислений."""
    calc = Calculator()
    calc.add(2, 3)
    calc.multiply(4, 5)
    assert len(calc.history) == 2
    assert calc.history[0] == "2 + 3 = 5"
    assert calc.history[1] == "4 * 5 = 20"

    calc.clear_history()
    assert calc.history == []