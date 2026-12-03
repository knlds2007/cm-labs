"""Сопоставление версий с ограничениями из индекса Cargo."""

import re

from config import VERSION, valid_version

COMPARATOR = re.compile(r"(>=|<=|>|<|=|\^|~)?\s*(\S+)")
PART = re.compile(r"0|[1-9][0-9]*")
FULL_VERSION = 3


def precedence(version):
    """Вернуть ключ сортировки SemVer без метаданных сборки."""
    if not valid_version(version):
        raise ValueError(f"Неверная версия в индексе: {version}")
    match = VERSION.fullmatch(version)
    core = tuple(map(int, match["core"].split(".")))
    pre = tuple(
        (0, int(part)) if part.isdigit() else (1, part)
        for part in match["pre"].split(".")
    ) if match["pre"] else ()
    return core, not pre, pre


def parse_comparator(raw):
    """Разобрать оператор, числовой префикс и prerelease."""
    match = COMPARATOR.fullmatch(raw.strip())
    if not match:
        raise ValueError(f"Неверное ограничение Cargo: {raw!r}")
    operator, value = match.groups()
    if valid_version(value):
        return operator or "^", *precedence(value)
    return parse_partial_comparator(value, operator, raw)


def parse_partial_comparator(value, operator, raw):
    """Разобрать сокращённую версию или ограничение с маской."""
    parts = value.lower().split(".")
    if parts[-1] in {"*", "x"}:
        if operator not in {None, "="}:
            raise ValueError(f"Неверное ограничение Cargo: {raw!r}")
        parts.pop()
        operator = "="
    if len(parts) >= FULL_VERSION or not all(PART.fullmatch(x) for x in parts):
        raise ValueError(f"Неверное ограничение Cargo: {raw!r}")
    return operator or "^", tuple(map(int, parts)), True, ()


def next_excluded(core, operator):
    """Получить первую исключённую версию для caret или tilde."""
    if operator == "~":
        index = min(len(core), 2) - 1
    else:
        index = next((i for i, part in enumerate(core) if part), len(core) - 1)
    prefix = (*core[:index], core[index] + 1)
    return prefix + (0,) * (FULL_VERSION - len(prefix))


def comparator_matches(version, comparator):
    """Проверить отдельное ограничение версии."""
    operator, core, stable, pre = comparator
    current = (version[0][:len(core)], *version[1:])
    if len(core) < FULL_VERSION:
        current = (current[0], True, ())
    expected = (core, stable, pre)
    if operator == "=":
        return current == expected
    if operator == ">=":
        return current >= expected
    if operator == ">":
        return current > expected
    if operator == "<=":
        return current <= expected
    if operator == "<":
        return current < expected
    return current >= expected and version[0] < next_excluded(core, operator)


def requirement_matches(version, comparators):
    """Применить все компараторы и правило допуска prerelease."""
    if not version[1] and not any(
        core == version[0] and pre for _, core, _, pre in comparators
    ):
        return False
    return all(comparator_matches(version, part) for part in comparators)
