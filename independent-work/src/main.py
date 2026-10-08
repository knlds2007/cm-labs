"""Точка входа: запуск эмулятора командной оболочки."""

import argparse
import os

from gui import EmulatorWindow
from shell import Shell
from startup_script import ScriptError, load_script

DEFAULT_VFS_NAME = "default"


def parse_args(argv=None):
    """Разобрать параметры командной строки эмулятора."""
    parser = argparse.ArgumentParser(
        description="Эмулятор командной оболочки с GUI",
    )
    parser.add_argument(
        "--vfs", metavar="ПУТЬ",
        help="путь к физическому расположению VFS",
    )
    parser.add_argument(
        "--script", metavar="ПУТЬ",
        help="путь к стартовому скрипту",
    )
    return parser.parse_args(argv)


def vfs_name(vfs_path):
    """Вернуть имя VFS: имя последнего каталога в пути."""
    if not vfs_path:
        return DEFAULT_VFS_NAME
    return os.path.basename(os.path.normpath(vfs_path))


def format_params(args):
    """Сформировать отладочный вывод параметров запуска."""
    return "\n".join([
        "Параметры запуска:",
        f"  --vfs    = {args.vfs or '(не задан)'}",
        f"  --script = {args.script or '(не задан)'}",
    ])


def main(argv=None):
    """Разобрать параметры, открыть окно и выполнить скрипт."""
    args = parse_args(argv)
    params = format_params(args)
    print(params)
    window = EmulatorWindow(Shell(), vfs_name(args.vfs))
    window.print(params)
    if args.script:
        try:
            window.run_script(load_script(args.script))
        except ScriptError as error:
            print(f"ошибка: {error}")
            window.print(f"ошибка: {error}")
    window.run()


if __name__ == "__main__":
    main()
