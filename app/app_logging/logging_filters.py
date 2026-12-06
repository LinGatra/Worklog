"""Фильтры для логгеров."""

import logging

from app.app_logging.context import request_id_var


class RequestIdFilter(logging.Filter):
    """Добавляет в запись лога `request_id` текущего HTTP-запроса (или `-` вне запроса)."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = request_id_var.get()
        return True


class SuppressAsgiExceptionFilter(logging.Filter):
    """Скрывает сообщение uvicorn `Exception in ASGI application`.

    Необработанные исключения уже логирует `LoggingMiddleware` (с request_id),
    поэтому дубль от uvicorn не нужен.
    """

    def filter(self, record):
        return record.getMessage() != 'Exception in ASGI application\n'
