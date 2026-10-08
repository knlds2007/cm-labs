"""Точка входа: запуск эмулятора командной оболочки."""

from gui import EmulatorWindow
from shell import Shell

DEFAULT_VFS_NAME = "default"


def main():
    """Создать оболочку и открыть окно эмулятора."""
    window = EmulatorWindow(Shell(), DEFAULT_VFS_NAME)
    window.run()


if __name__ == "__main__":
    main()
