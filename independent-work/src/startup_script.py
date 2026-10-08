"""Чтение стартового скрипта эмулятора."""

COMMENT = "#"


class ScriptError(Exception):
    """Ошибка чтения стартового скрипта."""


def load_script(path):
    """Прочитать скрипт и вернуть список строк с командами.

    Пустые строки и строки-комментарии (начинаются с #) пропускаются.
    Если файл не удаётся прочитать, выбрасывает ScriptError.
    """
    try:
        with open(path, encoding="utf-8") as file:
            lines = file.read().splitlines()
    except OSError as error:
        raise ScriptError(
            f"не удалось прочитать стартовый скрипт {path}: "
            f"{error.strerror}"
        ) from error
    return [line for line in lines if is_command(line)]


def is_command(line):
    """Проверить, что строка не пустая и не комментарий."""
    text = line.strip()
    return bool(text) and not text.startswith(COMMENT)
