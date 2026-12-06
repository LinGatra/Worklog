"""Вычисление разницы между двумя состояниями объекта для журнала аудита."""

from collections.abc import Iterable


def build_diff(old: dict, new: dict, fields: Iterable[str] | None = None) -> dict:
    """Возвращает изменившиеся поля в виде `{поле: {'old': ..., 'new': ...}}`.

    `None` вместо словаря считается пустым словарём; отсутствующее поле — значением `None`.

    Args:
        old: состояние до изменения (`None` при создании).
        new: состояние после изменения (`None` при удалении).
        fields: какие поля сравнивать; по умолчанию — все ключи из `old` и `new`.

    Пример:
        >>> build_diff({'price': 650}, {'price': 700})
        {'price': {'old': 650, 'new': 700}}
    """
    old = old or {}
    new = new or {}
    keys = fields if fields is not None else old.keys() | new.keys()
    return {k: {'old': old.get(k), 'new': new.get(k)} for k in keys if old.get(k) != new.get(k)}
