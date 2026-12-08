"""Модуль арифметического калькулятора с историей операций (Ср. 4)."""


class Calculator:
    """Калькулятор базовых операций с ведением журнала вычислений."""

    def __init__(self) -> None:
        self.history: list[str] = []

    def add(self, a: float, b: float) -> float:
        """Возвращает сумму двух чисел."""
        result = a + b
        self.history.append(f"{a} + {b} = {result}")
        return result

    def subtract(self, a: float, b: float) -> float:
        """Возвращает разность двух чисел."""
        result = a - b
        self.history.append(f"{a} - {b} = {result}")
        return result

    def multiply(self, a: float, b: float) -> float:
        """Возвращает произведение двух чисел."""
        result = a * b
        self.history.append(f"{a} * {b} = {result}")
        return result

    def divide(self, a: float, b: float) -> float:
        """Возвращает частное от деления a на b."""
        if b == 0:
            raise ZeroDivisionError("Деление на ноль невозможно")
        result = a / b
        self.history.append(f"{a} / {b} = {result}")
        return result

    def power(self, base: float, exponent: float) -> float:
        """Возвращает результат возведения base в степень exponent."""
        result = base ** exponent
        self.history.append(f"{base} ** {exponent} = {result}")
        return result

    def clear_history(self) -> None:
        """Очищает журнал выполненных операций."""
        self.history.clear()