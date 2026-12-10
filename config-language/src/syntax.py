"""Parse the variant 2 configuration language into a syntax tree."""

from __future__ import annotations

from dataclasses import dataclass

import pyparsing as pp


@dataclass(frozen=True)
class Symbol:
    """Store a name or operator and its offset in the source text."""

    text: str
    offset: int


@dataclass(frozen=True)
class Binding:
    """Associate a dictionary key or constant name with a value."""

    name: Symbol
    value: Node


@dataclass(frozen=True)
class Array:
    """Store array element expressions in source order."""

    items: tuple[Node, ...]


@dataclass(frozen=True)
class Dictionary:
    """Store dictionary entries in source order."""

    entries: tuple[Binding, ...]


@dataclass(frozen=True)
class Arithmetic:
    """Store a left-associative chain of additions and subtractions."""

    first: Node
    operations: tuple[tuple[Symbol, Node], ...]


@dataclass(frozen=True)
class Concat:
    """Store the function name and its array arguments."""

    function: Symbol
    arguments: tuple[Node, ...]


Node = int | Symbol | Array | Dictionary | Arithmetic | Concat


@dataclass(frozen=True)
class Document:
    """Store declarations followed by the value to emit."""

    declarations: tuple[Binding, ...]
    value: Node


def _symbol(_: str, offset: int, tokens: pp.ParseResults) -> Symbol:
    """Record the spelling and location of a token."""
    return Symbol(tokens[0], offset)


def _integer(source: str, offset: int, tokens: pp.ParseResults) -> int:
    """Convert a decimal token to an integer with a located error."""
    try:
        return int(tokens[0])
    except ValueError as error:
        raise pp.ParseFatalException(
            source, offset, "слишком длинное десятичное число"
        ) from error


def _arithmetic(tokens: pp.ParseResults) -> Node:
    """Build a chain for multiple operands and unwrap a single atom."""
    first, *tail = tokens
    if not tail:
        return first
    return Arithmetic(first, tuple(zip(tail[::2], tail[1::2])))


def _containers(
    name: pp.ParserElement, value: pp.ParserElement
) -> pp.ParserElement:
    """Build the array and dictionary productions."""
    array = (
        pp.Suppress(pp.Keyword("array"))
        + pp.Suppress("(")
        - pp.Optional(pp.DelimitedList(value))
        - pp.Suppress(")")
    ).set_parse_action(lambda tokens: Array(tuple(tokens)))
    entry = (
        name + pp.Suppress(":=") - value - pp.Suppress(";")
    ).set_parse_action(lambda tokens: Binding(*tokens))
    dictionary = (
        pp.Suppress(pp.Keyword("begin"))
        + pp.ZeroOrMore(entry)
        + pp.Suppress(pp.Keyword("end"))
    ).set_parse_action(lambda tokens: Dictionary(tuple(tokens)))
    return array | dictionary


def _expression(
    expression: pp.Forward, literal: pp.ParserElement, name: pp.ParserElement
) -> None:
    """Define infix expressions and the concat call."""
    function = pp.Keyword("concat").set_parse_action(_symbol)
    concat = (
        function
        + pp.Suppress("(")
        - pp.DelimitedList(expression, min=2)
        - pp.Suppress(")")
    ).set_parse_action(lambda tokens: Concat(tokens[0], tuple(tokens[1:])))
    group = pp.Suppress("(") - expression - pp.Suppress(")")
    atom = concat | literal | group | name
    operator = pp.one_of("+ -").set_parse_action(_symbol)
    expression <<= (atom + pp.ZeroOrMore(operator - atom)).set_parse_action(
        _arithmetic
    )


def _grammar() -> pp.ParserElement:
    """Assemble the grammar and ignore comments between tokens."""
    name = pp.Regex(r"[a-zA-Z][_a-zA-Z0-9]*").set_parse_action(_symbol)
    number = pp.Regex(r"\d+").set_parse_action(_integer)
    value = pp.Forward().set_name("значение")
    expression = pp.Forward().set_name("выражение")
    literal = number | _containers(name, value)
    _expression(expression, literal, name)
    value <<= literal | (pp.Suppress("^{") - expression - pp.Suppress("}"))
    declaration = (
        pp.Suppress(pp.Keyword("def")) - name - pp.Suppress(":=") - value
    ).set_parse_action(lambda tokens: Binding(*tokens))
    document = pp.ZeroOrMore(declaration) + value
    document.set_parse_action(
        lambda tokens: Document(tuple(tokens[:-1]), tokens[-1])
    )
    document.ignore(pp.Regex(r"NB\.[^\r\n]*"))
    document.ignore(pp.Regex(r"#\[(?s:.*?)\]#"))
    return document.parse_with_tabs()


GRAMMAR = _grammar()


def parse(source: str) -> Document:
    """Parse a complete configuration or raise a pyparsing error."""
    return GRAMMAR.parse_string(source, parse_all=True)[0]
