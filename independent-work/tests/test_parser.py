"""Тесты разбора командной строки."""

import unittest

from command_parser import ParseError, parse_line


class ParseLineTest(unittest.TestCase):
    """Проверки функции parse_line."""

    def test_simple_words(self):
        """Слова разделяются пробелами, лишние пробелы игнорируются."""
        self.assertEqual(parse_line("  ls   -l  /home "),
                         ["ls", "-l", "/home"])

    def test_empty_line(self):
        """Пустая строка даёт пустой список."""
        self.assertEqual(parse_line("   "), [])

    def test_double_quotes(self):
        """Текст в двойных кавычках — одно слово."""
        self.assertEqual(parse_line('cd "my dir"'), ["cd", "my dir"])

    def test_single_quotes(self):
        """Текст в одинарных кавычках — одно слово."""
        self.assertEqual(parse_line("ls 'a b' c"), ["ls", "a b", "c"])

    def test_quotes_inside_other_quotes(self):
        """Кавычки другого типа внутри кавычек сохраняются."""
        self.assertEqual(parse_line("""ls "it's" '"x"'"""),
                         ["ls", "it's", '"x"'])

    def test_quotes_glued_to_word(self):
        """Кавычки посреди слова склеиваются с ним, как в bash."""
        self.assertEqual(parse_line('ls a"b c"d'), ["ls", "ab cd"])

    def test_empty_quotes(self):
        """Пустые кавычки дают пустой аргумент."""
        self.assertEqual(parse_line('ls ""'), ["ls", ""])

    def test_unclosed_quote(self):
        """Незакрытая кавычка — ошибка разбора."""
        with self.assertRaises(ParseError):
            parse_line('ls "abc')

    def test_comment(self):
        """Текст после # в начале слова отбрасывается."""
        self.assertEqual(parse_line("ls a  # комментарий"), ["ls", "a"])

    def test_comment_line(self):
        """Строка-комментарий даёт пустой список."""
        self.assertEqual(parse_line("# только комментарий"), [])

    def test_hash_inside_word_or_quotes(self):
        """# внутри слова или в кавычках не начинает комментарий."""
        self.assertEqual(parse_line('ls a#b "#c"'), ["ls", "a#b", "#c"])


if __name__ == "__main__":
    unittest.main()
