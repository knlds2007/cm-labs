"""Evaluate configuration constants and emit the document as YAML."""

from __future__ import annotations

from typing import TypeAlias

import pyparsing as pp
import yaml

from syntax import (
    Arithmetic,
    Array,
    Binding,
    Concat,
    Dictionary,
    Document,
    Node,
    Symbol,
    parse,
)

Value: TypeAlias = int | list["Value"] | dict[str, "Value"]


class ConfigurationError(ValueError):
    """Report a syntax or evaluation error in a configuration."""


def _located_error(
    source: str, offset: int, reason: str
) -> ConfigurationError:
    """Attach the one-based line and column to an error message."""
    line = pp.lineno(offset, source)
    column = pp.col(offset, source)
    return ConfigurationError(f"строка {line}, столбец {column}: {reason}")


class _Evaluator:
    """Evaluate syntax nodes using previously declared constants."""

    def __init__(self, source: str) -> None:
        """Create a fresh constant table for the source document."""
        self.source = source
        self.constants: dict[str, Value] = {}

    def _error(self, token: Symbol, reason: str) -> ConfigurationError:
        """Return a diagnostic at the given token."""
        return _located_error(self.source, token.offset, reason)

    def _bind(self, entry: Binding, target: dict[str, Value]) -> None:
        """Evaluate a binding and reject duplicate names."""
        name = entry.name.text
        if name in target:
            raise self._error(entry.name, f"повторное имя {name!r}")
        target[name] = self.evaluate(entry.value)

    def _dictionary(self, node: Dictionary) -> dict[str, Value]:
        """Evaluate entries in the dictionary's own scope."""
        result: dict[str, Value] = {}
        for entry in node.entries:
            self._bind(entry, result)
        return result

    def _arithmetic(self, node: Arithmetic) -> int:
        """Evaluate integer additions and subtractions left to right."""
        result = self.evaluate(node.first)
        for operator, operand in node.operations:
            right = self.evaluate(operand)
            if not isinstance(result, int) or not isinstance(right, int):
                reason = f"операция {operator.text!r} требует чисел"
                raise self._error(operator, reason)
            if operator.text == "+":
                result += right
            else:
                result -= right
        return result

    def _concat(self, node: Concat) -> list[Value]:
        """Join arrays in argument order into a new list."""
        result: list[Value] = []
        for argument in node.arguments:
            array = self.evaluate(argument)
            if not isinstance(array, list):
                raise self._error(node.function, "concat() требует массивы")
            result.extend(array)
        return result

    def evaluate(self, node: Node) -> Value:
        """Turn an expression node into a YAML-compatible value."""
        match node:
            case int():
                return node
            case Symbol(text=name):
                try:
                    return self.constants[name]
                except KeyError:
                    reason = f"неизвестная константа {name!r}"
                    raise self._error(node, reason) from None
            case Array(items=items):
                return [self.evaluate(item) for item in items]
            case Dictionary():
                return self._dictionary(node)
            case Arithmetic():
                return self._arithmetic(node)
            case Concat():
                return self._concat(node)

    def document(self, document: Document) -> Value:
        """Evaluate declarations in order, then the root value."""
        for declaration in document.declarations:
            self._bind(declaration, self.constants)
        return self.evaluate(document.value)


def translate(source: str) -> str:
    """Translate a complete configuration into a YAML document."""
    try:
        value = _Evaluator(source).document(parse(source))
        return yaml.safe_dump(value, allow_unicode=True, sort_keys=False)
    except pp.ParseBaseException as error:
        reason = f"синтаксическая ошибка: {error.msg}"
        raise _located_error(source, error.loc, reason) from None
    except RecursionError:
        raise ConfigurationError("слишком глубокая вложенность") from None
