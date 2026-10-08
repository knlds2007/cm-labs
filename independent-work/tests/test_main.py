"""Тесты разбора параметров командной строки."""

import unittest

from main import format_params, load_commands, open_vfs, parse_args


class ParamsTest(unittest.TestCase):
    """Проверки parse_args, vfs_name и format_params."""

    def test_no_params(self):
        """Без параметров оба значения не заданы."""
        args = parse_args([])
        self.assertIsNone(args.vfs)
        self.assertIsNone(args.script)

    def test_all_params(self):
        """Оба параметра разбираются."""
        args = parse_args(["--vfs", "data/my_vfs", "--script", "s.txt"])
        self.assertEqual(args.vfs, "data/my_vfs")
        self.assertEqual(args.script, "s.txt")

    def test_open_vfs_default(self):
        """Без пути создаётся VFS по умолчанию без ошибок."""
        errors = []
        self.assertEqual(open_vfs(None, errors).name, "default")
        self.assertEqual(errors, [])

    def test_open_vfs_error(self):
        """При ошибке загрузки — сообщение и VFS по умолчанию."""
        errors = []
        self.assertEqual(open_vfs("/nonexistent", errors).name, "default")
        self.assertEqual(errors, ["ошибка: VFS не найдена: /nonexistent"])

    def test_load_commands_error(self):
        """Ошибка чтения скрипта попадает в список ошибок."""
        errors = []
        self.assertEqual(load_commands("/nonexistent.txt", errors), [])
        self.assertEqual(len(errors), 1)

    def test_format_params(self):
        """Отладочный вывод содержит все параметры."""
        text = format_params(parse_args(["--vfs", "v"]))
        self.assertIn("--vfs    = v", text)
        self.assertIn("--script = (не задан)", text)

    def test_unknown_param(self):
        """Неизвестный параметр — завершение с ошибкой."""
        with self.assertRaises(SystemExit):
            parse_args(["--foo"])


if __name__ == "__main__":
    unittest.main()
