"""Проверка и нормализация названий (клиентов и услуг), генерация alias.

Правила задаются через категории Unicode. Подход может быть пересмотрен.
"""

import unicodedata
from dataclasses import dataclass
from enum import StrEnum

from app.exception_handling.domain_exceptions import DomainValidationException

# Категории, которые всегда вырезаются: управляющие (Cc), форматирующие (Cf),
# суррогаты (Cs), символы частного использования (Co)
blacklist = {'Cc', 'Cf', 'Cs', 'Co'}


@dataclass(frozen=True)
class FieldPolicy:
    """Правила для одного поля: разрешённые категории Unicode и длина.

    `min_length`/`max_length` сейчас не проверяются в этом модуле:
    длину ограничивают типы в `app/schemas/domain_types.py`.
    """

    letters: set[str]
    punctuation: set[str]
    digits: set[str]
    separators: set[str]
    symbols: set[str]
    min_length: int
    max_length: int


allowed_unicode_categories = {
    'letters': {'Lu', 'Ll'},
    'numbers': {'Nd', 'No'},
    'punctuation': {'Pc', 'Pd', 'Ps', 'Pe', 'Pi', 'Pf', 'Po'},
    'symbols': {'Sm', 'Sc', 'Sk', 'So'},
    'separators': {'Zs'},
}

en_lower = 'abcdefghijklmnopqrstuvwxyz'

digits = set('0123456789')

# В alias остаются только латиница в нижнем регистре и цифры
allowed_alias_symbols = set(en_lower) | digits


class _FIELDS(StrEnum):
    """Поля, для которых заданы правила."""

    CLIENT_NAME = 'client_name'
    OFFERING_NAME = 'offering_name'


CLIENT_NAME_POLICY = FieldPolicy(
    letters=allowed_unicode_categories['letters'],
    punctuation=allowed_unicode_categories['punctuation'],
    digits=allowed_unicode_categories['numbers'],
    separators=allowed_unicode_categories['separators'],
    symbols=allowed_unicode_categories['symbols'],
    min_length=1,
    max_length=100,
)

OFFERING_NAME_POLICY = FieldPolicy(
    letters=allowed_unicode_categories['letters'],
    punctuation=allowed_unicode_categories['punctuation'],
    digits=allowed_unicode_categories['numbers'],
    separators=allowed_unicode_categories['separators'],
    symbols=allowed_unicode_categories['symbols'],
    min_length=1,
    max_length=100,
)

_POLICIES = {
    _FIELDS.CLIENT_NAME: CLIENT_NAME_POLICY,
    _FIELDS.OFFERING_NAME: OFFERING_NAME_POLICY,
}

# Для каждого поля — объединённое множество разрешённых категорий
_COMPILED = {
    field_name: policy.letters
    | policy.punctuation
    | policy.digits
    | policy.separators
    | policy.symbols
    for field_name, policy in _POLICIES.items()
}

# упрощённая версия 'ISO 9'
_CYR_TO_LAT = str.maketrans(
    {
        'а': 'a',
        'б': 'b',
        'в': 'v',
        'г': 'g',
        'д': 'd',
        'е': 'e',
        'ё': 'e',
        'ж': 'zh',
        'з': 'z',
        'и': 'i',
        'й': 'y',
        'к': 'k',
        'л': 'l',
        'м': 'm',
        'н': 'n',
        'о': 'o',
        'п': 'p',
        'р': 'r',
        'с': 's',
        'т': 't',
        'у': 'u',
        'ф': 'f',
        'х': 'h',
        'ц': 'c',
        'ч': 'ch',
        'ш': 'sh',
        'щ': 'sch',
        'ъ': '',
        'ы': 'y',
        'ь': '',
        'э': 'e',
        'ю': 'yu',
        'я': 'ya',
    }
)


def sanitize(str_in: str) -> str:
    """Удаляет запрещённые символы и схлопывает пробельные символы в один пробел.

    Пробелы по краям обрезаются.

    Raises:
        TypeError: передана не строка или пустая строка.
        DomainValidationException: после очистки ничего не осталось.
    """
    if not isinstance(str_in, str):
        raise TypeError
    if not str_in:
        raise TypeError

    # Убирает символы запрещённых категорий Unicode и схлопывает пробельные символы в один пробел
    data = ' '.join(
        ''.join(char for char in word if unicodedata.category(char) not in blacklist)
        for word in str_in.split()
    )

    if not data:
        raise DomainValidationException
    return data


def normalize_for_ui(str_in: str, field_name: _FIELDS) -> str:
    """Готовит название к сохранению и показу: `sanitize` + NFC + проверка символов.

    Например, `'  ООО   «Ромашка» '` → `'ООО «Ромашка»'`.

    Raises:
        TypeError: аргументы не строки.
        ValueError: пустая строка или пустое имя поля.
        KeyError: для поля не заданы правила.
        DomainValidationException: строка пуста после очистки или содержит
            символ недопустимой категории.
    """
    if not (isinstance(str_in, str) and isinstance(field_name, str)):
        raise TypeError
    if not (str_in and field_name):
        raise ValueError
    if field_name not in _POLICIES:
        raise KeyError

    sanitized_string = sanitize(str_in=str_in)
    allowed = _COMPILED[field_name]
    data = unicodedata.normalize('NFC', sanitized_string)

    if not data:
        raise DomainValidationException
    for char in data:
        if unicodedata.category(char) not in allowed:
            raise DomainValidationException
    return data


def make_alias(str_in: str, field_name: _FIELDS) -> str:
    """Строит упрощённое имя для поиска: только `a-z` и `0-9`.

    Название нормализуется, приводится к нижнему регистру, кириллица
    транслитерируется, диакритика отбрасывается, остальные символы удаляются.
    Например, `'ООО «Ромашка»'` → `'oooromashka'`.

    Raises:
        TypeError: аргументы не строки или пустые.
        KeyError: для поля не заданы правила.
        DomainValidationException: название не прошло проверку или
            в alias не осталось ни одного символа.
    """
    if not (isinstance(str_in, str) and isinstance(field_name, str)):
        raise TypeError
    if not (str_in and field_name):
        raise TypeError
    if field_name not in _POLICIES:
        raise KeyError

    data = normalize_for_ui(str_in=str_in, field_name=field_name)
    data = data.casefold().translate(_CYR_TO_LAT)
    data = unicodedata.normalize('NFKD', data)

    alias = ''.join(char for char in data if char in allowed_alias_symbols)
    if not alias:
        raise DomainValidationException
    return alias


if __name__ == '__main__':
    print(sorted(_COMPILED.items()))
    print('=' * 50)
    print(allowed_alias_symbols)
