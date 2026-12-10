"""Check the grammar of the variant 2 configuration language."""

import unittest

import pyparsing as pp

from syntax import Arithmetic, Array, Concat, Dictionary, Symbol, parse


class SyntaxTest(unittest.TestCase):
    """Check accepted syntax and reject malformed input."""

    def test_comments_and_nested_values(self) -> None:
        """Ignore both comment forms and parse nested values."""
        source = """
            NB. Пример
            def Limits_1 := array(0007, #[ комментарий
            begin; NB. не открывает словарь ]# begin retries := 3; end)
            begin Config_2 := array(^{Limits_1}, begin end, array()); end
        """
        document = parse(source)
        (declaration,) = document.declarations
        self.assertEqual(declaration.name.text, "Limits_1")
        self.assertEqual(declaration.value.items[0], 7)
        nested = declaration.value.items[1]
        self.assertEqual(nested.entries[0].name.text, "retries")
        (item,) = document.value.entries
        self.assertEqual(item.name.text, "Config_2")
        reference, empty_dictionary, empty_array = item.value.items
        self.assertIsInstance(reference, Symbol)
        self.assertEqual(reference.text, "Limits_1")
        self.assertEqual(empty_dictionary, Dictionary(()))
        self.assertEqual(empty_array, Array(()))

    def test_infix_expression(self) -> None:
        """Preserve arithmetic order, grouping, and nested calls."""
        expression = parse("^{concat(array(1), concat(a, b), c)}").value
        self.assertIsInstance(expression, Concat)
        self.assertIsInstance(expression.arguments[1], Concat)
        calculation = parse("^{10 - (2 + 3) + 1}").value
        self.assertIsInstance(calculation, Arithmetic)
        first, second = calculation.operations
        self.assertEqual((first[0].text, second[0].text), ("-", "+"))
        self.assertIsInstance(first[1], Arithmetic)

    def test_keyword_as_name(self) -> None:
        """Accept keyword spellings where the grammar expects names."""
        document = parse("def begin := 1 begin end := ^{begin}; end")
        self.assertEqual(document.declarations[0].name.text, "begin")
        self.assertEqual(document.value.entries[0].name.text, "end")

    def test_invalid_syntax(self) -> None:
        """Reject invalid tokens, separators, and incomplete input."""
        for source in (
            "",
            "def _name := 1 2",
            "def name := 1; 2",
            "begin key := 1 end",
            "array(1 2)",
            "array(1,)",
            "array(1",
            "#[ unterminated",
            "^{1 * 2}",
            "^{concat(array())}",
            "-1",
            "1 2",
        ):
            with self.subTest(source=source):
                with self.assertRaises(pp.ParseBaseException):
                    parse(source)
