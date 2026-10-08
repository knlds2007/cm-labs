"""Тесты чтения стартового скрипта."""

import os
import tempfile
import unittest

from startup_script import ScriptError, is_command, load_script


class LoadScriptTest(unittest.TestCase):
    """Проверки функций load_script и is_command."""

    def test_skips_comments_and_blank_lines(self):
        """Из скрипта остаются только строки с командами."""
        text = "# заголовок\n\nls -l\n   # отступ\ncd /  # в корень\n"
        with tempfile.NamedTemporaryFile(
            "w", suffix=".txt", delete=False, encoding="utf-8",
        ) as file:
            file.write(text)
        try:
            self.assertEqual(load_script(file.name),
                             ["ls -l", "cd /  # в корень"])
        finally:
            os.remove(file.name)

    def test_missing_file(self):
        """Несуществующий файл — ScriptError."""
        with self.assertRaises(ScriptError):
            load_script("/nonexistent/script.txt")

    def test_is_command(self):
        """Пустые строки и комментарии не считаются командами."""
        self.assertTrue(is_command("ls"))
        self.assertFalse(is_command("   "))
        self.assertFalse(is_command("  # комментарий"))


if __name__ == "__main__":
    unittest.main()
