from datetime import datetime


class ValidationError(Exception):
    pass


def validate_non_empty_string(value: str, field_name: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise ValidationError(f"Поле '{field_name}' не может быть пустым.")
    return cleaned


def validate_date(date_str: str) -> str:
    cleaned = date_str.strip()
    try:
        datetime.strptime(cleaned, "%Y-%m-%d")
        return cleaned
    except ValueError:
        raise ValidationError("Неверный формат даты. Используйте ГГГГ-ММ-ДД (например, 2026-12-06).")


def validate_positive_int(value: str, field_name: str) -> int:
    try:
        num = int(value)
        if num <= 0:
            raise ValidationError(f"Поле '{field_name}' должно быть больше 0.")
        return num
    except ValueError:
        raise ValidationError(f"Поле '{field_name}' должно быть целым числом.")


def validate_non_negative_float(value: str, field_name: str) -> float:
    try:
        num = float(value.replace(",", "."))
        if num < 0:
            raise ValidationError(f"Поле '{field_name}' не может быть отрицательным.")
        return num
    except ValueError:
        raise ValidationError(f"Поле '{field_name}' должно быть числом.")
