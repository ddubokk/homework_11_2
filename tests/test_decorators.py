from pathlib import Path
from typing import Any

import pytest

from src.decorators import log


def test_log_console_success(capsys: pytest.CaptureFixture[str]) -> None:
    """Проверяет вывод успешного лога в консоль при отсутствии filename."""

    @log()
    def add(x: int, y: int) -> int:
        return x + y

    result = add(1, 2)
    captured = capsys.readouterr()

    assert result == 3
    assert captured.out.strip() == "add ok"


def test_log_console_error(capsys: pytest.CaptureFixture[str]) -> None:
    """Проверяет вывод лога об ошибке и аргументах в консоль при исключении."""

    @log()
    def divide(x: int, y: int) -> float:
        return x / y

    with pytest.raises(ZeroDivisionError):
        divide(10, 0)

    captured = capsys.readouterr()
    assert captured.out.strip() == "divide error: ZeroDivisionError. Inputs: (10, 0), {}"


def test_log_file_success(tmp_path: Path) -> None:
    """Проверяет запись успешного лога в указанный файл."""
    log_file = tmp_path / "test_log.txt"

    @log(filename=str(log_file))
    def multiply(a: int, b: int = 2) -> int:
        return a * b

    result = multiply(3, b=4)

    assert result == 12
    assert log_file.exists()
    assert log_file.read_text(encoding="utf-8").strip() == "multiply ok"


def test_log_file_error_with_kwargs(tmp_path: Path) -> None:
    """Проверяет запись ошибки с args и kwargs в файл и дозапись строк."""
    log_file = tmp_path / "error_log.txt"

    @log(filename=str(log_file))
    def check_positive(value: int, *, multiplier: int = 1) -> int:
        if value < 0:
            raise ValueError("Отрицательное значение")
        return value * multiplier

    check_positive(5, multiplier=2)

    with pytest.raises(ValueError):
        check_positive(-1, multiplier=3)

    lines = log_file.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 2
    assert lines[0] == "check_positive ok"
    assert lines[1] == "check_positive error: ValueError. Inputs: (-1,), {'multiplier': 3}"


def test_log_preserves_metadata() -> None:
    """Проверяет, что декоратор сохраняет имя и документацию исходной функции."""

    @log()
    def sample_func(data: Any) -> Any:
        """Тестовая документация."""
        return data

    assert sample_func.__name__ == "sample_func"
    assert sample_func.__doc__ == "Тестовая документация."
