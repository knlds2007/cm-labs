"""Тесты разбора параметров командной строки."""

import unittest

from main import format_params, parse_args, vfs_name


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

    def test_vfs_name(self):
        """Имя VFS — последний каталог пути или default."""
        self.assertEqual(vfs_name("data/my_vfs/"), "my_vfs")
        self.assertEqual(vfs_name(None), "default")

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
