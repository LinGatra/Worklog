"""Контекстные переменные для логирования."""

from contextvars import ContextVar

# id текущего запроса; выставляется RequestIdMiddleware, читается RequestIdFilter
request_id_var: ContextVar[str] = ContextVar('request_id', default='-')
