"""Разбор строки команды эмулятора на слова."""

QUOTES = "'\""
COMMENT = "#"


class ParseError(Exception):
    """Ошибка разбора строки, например незакрытая кавычка."""


def read_quoted(line, start):
    """Прочитать текст в кавычках, начиная с открывающей кавычки.

    Возвращает пару (текст без кавычек, индекс после закрывающей
    кавычки). Если кавычка не закрыта, выбрасывает ParseError.
    """
    quote = line[start]
    end = line.find(quote, start + 1)
    if end == -1:
        raise ParseError(f"незакрытая кавычка {quote}")
    return line[start + 1:end], end + 1


def parse_line(line):
    """Разбить строку на слова с учётом кавычек.

    Слова разделяются пробелами. Текст в одинарных или двойных
    кавычках входит в слово целиком, вместе с пробелами, а сами
    кавычки отбрасываются: 'ls "my dir"' -> ['ls', 'my dir'].
    Символ # в начале слова начинает комментарий до конца строки,
    как в Python: 'ls a  # текст' -> ['ls', 'a'].
    """
    words = []
    current = None
    pos = 0
    while pos < len(line):
        char = line[pos]
        if char.isspace():
            if current is not None:
                words.append(current)
                current = None
            pos += 1
        elif char == COMMENT and current is None:
            break
        elif char in QUOTES:
            text, pos = read_quoted(line, pos)
            current = (current or "") + text
        else:
            current = (current or "") + char
            pos += 1
    if current is not None:
        words.append(current)
    return words
