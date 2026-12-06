"""Доменные исключения.

Сервисы и репозитории бросают их вместо ошибок SQLAlchemy/HTTP;
в HTTP-ответы их переводят обработчики из `http_exception_handling`.
"""


class ForeignKeyViolation(Exception):
    """Ссылка на несуществующую запись (SQLSTATE 23503). HTTP 400."""


class UniqueConstraintViolation(Exception):
    """Запись с такими уникальными значениями уже существует (SQLSTATE 23505). HTTP 409."""


class NotFound(Exception):
    """Объект не найден или помечен удалённым. HTTP 404."""


class NotNullViolation(Exception):
    """Обязательное поле записано как NULL (SQLSTATE 23502). HTTP 422."""


class CheckConstraintViolation(Exception):
    """Нарушено ограничение CHECK в БД (SQLSTATE 23514). HTTP 400."""


class DomainValidationException(Exception):
    """Данные не прошли доменную проверку (например, недопустимые символы в названии). HTTP 422."""
