"""Логика эмулятора: выполнение команд без привязки к интерфейсу."""

from command_parser import ParseError, parse_line


class Shell:
    """Командная оболочка: принимает строку и возвращает вывод."""

    def __init__(self):
        """Создать оболочку и таблицу поддерживаемых команд."""
        self.running = True
        self.commands = {
            "ls": self.cmd_stub,
            "cd": self.cmd_stub,
            "exit": self.cmd_exit,
        }

    def execute(self, line):
        """Выполнить строку команды и вернуть текст вывода."""
        try:
            words = parse_line(line)
        except ParseError as error:
            return f"ошибка разбора: {error}"
        if not words:
            return ""
        name, args = words[0], words[1:]
        command = self.commands.get(name)
        if command is None:
            return f"{name}: команда не найдена"
        return command(name, args)

    def cmd_stub(self, name, args):
        """Заглушка: вывести имя команды и её аргументы."""
        return f"команда: {name}, аргументы: {args}"

    def cmd_exit(self, name, args):
        """Завершить работу эмулятора."""
        if args:
            return f"{name}: команда не принимает аргументы"
        self.running = False
        return ""
