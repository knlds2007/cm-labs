# Практическое занятие №1. Командная строка

Цель: научиться выполнять простые действия с файлами и каталогами в Linux из командной строки.

| Файл | Назначение |
|------|------------|
| [pract1.sh](pract1.sh) | решения всех 10 задач, каждая задача — подкоманда |
| [test_pract1.sh](test_pract1.sh) | автоматические тесты |

## Запуск

```bash
chmod +x pract1.sh test_pract1.sh
./pract1.sh help          # список команд
./pract1.sh <команда> [аргументы]
./test_pract1.sh          # тесты
shellcheck *.sh           # проверка ShellCheck
```

Нужны Linux, bash и GNU-утилиты (coreutils, findutils, sed, tar).

## Общая часть скрипта

Начало файла и функция для вывода ошибок:

```bash
#!/bin/bash
# Практическое занятие №1. Командная строка Linux.
# Все 10 задач собраны в одном скрипте и вызываются как подкоманды:
#   ./pract1.sh <команда> [аргументы]
# Список команд: ./pract1.sh help

REG_DIR=${REG_DIR:-/usr/local/bin}

# Вывести сообщение об ошибке и завершить работу.
die() {
    echo "pract1: $*" >&2
    exit 1
}
```

Справка:

```bash
# Справка по командам.
cmd_help() {
    cat <<'HELP'
Использование: pract1.sh <команда> [аргументы]

Команды:
  users [файл]                   1. имена пользователей из passwd
  protocols [файл]               2. 5 протоколов с наибольшими номерами
  banner <текст>                 3. текст в рамке
  identifiers <файл>             4. идентификаторы C/C++/Java без повторов
  reg <файл> [имя]               5. регистрация команды в /usr/local/bin
  comments [каталог]             6. комментарий в первой строке .c/.js/.py
  duplicates [каталог]           7. файлы-дубликаты
  archive <расш> [каталог] [tar] 8. архив tar из файлов с расширением
  tabs <вход> <выход>            9. замена 4 пробелов на табуляцию
  empty <каталог>               10. пустые текстовые файлы
  help                              эта справка
HELP
}
```

Функция `main` выбирает задачу по первому аргументу: `./pract1.sh banner Hi` вызывает функцию `cmd_banner` с аргументом `Hi`.

```bash
main() {
    local cmd=${1:-help}
    [ $# -gt 0 ] && shift
    declare -F "cmd_$cmd" >/dev/null ||
        die "неизвестная команда: $cmd (см. pract1.sh help)"
    "cmd_$cmd" "$@"
}

main "$@"
```

## Задача 1

> Вывести отсортированный в алфавитном порядке список имен пользователей в файле passwd (вам понадобится grep).

```bash
# Задача 1. Отсортированный список имён пользователей из passwd.
cmd_users() {
    local file=${1:-/etc/passwd}
    [ -f "$file" ] || die "файл не найден: $file"
    grep -v '^#' "$file" | grep -o '^[^:]*' | sort
}
```

Файл `/etc/passwd` состоит из строк `имя:x:UID:GID:описание:домашний_каталог:оболочка`. `grep -v '^#'` убирает комментарии, `grep -o '^[^:]*'` оставляет всё до первого двоеточия, то есть имя, `sort` сортирует по алфавиту.

```console
$ cat passwd
# comment
root:x:0:0::/root:/bin/bash
bob:x:1000:1000::/:/bin/sh

$ ./pract1.sh users passwd
bob
root
```

## Задача 2

> Вывести данные /etc/protocols в отформатированном и отсортированном порядке для 5 наибольших портов.

```bash
# Задача 2. 5 протоколов с наибольшими номерами: "номер имя".
cmd_protocols() {
    local file=${1:-/etc/protocols}
    [ -f "$file" ] || die "файл не найден: $file"
    grep -Ev '^[[:space:]]*(#|$)' "$file" |
        awk '{ print $2, $1 }' |
        sort -k1,1nr |
        head -n 5
}
```

Строки файла имеют вид `rohc  142  ROHC`. `grep -Ev` убирает комментарии и пустые строки, `awk` меняет местами имя и номер, `sort -k1,1nr` сортирует по номеру как по числу по убыванию, `head -n 5` оставляет пять строк.

```console
$ ./pract1.sh protocols
142 rohc
141 wesp
140 shim6
139 hip
138 manet
```

## Задача 3

> Написать программу banner средствами bash для вывода текстов в рамке (размер баннера должен меняться!). Перед отправкой решения проверьте его в ShellCheck на предупреждения.

```bash
# Задача 3. Текст в рамке, ширина которой зависит от длины текста.
cmd_banner() {
    [ $# -gt 0 ] || die "использование: banner <текст>"
    local text="$*" line
    line=$(printf '%*s' "$((${#text} + 2))" '' | tr ' ' '-')
    echo "+$line+"
    echo "| $text |"
    echo "+$line+"
}
```

Ширина рамки — длина текста `${#text}` плюс 2 пробела по бокам. `printf '%*s'` печатает столько пробелов, `tr` превращает их в дефисы.

```console
$ ./pract1.sh banner "Hello from RTU MIREA!"
+-----------------------+
| Hello from RTU MIREA! |
+-----------------------+
```

## Задача 4

> Написать программу для вывода всех идентификаторов (по правилам C/C++ или Java) в файле (без повторений).

```bash
# Задача 4. Все идентификаторы (правила C/C++/Java) в файле без повторов.
cmd_identifiers() {
    [ -f "${1:-}" ] || die "использование: identifiers <файл>"
    grep -oE '[A-Za-z_][A-Za-z0-9_]*' "$1" | sort -u | tr '\n' ' '
    echo
}
```

Регулярное выражение `[A-Za-z_][A-Za-z0-9_]*` повторяет правило имени в C/Java: первая буква или `_`, дальше буквы, цифры, `_`. `sort -u` убирает повторы, `tr` выводит всё в одну строку. `h` и `n` в примере взялись из `stdio.h` и `\n`.

```console
$ cat hello.c
#include <stdio.h>

int main(void) {
    printf("hello world\n");
    return 0;
}

$ ./pract1.sh identifiers hello.c
h hello include int main n printf return stdio void world
```

## Задача 5

> Написать программу для регистрации пользовательской команды (правильные права доступа и копирование в /usr/local/bin).

```bash
# Задача 5. Права 755 и копирование программы в $REG_DIR.
cmd_reg() {
    [ -f "${1:-}" ] || die "использование: reg <файл> [имя]"
    local name=${2:-$(basename "$1" .sh)}
    if [ -w "$REG_DIR" ]; then
        install -m 755 "$1" "$REG_DIR/$name"
    else
        sudo install -m 755 "$1" "$REG_DIR/$name"
    fi || die "не удалось скопировать в $REG_DIR"
    echo "Команда '$name' зарегистрирована: $REG_DIR/$name"
}
```

`install -m 755` копирует файл и сразу ставит права `rwxr-xr-x`. Каталог `/usr/local/bin` входит в `PATH`, поэтому команду можно вызывать из любого места без `./`. Если писать в каталог нельзя, используется `sudo`. Каталог можно переопределить переменной `REG_DIR`.

```console
$ ./pract1.sh reg pract1.sh
Команда 'pract1' зарегистрирована: /usr/local/bin/pract1

$ stat -c %a /usr/local/bin/pract1
755

$ pract1 banner Hi
+----+
| Hi |
+----+
```

## Задача 6

> Написать программу для проверки наличия комментария в первой строке файлов с расширением c, js и py.

```bash
# Задача 6. Есть ли комментарий в первой строке файлов .c, .js и .py.
cmd_comments() {
    local dir=${1:-.} file pattern
    [ -d "$dir" ] || die "каталог не найден: $dir"
    find "$dir" -type f \( -name '*.c' -o -name '*.js' -o -name '*.py' \) |
        sort |
        while IFS= read -r file; do
            case "$file" in
                *.py) pattern='^[[:space:]]*#' ;;
                *) pattern='^[[:space:]]*(//|/\*)' ;;
            esac
            if head -n 1 "$file" | grep -qE "$pattern"; then
                echo "есть комментарий: $file"
            else
                echo "нет комментария:  $file"
            fi
        done
}
```

`find` ищет файлы трёх типов, `case` выбирает шаблон комментария: `#` для Python, `//` или `/*` для C и JS. `head -n 1 | grep -q` проверяет первую строку.

```console
$ head -n 1 src/*
==> src/a.c <==
// c
==> src/b.c <==
int x;
==> src/c.py <==
# py

$ ./pract1.sh comments src
есть комментарий: src/a.c
нет комментария:  src/b.c
есть комментарий: src/c.py
```

## Задача 7

> Написать программу для нахождения файлов-дубликатов (имеющих 1 или более копий содержимого) по заданному пути (и подкаталогам).

```bash
# Задача 7. Группы файлов с одинаковым содержимым (через пустую строку).
cmd_duplicates() {
    local dir=${1:-.}
    [ -d "$dir" ] || die "каталог не найден: $dir"
    # sha256sum: "<64 символа хеша>  <путь>"; группируем по хешу
    find "$dir" -type f -exec sha256sum {} + |
        sort |
        uniq -w 64 --all-repeated=separate |
        cut -c 67-
}
```

Одинаковое содержимое даёт одинаковый хеш SHA-256. После `sort` одинаковые хеши стоят рядом, `uniq -w 64 --all-repeated=separate` сравнивает только первые 64 символа (хеш) и выводит группы повторов, `cut -c 67-` отрезает хеш и два пробела.

```console
$ ./pract1.sh duplicates dup
dup/a.txt
dup/sub/b.txt
```

## Задача 8

> Написать программу, которая находит все файлы в данном каталоге с расширением, указанным в качестве аргумента и архивирует все эти файлы в архив tar.

```bash
# Задача 8. Архив tar из всех файлов каталога с заданным расширением.
cmd_archive() {
    [ $# -ge 1 ] || die "использование: archive <расш> [каталог] [архив]"
    local ext=$1 dir=${2:-.}
    local tarball=${3:-${ext}_files.tar}
    [ -d "$dir" ] || die "каталог не найден: $dir"
    if [ -z "$(find "$dir" -type f -name "*.$ext" | head -n 1)" ]; then
        die "файлы *.$ext в '$dir' не найдены"
    fi
    find "$dir" -type f -name "*.$ext" -print0 |
        tar -cvf "$tarball" --null -T -
    echo "Архив создан: $tarball"
}
```

`find -print0` и `tar --null -T -` передают список файлов через нулевой байт, поэтому имена с пробелами не ломаются. Ключи `tar`: `c` — создать, `v` — показывать файлы, `f` — имя архива.

```console
$ ./pract1.sh archive txt dup out.tar
dup/a.txt
dup/c.txt
dup/sub/b.txt
Архив создан: out.tar

$ ./pract1.sh archive md dup
pract1: файлы *.md в 'dup' не найдены
```

## Задача 9

> Написать программу, которая заменяет в файле последовательности из 4 пробелов на символ табуляции. Входной и выходной файлы задаются аргументами.

```bash
# Задача 9. Замена последовательностей из 4 пробелов на табуляцию.
cmd_tabs() {
    [ $# -eq 2 ] && [ -f "$1" ] || die "использование: tabs <вход> <выход>"
    sed 's/    /\t/g' "$1" > "$2"
}
```

`sed 's/    /\t/g'` заменяет каждые 4 пробела на табуляцию во всех местах строки (`g`). В выводе `cat -A` табуляция видна как `^I`, конец строки как `$`.

```console
$ cat -A in.txt
a$
    b$
        c$

$ ./pract1.sh tabs in.txt out.txt
$ cat -A out.txt
a$
^Ib$
^I^Ic$
```

## Задача 10

> Написать программу, которая выводит названия всех пустых текстовых файлов в указанной директории. Директория передается в программу параметром.

```bash
# Задача 10. Имена пустых текстовых (.txt) файлов в каталоге.
cmd_empty() {
    [ -d "${1:-}" ] || die "использование: empty <каталог>"
    find "$1" -maxdepth 1 -type f -name '*.txt' -empty -printf '%f\n' |
        sort
}
```

`-maxdepth 1` — без подкаталогов, `-empty` — размер 0 байт, `-printf '%f\n'` — только имя файла без пути.

```console
$ ls -s files
0 empty.c  0 empty.txt  4 full.txt

$ ./pract1.sh empty files
empty.txt
```
