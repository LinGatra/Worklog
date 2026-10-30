from collections.abc import Iterable


def build_diff(old: dict, new: dict, fields: Iterable[str] | None = None) -> dict:
    old = old or {}
    new = new or {}
    keys = fields if fields is not None else old.keys() | new.keys()
    return {k: {'old': old.get(k), 'new': new.get(k)} for k in keys if old.get(k) != new.get(k)}
