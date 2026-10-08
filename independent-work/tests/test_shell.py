"""Тесты выполнения команд оболочкой."""

import unittest

from shell import Shell
from vfs import VFS, VFSDir, VFSFile, default_vfs


class ShellTest(unittest.TestCase):
    """Проверки класса Shell."""

    def setUp(self):
        """Создать новую оболочку перед каждым тестом."""
        self.shell = Shell(default_vfs())

    def test_ls_stub(self):
        """Команда ls выводит своё имя и аргументы."""
        self.assertEqual(self.shell.execute('ls -l "my dir"'),
                         "команда: ls, аргументы: ['-l', 'my dir']")

    def test_cd_stub(self):
        """Команда cd выводит своё имя и аргументы."""
        self.assertEqual(self.shell.execute("cd /home"),
                         "команда: cd, аргументы: ['/home']")

    def test_empty_line(self):
        """Пустая строка ничего не выводит."""
        self.assertEqual(self.shell.execute(""), "")

    def test_unknown_command(self):
        """Неизвестная команда — сообщение об ошибке."""
        self.assertEqual(self.shell.execute("foo"),
                         "foo: команда не найдена")

    def test_parse_error(self):
        """Ошибка разбора выводится, оболочка продолжает работу."""
        self.assertEqual(self.shell.execute("ls 'abc"),
                         "ошибка разбора: незакрытая кавычка '")
        self.assertTrue(self.shell.running)

    def test_exit(self):
        """Команда exit останавливает оболочку."""
        self.shell.execute("exit")
        self.assertFalse(self.shell.running)

    def test_exit_with_args(self):
        """Команда exit с аргументами — ошибка, оболочка продолжает работу."""
        self.assertEqual(self.shell.execute("exit 1"),
                         "exit: команда не принимает аргументы")
        self.assertTrue(self.shell.running)

    def test_vfs_info(self):
        """Команда vfs-info выводит имя VFS и её SHA-256."""
        root = VFSDir("")
        root.children["a.txt"] = VFSFile("a.txt", b"hello")
        shell = Shell(VFS("demo", root))
        lines = shell.execute("vfs-info").splitlines()
        self.assertEqual(lines[0], "VFS: demo")
        self.assertEqual(lines[1], "SHA-256: " + shell.vfs.sha256())

    def test_vfs_info_with_args(self):
        """Команда vfs-info с аргументами — ошибка."""
        self.assertEqual(self.shell.execute("vfs-info x"),
                         "vfs-info: команда не принимает аргументы")


if __name__ == "__main__":
    unittest.main()
