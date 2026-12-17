import pytest
from app.validators import (
    ValidationError,
    validate_non_empty_string,
    validate_date,
    validate_positive_int,
    validate_non_negative_float,
)


def test_non_empty_string_valid():
    assert validate_non_empty_string("  Жим лежа  ", "Название") == "Жим лежа"


def test_non_empty_string_empty():
    with pytest.raises(ValidationError):
        validate_non_empty_string("   ", "Название")


def test_date_valid():
    assert validate_date("2026-12-01") == "2026-12-01"


def test_date_invalid_format():
    with pytest.raises(ValidationError):
        validate_date("01.12.2026")


def test_positive_int_valid():
    assert validate_positive_int("10", "Повторения") == 10


def test_positive_int_zero():
    with pytest.raises(ValidationError):
        validate_positive_int("0", "Повторения")


def test_positive_int_negative():
    with pytest.raises(ValidationError):
        validate_positive_int("-5", "Повторения")


def test_positive_int_not_number():
    with pytest.raises(ValidationError):
        validate_positive_int("abc", "Повторения")


def test_non_negative_float_valid():
    assert validate_non_negative_float("12,5", "Вес") == 12.5


def test_non_negative_float_zero():
    assert validate_non_negative_float("0", "Вес") == 0.0


def test_non_negative_float_negative():
    with pytest.raises(ValidationError):
        validate_non_negative_float("-3.5", "Вес")
