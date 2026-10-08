"""Тесты виртуальной файловой системы."""

import os
import tempfile
import unittest

from vfs import VFSDir, VFSError, VFSFile, default_vfs, load_vfs


def make_tree(base, files):
    """Создать на диске файлы из словаря {относительный путь: текст}."""
    for rel_path, text in files.items():
        path = os.path.join(base, rel_path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as file:
            file.write(text)


class LoadVFSTest(unittest.TestCase):
    """Проверки загрузки VFS и вычисления хеша."""

    def setUp(self):
        """Создать временный каталог с тремя уровнями вложенности."""
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "my_vfs")
        make_tree(self.path, {
            "readme.txt": "hello",
            "docs/a/b/deep.txt": "deep",
        })

    def tearDown(self):
        """Удалить временный каталог."""
        self.tmp.cleanup()

    def test_tree_loaded_to_memory(self):
        """Структура каталогов и содержимое файлов загружены."""
        vfs = load_vfs(self.path)
        self.assertEqual(vfs.name, "my_vfs")
        readme = vfs.root.children["readme.txt"]
        self.assertIsInstance(readme, VFSFile)
        self.assertEqual(readme.data, b"hello")
        level_b = vfs.root.children["docs"].children["a"].children["b"]
        self.assertIsInstance(level_b, VFSDir)
        self.assertEqual(level_b.children["deep.txt"].data, b"deep")

    def test_disk_not_used_after_load(self):
        """После загрузки VFS не зависит от файлов на диске."""
        vfs = load_vfs(self.path)
        os.remove(os.path.join(self.path, "readme.txt"))
        self.assertEqual(vfs.root.children["readme.txt"].data, b"hello")

    def test_sha256_stable(self):
        """Повторная загрузка тех же данных даёт тот же хеш."""
        self.assertEqual(load_vfs(self.path).sha256(),
                         load_vfs(self.path).sha256())

    def test_sha256_changes_with_content(self):
        """Изменение содержимого файла меняет хеш."""
        before = load_vfs(self.path).sha256()
        make_tree(self.path, {"readme.txt": "changed"})
        self.assertNotEqual(load_vfs(self.path).sha256(), before)

    def test_missing_path(self):
        """Несуществующий путь — VFSError."""
        with self.assertRaisesRegex(VFSError, "не найдена"):
            load_vfs(os.path.join(self.tmp.name, "nope"))

    def test_file_instead_of_dir(self):
        """Файл вместо каталога — VFSError о неверном формате."""
        with self.assertRaisesRegex(VFSError, "неверный формат"):
            load_vfs(os.path.join(self.path, "readme.txt"))

    def test_default_vfs(self):
        """VFS по умолчанию пустая и называется default."""
        vfs = default_vfs()
        self.assertEqual(vfs.name, "default")
        self.assertEqual(vfs.root.children, {})


if __name__ == "__main__":
    unittest.main()
