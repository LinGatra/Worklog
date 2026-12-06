"""Перевод ошибок целостности БД в доменные исключения."""

from sqlalchemy.exc import IntegrityError

from app.exception_handling.domain_exceptions import (
    CheckConstraintViolation,
    ForeignKeyViolation,
    NotNullViolation,
    UniqueConstraintViolation,
)


def map_integrity_error(e: IntegrityError) -> Exception:
    """Переводит `IntegrityError` от PostgreSQL в доменное исключение по коду SQLSTATE.

    Неизвестный код возвращается как исходное исключение (приведёт к ответу 500).

    Returns:
        Исключение, которое вызывающий код должен бросить (`raise ... from e`).
    """
    sqlstate = getattr(e.orig, 'sqlstate', None)
    match sqlstate:
        case '23514':  # check_violation
            return CheckConstraintViolation()
        case '23502':  # not_null_violation
            return NotNullViolation()
        case '23505':  # unique_violation
            return UniqueConstraintViolation()
        case '23503':  # foreign_key_violation
            return ForeignKeyViolation()
        case _:
            return e
