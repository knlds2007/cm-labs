"""Виртуальная файловая система (VFS), хранящаяся в памяти.

Источник VFS — каталог на диске. При загрузке он один раз читается
целиком, дальше все операции идут только с данными в памяти; файлы
на диске не изменяются.
"""

import hashlib
import os

DEFAULT_NAME = "default"


class VFSError(Exception):
    """Ошибка загрузки VFS."""


class VFSFile:
    """Файл VFS: имя и содержимое в байтах."""

    def __init__(self, name, data):
        """Создать файл с именем name и содержимым data."""
        self.name = name
        self.data = data


class VFSDir:
    """Каталог VFS: имя и словарь вложенных файлов и каталогов."""

    def __init__(self, name):
        """Создать пустой каталог с именем name."""
        self.name = name
        self.children = {}


class VFS:
    """Виртуальная файловая система: имя и корневой каталог."""

    def __init__(self, name, root):
        """Создать VFS с именем name и корневым каталогом root."""
        self.name = name
        self.root = root

    def sha256(self):
        """Вычислить SHA-256 данных VFS.

        В хеш входят пути всех файлов и каталогов и содержимое файлов,
        обход идёт в алфавитном порядке. Поэтому одинаковые VFS дают
        одинаковый хеш, а любое изменение имени или содержимого
        меняет его.
        """
        digest = hashlib.sha256()
        for path, node in walk(self.root, ""):
            digest.update(path.encode("utf-8") + b"\0")
            if isinstance(node, VFSFile):
                digest.update(node.data)
        return digest.hexdigest()


def walk(directory, prefix):
    """Обойти каталог рекурсивно, выдавая пары (путь, узел)."""
    for name in sorted(directory.children):
        node = directory.children[name]
        path = f"{prefix}/{name}"
        yield path, node
        if isinstance(node, VFSDir):
            yield from walk(node, path)


def default_vfs():
    """Создать пустую VFS по умолчанию."""
    return VFS(DEFAULT_NAME, VFSDir(""))


def load_vfs(path):
    """Загрузить VFS из каталога path на диске в память.

    Имя VFS — имя этого каталога. Если путь не существует или это не
    каталог, выбрасывает VFSError.
    """
    if not os.path.exists(path):
        raise VFSError(f"VFS не найдена: {path}")
    if not os.path.isdir(path):
        raise VFSError(f"неверный формат VFS: {path} не является каталогом")
    name = os.path.basename(os.path.normpath(os.path.abspath(path)))
    try:
        root = load_dir(path, "")
    except OSError as error:
        raise VFSError(f"ошибка чтения VFS: {error}") from error
    return VFS(name, root)


def load_dir(path, name):
    """Прочитать каталог path с диска рекурсивно в объект VFSDir."""
    directory = VFSDir(name)
    with os.scandir(path) as entries:
        for entry in entries:
            if entry.is_dir(follow_symlinks=False):
                node = load_dir(entry.path, entry.name)
            elif entry.is_file(follow_symlinks=False):
                with open(entry.path, "rb") as file:
                    node = VFSFile(entry.name, file.read())
            else:
                continue
            directory.children[entry.name] = node
    return directory
