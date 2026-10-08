"""Графический интерфейс эмулятора на tkinter."""

import tkinter as tk
from tkinter import scrolledtext

PROMPT = "$ "
FONT = ("Menlo", 13)
BACKGROUND = "#1e1e1e"
FOREGROUND = "#d4d4d4"


class EmulatorWindow:
    """Окно эмулятора: область вывода и строка ввода команд."""

    def __init__(self, shell, vfs_name):
        """Создать окно для оболочки shell; vfs_name идёт в заголовок."""
        self.shell = shell
        self.root = tk.Tk()
        self.root.title(f"Эмулятор оболочки — VFS: {vfs_name}")
        self.root.geometry("800x500")
        self.output = scrolledtext.ScrolledText(
            self.root, font=FONT, bg=BACKGROUND, fg=FOREGROUND,
            state="disabled", wrap="word",
        )
        self.output.pack(fill="both", expand=True)
        self.entry = tk.Entry(
            self.root, font=FONT, bg=BACKGROUND, fg=FOREGROUND,
            insertbackground=FOREGROUND,
        )
        self.entry.pack(fill="x")
        self.entry.bind("<Return>", self.on_enter)
        self.entry.focus_set()

    def print(self, text):
        """Добавить строку в область вывода."""
        self.output.configure(state="normal")
        self.output.insert("end", text + "\n")
        self.output.configure(state="disabled")
        self.output.see("end")

    def run_command(self, line):
        """Показать команду, выполнить её и показать результат."""
        self.print(PROMPT + line)
        result = self.shell.execute(line)
        if result:
            self.print(result)
        if not self.shell.running:
            self.root.destroy()

    def run_script(self, lines):
        """Выполнить команды стартового скрипта, имитируя ввод.

        Каждая команда показывается так же, как введённая вручную.
        Выполнение останавливается, если скрипт вызвал exit.
        """
        for line in lines:
            if not self.shell.running:
                break
            self.run_command(line)

    def on_enter(self, _event):
        """Обработать нажатие Enter в строке ввода."""
        line = self.entry.get()
        self.entry.delete(0, "end")
        self.run_command(line)

    def run(self):
        """Запустить цикл обработки событий, если окно ещё открыто."""
        if self.shell.running:
            self.root.mainloop()
