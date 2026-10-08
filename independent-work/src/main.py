"""Точка входа: запуск эмулятора командной оболочки."""

import argparse

from gui import EmulatorWindow
from shell import Shell
from startup_script import ScriptError, load_script
from vfs import VFSError, default_vfs, load_vfs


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


def open_vfs(path, errors):
    """Загрузить VFS из path или создать VFS по умолчанию.

    Если загрузка не удалась, текст ошибки добавляется в список errors
    и используется VFS по умолчанию.
    """
    if not path:
        return default_vfs()
    try:
        return load_vfs(path)
    except VFSError as error:
        errors.append(f"ошибка: {error}")
        return default_vfs()


def load_commands(path, errors):
    """Прочитать команды стартового скрипта, ошибки добавить в errors."""
    if not path:
        return []
    try:
        return load_script(path)
    except ScriptError as error:
        errors.append(f"ошибка: {error}")
        return []


def format_params(args):
    """Сформировать отладочный вывод параметров запуска."""
    return "\n".join([
        "Параметры запуска:",
        f"  --vfs    = {args.vfs or '(не задан)'}",
        f"  --script = {args.script or '(не задан)'}",
    ])


def main(argv=None):
    """Разобрать параметры, загрузить VFS, открыть окно, выполнить скрипт."""
    args = parse_args(argv)
    errors = []
    vfs = open_vfs(args.vfs, errors)
    commands = load_commands(args.script, errors)
    messages = [format_params(args)] + errors
    window = EmulatorWindow(Shell(vfs), vfs.name)
    for message in messages:
        print(message)
        window.print(message)
    window.run_script(commands)
    window.run()


if __name__ == "__main__":
    main()
