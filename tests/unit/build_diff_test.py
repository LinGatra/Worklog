import pytest

from app.services.build_diff import build_diff


@pytest.mark.parametrize(
    ('old', 'new', 'fields', 'expected'),
    [
        ({'a': 1}, {'a': 1}, None, {}),
        ({'a': 1}, {'a': 2}, None, {'a': {'old': 1, 'new': 2}}),
        ({'a': 1, 'b': 1}, {'a': 2, 'b': 2}, {'a'}, {'a': {'old': 1, 'new': 2}}),
        ({'a': 1}, {'a': 1}, {'a'}, {}),
        ({'a': None}, {'a': 'x'}, None, {'a': {'old': None, 'new': 'x'}}),
        ({'a': 'x'}, {'a': None}, None, {'a': {'old': 'x', 'new': None}}),
    ],
    ids=[
        'no changes',
        'one field',
        'fields filter',
        'fields unchanged',
        'None to value',
        'value to None',
    ],
)
def test_build_diff(old, new, fields, expected):
    assert build_diff(old, new, fields) == expected
