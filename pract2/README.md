# Практическое занятие №2. Менеджеры пакетов

Цель: разобраться, что такое менеджер пакетов и как устроен пакет,
научиться читать версии в формате semver, решать задачу о зависимостях
пакетов с помощью программирования в ограничениях (MiniZinc).

| Файл | Задача |
|------|--------|
| [task1.sh](task1.sh) | 1. Служебная информация о matplotlib |
| [task1_source.sh](task1_source.sh) | 1. matplotlib из git-репозитория |
| [task2.sh](task2.sh) | 2. Служебная информация об express |
| [task2_source.sh](task2_source.sh) | 2. express из git-репозитория |
| [deps_graph.py](deps_graph.py), [task3.sh](task3.sh) | 3. Графы зависимостей |
| [lucky.mzn](lucky.mzn) | 4. Счастливый билет |
| [menu.mzn](menu.mzn) | 5. Зависимости menu/dropdown/icons |
| [foo.mzn](foo.mzn) | 6. Зависимости foo/left/right/shared/target |
| [deps.mzn](deps.mzn), [menu.dzn](menu.dzn), [foo.dzn](foo.dzn) | 7. Общая модель и данные |
| [run_minizinc.sh](run_minizinc.sh) | 4–7. Запуск всех моделей |

Нужны: Python 3, pip, Node.js с npm, git, Graphviz, MiniZinc.

```bash
sudo apt install python3-pip nodejs npm git graphviz
python3 -m pip install matplotlib
```

MiniZinc: https://www.minizinc.org/software.html

## Теория

**Менеджер пакетов** — программа, которая скачивает, устанавливает,
обновляет и удаляет пакеты, а также сама подбирает и ставит их
зависимости. Примеры: `apt` (Debian/Ubuntu), `pip` (Python),
`npm` (JavaScript), `cargo` (Rust), `brew` (macOS).

**Пакет** — архив с кодом и **служебной информацией**: имя, версия,
автор, лицензия, список зависимостей с допустимыми версиями.
Менеджер пакетов читает эти данные, чтобы понять, что ещё нужно поставить.

**Semver** (семантическое версионирование) — версия вида
`MAJOR.MINOR.PATCH`, например `2.4.1`:
- `MAJOR` растёт при несовместимых изменениях API;
- `MINOR` — при новых возможностях с сохранением совместимости;
- `PATCH` — при исправлении ошибок.

| Запись | Допустимые версии |
|--------|-------------------|
| `1.2.3` | ровно 1.2.3 |
| `^1.2.3` | `>=1.2.3 <2.0.0` (не меняется MAJOR) |
| `~1.2.3` | `>=1.2.3 <1.3.0` (не меняется MINOR) |
| `>=1.0.0` | 1.0.0 и новее |
| `<2.0.0` | всё, что старше 2.0.0 |
| `^0.2.3` | `>=0.2.3 <0.3.0` (для 0.x первой значимой считается MINOR) |

**Программы со встроенным менеджером пакетов:** VS Code (расширения),
JetBrains IDE (плагины), Sublime Text (Package Control), Vim и Neovim
(менеджеры плагинов), Emacs (`package.el`), Blender (дополнения),
Firefox и Chrome (расширения), Jupyter (`%pip install`), LaTeX
(`tlmgr` в TeX Live, MiKTeX).

## Задача 1

> Вывести служебную информацию о пакете matplotlib (Python). Разобрать
> основные элементы содержимого файла со служебной информацией из пакета.
> Как получить пакет без менеджера пакетов, прямо из репозитория?

[task1.sh](task1.sh):

```bash
#!/bin/bash
# Задача 1. Служебная информация о пакете matplotlib (Python).
# Перед запуском: python3 -m pip install matplotlib

echo "=== pip show matplotlib ==="
python3 -m pip show matplotlib

echo
echo "=== Заголовки файла METADATA (каталог *.dist-info) ==="
python3 -c "
import importlib.metadata as m
print(m.distribution('matplotlib').read_text('METADATA'))
" | grep -E '^[A-Z][A-Za-z-]+: ' | grep -v '^License'
```

Результат (текст лицензии сокращён):

```
=== pip show matplotlib ===
Name: matplotlib
Version: 3.10.6
Summary: Python plotting package
Home-page: https://matplotlib.org
Author: John D. Hunter, Michael Droettboom
Author-email: Unknown <matplotlib-users@python.org>
License: License agreement for matplotlib versions 1.3.0 and later
...
Location: /opt/anaconda3/lib/python3.13/site-packages
Requires: contourpy, cycler, fonttools, kiwisolver, numpy, packaging, pillow, pyparsing, python-dateutil
Required-by: ipympl, seaborn

=== Заголовки файла METADATA (каталог *.dist-info) ===
Metadata-Version: 2.1
Name: matplotlib
Version: 3.10.6
Summary: Python plotting package
Author: John D. Hunter, Michael Droettboom
Author-Email: Unknown <matplotlib-users@python.org>
Classifier: Development Status :: 5 - Production/Stable
Classifier: Intended Audience :: Science/Research
Classifier: License :: OSI Approved :: Python Software Foundation License
Classifier: Programming Language :: Python :: 3
Classifier: Topic :: Scientific/Engineering :: Visualization
Project-URL: Homepage, https://matplotlib.org
Project-URL: Source Code, https://github.com/matplotlib/matplotlib
Project-URL: Bug Tracker, https://github.com/matplotlib/matplotlib/issues
Requires-Python: >=3.10
Requires-Dist: contourpy>=1.0.1
Requires-Dist: cycler>=0.10
Requires-Dist: fonttools>=4.22.0
Requires-Dist: kiwisolver>=1.3.1
Requires-Dist: numpy>=1.23
Requires-Dist: packaging>=20.0
Requires-Dist: pillow>=8
Requires-Dist: pyparsing>=2.3.1
Requires-Dist: python-dateutil>=2.7
Provides-Extra: dev
Requires-Dist: meson-python<0.17.0,>=0.13.1; extra == "dev"
Requires-Dist: pybind11!=2.13.3,>=2.13.2; extra == "dev"
Description-Content-Type: text/markdown
```

### Разбор служебной информации

Установленный пакет хранит служебную информацию в каталоге
`matplotlib-3.10.6.dist-info` рядом с кодом:

| Файл | Содержимое |
|------|------------|
| `METADATA` | основная служебная информация (разобрана ниже) |
| `RECORD` | список всех файлов пакета с их хешами и размерами |
| `WHEEL` | версия формата wheel и платформа, для которой собран пакет |
| `INSTALLER` | чем установлен пакет (`pip`) |
| `REQUESTED` | пакет установлен по запросу пользователя, а не как зависимость |
| `LICENSE` | текст лицензии |

Поля `METADATA`:

| Поле | Значение |
|------|----------|
| `Metadata-Version` | версия формата самого файла метаданных |
| `Name`, `Version` | имя пакета и его версия по semver |
| `Summary` | краткое описание |
| `Author`, `Author-Email` | авторы и контакты |
| `Classifier` | стандартные метки PyPI: стадия разработки, аудитория, лицензия, версии Python, тематика |
| `Project-URL` | ссылки: сайт, исходный код, баг-трекер, документация |
| `Requires-Python` | допустимые версии интерпретатора |
| `Requires-Dist` | зависимости с ограничениями на версии; именно их читает pip |
| `Provides-Extra` | необязательные группы зависимостей: `pip install matplotlib[dev]` |
| `; extra == "dev"` | маркер: зависимость нужна только для группы `dev` |

### Как получить пакет без менеджера пакетов

[task1_source.sh](task1_source.sh) клонирует исходный код из git-репозитория:

```bash
#!/bin/bash
# Задача 1. Получение matplotlib без менеджера пакетов: из git-репозитория.

dir=$(mktemp -d)
repo=https://github.com/matplotlib/matplotlib.git
git clone --depth 1 "$repo" "$dir/matplotlib"

echo
echo "=== Описание пакета в pyproject.toml ==="
sed -n '/^\[project\]/,/^\[/p' "$dir/matplotlib/pyproject.toml"

echo
echo "Исходники лежат в $dir/matplotlib"
echo "Установка из исходников: python3 -m pip install $dir/matplotlib"
```

Фрагмент результата:

```
=== Описание пакета в pyproject.toml ===
[project]
name = "matplotlib"
...
dependencies = [
    "contourpy >= 1.2.1",
    "cycler >= 0.12.0",
    "fonttools >= 4.28.2",
    "kiwisolver >= 1.3.1",
    "numpy >= 2.0",
    "packaging >= 20.0",
    "pillow >= 9",
    "pyparsing >= 3",
    "python-dateutil >= 2.7",
]
requires-python = ">=3.12"
```

В репозитории служебная информация хранится в `pyproject.toml`.
При сборке пакета из него генерируется `METADATA`. `git clone --depth 1`
скачивает только последнюю версию, без всей истории коммитов.

Другие способы без pip:
- скачать архив `.whl` или `.tar.gz` со страницы
  https://pypi.org/project/matplotlib/#files через `curl` или `wget`;
- `.whl` — это обычный zip-архив: `unzip matplotlib-*.whl` распакует код
  и каталог `dist-info`;
- скачать zip с GitHub: `https://github.com/matplotlib/matplotlib/archive/refs/heads/main.zip`.

## Задача 2

> Вывести служебную информацию о пакете express (JavaScript). Разобрать
> основные элементы содержимого файла со служебной информацией из пакета.
> Как получить пакет без менеджера пакетов, прямо из репозитория?

[task2.sh](task2.sh):

```bash
#!/bin/bash
# Задача 2. Служебная информация о пакете express (JavaScript).

echo "=== npm view express ==="
npm view express

echo
echo "=== package.json из пакета express ==="
dir=$(mktemp -d)
(cd "$dir" && npm pack express --silent >/dev/null && tar -xzf express-*.tgz)
cat "$dir/package/package.json"
rm -rf "$dir"
```

`npm pack express` скачивает пакет как архив `.tgz`, не устанавливая его.
После распаковки виден файл `package/package.json` — это и есть служебная
информация пакета.

Результат (сокращён):

```
=== npm view express ===
express@5.2.1 | MIT | deps: 28 | versions: 289
Fast, unopinionated, minimalist web framework
https://expressjs.com/

keywords: express, framework, sinatra, web, http, rest, restful, router, app, api

dist
.tarball: https://registry.npmjs.org/express/-/express-5.2.1.tgz
.shasum: 8f21d15b6d327f92b4794ecf8cb08a72f956ac04
.integrity: sha512-hIS4idWWai69NezIdRt2xFVofaF4j+6INOpJlVOLDO8zXGpUVEVzIYk12UUi2JzjEzWL3IOAxcTubgz9Po0yXw==
.unpackedSize: 75.4 kB

dependencies:
qs: ^6.14.0, depd: ^2.0.0, etag: ^1.8.1, once: ^1.4.0, send: ^1.1.0, ...

dist-tags:
latest: 5.2.1
latest-4: 4.22.3

=== package.json из пакета express ===
{
  "name": "express",
  "description": "Fast, unopinionated, minimalist web framework",
  "version": "5.2.1",
  "author": "TJ Holowaychuk <tj@vision-media.ca>",
  "license": "MIT",
  "repository": "expressjs/express",
  "homepage": "https://expressjs.com/",
  "keywords": ["express", "framework", "sinatra", "web", ...],
  "dependencies": {
    "accepts": "^2.0.0",
    "body-parser": "^2.2.1",
    "cookie": "^0.7.1",
    "debug": "^4.4.0",
    ...
    "vary": "^1.1.2"
  },
  "devDependencies": {
    "eslint": "8.47.0",
    "mocha": "^10.7.3",
    "supertest": "^6.3.0",
    ...
  },
  "engines": { "node": ">= 18" },
  "files": ["LICENSE", "Readme.md", "index.js", "lib/"],
  "scripts": {
    "lint": "eslint .",
    "test": "mocha --require test/support/env --reporter spec ..."
  }
}
```

### Разбор package.json

| Поле | Значение |
|------|----------|
| `name`, `version` | имя пакета и версия по semver |
| `description`, `keywords` | описание и ключевые слова для поиска в npm |
| `author`, `contributors` | автор и участники |
| `license` | лицензия (MIT) |
| `repository`, `homepage` | репозиторий (`expressjs/express` = GitHub) и сайт |
| `dependencies` | зависимости, нужные для работы; `^2.0.0` = `>=2.0.0 <3.0.0` |
| `devDependencies` | зависимости только для разработки: тесты, линтер. Пользователям пакета не ставятся |
| `engines` | допустимые версии Node.js |
| `files` | какие файлы попадают в опубликованный пакет |
| `scripts` | команды: `npm test`, `npm run lint` |

Поля из `npm view`, которых нет в `package.json`, добавляет реестр:
- `dist.tarball` — откуда скачивается архив;
- `shasum`, `integrity` — контрольные суммы для проверки, что архив не испорчен;
- `dist-tags` — метки версий: `latest` ставится по умолчанию
  командой `npm install express`, `latest-4` — последняя версия 4.x.

### Как получить пакет без менеджера пакетов

[task2_source.sh](task2_source.sh):

```bash
#!/bin/bash
# Задача 2. Получение express без менеджера пакетов: из git-репозитория.

dir=$(mktemp -d)
git clone --depth 1 https://github.com/expressjs/express.git "$dir/express"

echo
echo "=== Версия и зависимости из package.json ==="
grep -E '"(name|version)"' "$dir/express/package.json"
sed -n '/"dependencies"/,/}/p' "$dir/express/package.json"

echo
echo "Исходники лежат в $dir/express"
echo "Установка зависимостей: cd $dir/express && npm install"
```

Другие способы без npm:
- скачать архив прямо из реестра:
  `curl -O https://registry.npmjs.org/express/-/express-5.2.1.tgz`
  и распаковать `tar -xzf express-5.2.1.tgz`;
- скачать zip с GitHub: `https://github.com/expressjs/express/archive/refs/heads/master.zip`.

У express много своих зависимостей, а без менеджера пакетов их пришлось бы
скачивать и раскладывать по `node_modules` вручную. Именно эту работу
и выполняет менеджер пакетов.

## Задача 3

> Сформировать graphviz-код и получить изображения зависимостей
> matplotlib и express.

Граф строит [deps_graph.py](deps_graph.py). Скрипт запрашивает
зависимости пакета прямо из реестра (PyPI или npm), затем зависимости
зависимостей и так далее (обход в ширину), и выводит граф на языке DOT.
Сторонние библиотеки не нужны.

```python
"""Построение графа зависимостей пакета на языке Graphviz (DOT).

Данные берутся напрямую из реестров PyPI и npm, без менеджеров пакетов.

Использование:
    python3 deps_graph.py pypi matplotlib > matplotlib.dot
    python3 deps_graph.py npm express > express.dot
"""

import json
import re
import sys
import urllib.request

PYPI_URL = "https://pypi.org/pypi/{}/json"
NPM_URL = "https://registry.npmjs.org/{}/latest"
REQUIRED_ARGS = 3


def fetch_json(url):
    """Скачать JSON по адресу и вернуть его как словарь."""
    with urllib.request.urlopen(url) as response:
        return json.load(response)


def pypi_deps(name):
    """Вернуть имена обязательных зависимостей пакета из PyPI.

    Зависимости с маркером extra (необязательные) пропускаются.
    """
    info = fetch_json(PYPI_URL.format(name))["info"]
    deps = []
    for req in info.get("requires_dist") or []:
        if "extra ==" in req:
            continue
        dep = re.match(r"[A-Za-z0-9._-]+", req).group(0)
        deps.append(dep.lower())
    return deps


def npm_deps(name):
    """Вернуть имена зависимостей последней версии пакета из npm."""
    meta = fetch_json(NPM_URL.format(name))
    return list(meta.get("dependencies", {}))


def collect_edges(root, get_deps):
    """Обойти граф зависимостей в ширину, начиная с пакета root.

    Возвращает список рёбер (пакет, зависимость). Каждый пакет
    запрашивается в реестре один раз.
    """
    edges = []
    seen = {root}
    queue = [root]
    while queue:
        package = queue.pop(0)
        for dep in get_deps(package):
            edges.append((package, dep))
            if dep not in seen:
                seen.add(dep)
                queue.append(dep)
    return edges


def to_dot(root, edges):
    """Сформировать текст графа на языке DOT."""
    lines = [
        f'digraph "{root}" {{',
        "    rankdir=LR;",
        '    node [shape=box, style=rounded, fontname="Helvetica"];',
        f'    "{root}" [style="rounded,filled", fillcolor=lightblue];',
    ]
    for package, dep in edges:
        lines.append(f'    "{package}" -> "{dep}";')
    lines.append("}")
    return "\n".join(lines)


def main():
    """Разобрать аргументы командной строки и вывести граф."""
    registries = {"pypi": pypi_deps, "npm": npm_deps}
    if len(sys.argv) != REQUIRED_ARGS or sys.argv[1] not in registries:
        sys.exit("Использование: deps_graph.py pypi|npm <пакет>")
    registry, root = sys.argv[1], sys.argv[2]
    edges = collect_edges(root, registries[registry])
    print(to_dot(root, edges))


if __name__ == "__main__":
    main()
```

[task3.sh](task3.sh) строит оба графа и превращает их в картинки:

```bash
#!/bin/bash
# Задача 3. Graphviz-код и изображения зависимостей matplotlib и express.
# Нужен Graphviz: sudo apt install graphviz

cd "$(dirname "$0")" || exit 1

python3 deps_graph.py pypi matplotlib > matplotlib.dot
python3 deps_graph.py npm express > express.dot

dot -Tpng matplotlib.dot -o matplotlib.png
dot -Tpng express.dot -o express.png

echo "Готово: matplotlib.dot, matplotlib.png, express.dot, express.png"
```

### matplotlib

Graphviz-код ([matplotlib.dot](matplotlib.dot)):

```dot
digraph "matplotlib" {
    rankdir=LR;
    node [shape=box, style=rounded, fontname="Helvetica"];
    "matplotlib" [style="rounded,filled", fillcolor=lightblue];
    "matplotlib" -> "contourpy";
    "matplotlib" -> "cycler";
    "matplotlib" -> "fonttools";
    "matplotlib" -> "kiwisolver";
    "matplotlib" -> "numpy";
    "matplotlib" -> "packaging";
    "matplotlib" -> "pillow";
    "matplotlib" -> "pyparsing";
    "matplotlib" -> "python-dateutil";
    "contourpy" -> "numpy";
    "python-dateutil" -> "six";
}
```

- `digraph` — ориентированный граф (со стрелками);
- `rankdir=LR` — располагать слева направо;
- `node [...]` — оформление всех вершин;
- `"a" -> "b"` — ребро «a зависит от b».

![Зависимости matplotlib](matplotlib.png)

### express

Graphviz-код в файле [express.dot](express.dot): 62 пакета и 120 связей,
он устроен так же, как граф matplotlib. Начало:

```dot
digraph "express" {
    rankdir=LR;
    node [shape=box, style=rounded, fontname="Helvetica"];
    "express" [style="rounded,filled", fillcolor=lightblue];
    "express" -> "qs";
    "express" -> "depd";
    "express" -> "etag";
    ...
}
```

![Зависимости express](express.png)

У matplotlib 10 пакетов-зависимостей, у express — 61. В экосистеме npm
принято делить код на множество мелких пакетов, поэтому граф
зависимостей в JavaScript обычно намного больше.

Граф строится по последним версиям пакетов из реестра, поэтому со временем
он может меняться.

## Задача 4

> Решить на MiniZinc задачу о счастливых билетах. Добавить ограничение на
> то, что все цифры билета должны быть различными. Найти минимальное
> решение для суммы 3 цифр.

**Программирование в ограничениях:** мы не пишем алгоритм решения,
а описываем переменные, их возможные значения и ограничения на них.
Решатель (например, Gecode) сам ищет подходящие значения.

Основы синтаксиса MiniZinc:
- `var 0..9: x;` — переменная решения со значениями от 0 до 9;
- `int: n = 5;` — параметр, то есть известное заранее значение;
- `constraint ...;` — ограничение;
- `solve satisfy;` — найти любое решение, `solve minimize f;` — решение
  с минимальным `f`, `solve maximize f;` — с максимальным;
- `output [...]` — формат вывода;
- `->` — «если ..., то ...», `/\` — «и», `\/` — «или».

[lucky.mzn](lucky.mzn):

```minizinc
% Задача 4. Счастливый билет: сумма первых трёх цифр равна сумме
% последних трёх. Все цифры различны, сумма трёх цифр минимальна.
include "globals.mzn";

array[1..6] of var 0..9: digits;
var 0..27: half_sum = sum(digits[1..3]);

constraint half_sum = sum(digits[4..6]);
constraint all_different(digits);

solve minimize half_sum;

output [
    "Билет: ", concat([show(d) | d in digits]), "\n",
    "Сумма трёх цифр: ", show(half_sum), "\n"
];
```

Результат:

```
Билет: 620431
Сумма трёх цифр: 8
----------
==========
```

`----------` отделяет найденные решения, а `==========` означает,
что решатель доказал оптимальность последнего решения.

Почему 8 — минимум: сумма шести разных цифр не меньше
0+1+2+3+4+5 = 15. Сумма всех цифр билета равна удвоенной сумме половины,
то есть должна быть чётной, значит, нужно хотя бы 16:
{0, 1, 2, 3, 4, 6} = {0, 2, 6} + {1, 3, 4}, по 8 в каждой половине.

## Задача 5

> Решить на MiniZinc задачу о зависимостях пакетов для рисунка.

Зависимости по рисунку:
- `root` → `menu` (любая версия) и `icons 1.0.0`;
- `menu 1.1.0`–`1.5.0` → `dropdown 2.0.0`–`2.3.0`;
- `menu 1.0.0` → `dropdown 1.8.0`;
- `dropdown 2.0.0`–`2.3.0` → `icons 2.0.0`.

Идея модели: каждому пакету соответствует переменная — номер выбранной
версии в списке версий, а 0 означает «не установлен». Каждая зависимость
записывается как импликация «если выбрана такая версия, то у зависимости
версия из нужного диапазона».

[menu.mzn](menu.mzn):

```minizinc
% Задача 5. Зависимости пакетов menu, dropdown, icons (по рисунку).
% Версия пакета задаётся номером в списке его версий,
% 0 означает, что пакет не установлен.

array[1..6] of string: menu_versions =
    ["1.0.0", "1.1.0", "1.2.0", "1.3.0", "1.4.0", "1.5.0"];
array[1..5] of string: dropdown_versions =
    ["1.8.0", "2.0.0", "2.1.0", "2.2.0", "2.3.0"];
array[1..2] of string: icons_versions = ["1.0.0", "2.0.0"];

var 0..6: menu;
var 0..5: dropdown;
var 0..2: icons;

% root зависит от menu (любая версия) и от icons 1.0.0
constraint menu >= 1;
constraint icons = 1;

% menu 1.1.0-1.5.0 -> dropdown 2.0.0-2.3.0
constraint menu >= 2 -> dropdown >= 2;
% menu 1.0.0 -> dropdown 1.8.0
constraint menu = 1 -> dropdown = 1;
% dropdown 2.0.0-2.3.0 -> icons 2.0.0
constraint dropdown >= 2 -> icons = 2;

% Предпочитаем самые новые версии
solve maximize menu + dropdown + icons;

output [
    "menu ", menu_versions[fix(menu)], "\n",
    "dropdown ", dropdown_versions[fix(dropdown)], "\n",
    "icons ", icons_versions[fix(icons)], "\n"
];
```

Результат:

```
menu 1.0.0
dropdown 1.8.0
icons 1.0.0
----------
==========
```

Почему так: `root` требует `icons 1.0.0`. Любая `dropdown 2.x` требует
`icons 2.0.0` — конфликт, поэтому `dropdown` может быть только `1.8.0`.
Её требует лишь `menu 1.0.0`, а все более новые `menu` требуют
`dropdown 2.x`. Так что, несмотря на `maximize`, единственное решение —
самая старая `menu`.

## Задача 6

> Решить на MiniZinc задачу о зависимостях пакетов для следующих данных:
> ```
> root 1.0.0 зависит от foo ^1.0.0 и target ^2.0.0.
> foo 1.1.0 зависит от left ^1.0.0 и right ^1.0.0.
> foo 1.0.0 не имеет зависимостей.
> left 1.0.0 зависит от shared >=1.0.0.
> right 1.0.0 зависит от shared <2.0.0.
> shared 2.0.0 не имеет зависимостей.
> shared 1.0.0 зависит от target ^1.0.0.
> target 2.0.0 и 1.0.0 не имеют зависимостей.
> ```

Перевод ограничений semver в номера версий:
- `foo ^1.0.0` → `foo` 1.0.0 или 1.1.0 (`foo >= 1`);
- `target ^2.0.0` → только 2.0.0 (`target = 2`);
- `shared >=1.0.0` → 1.0.0 или 2.0.0;
- `shared <2.0.0` → только 1.0.0;
- `target ^1.0.0` → только 1.0.0.

[foo.mzn](foo.mzn):

```minizinc
% Задача 6. Зависимости пакетов root, foo, left, right, shared, target.
% Версия пакета задаётся номером в списке его версий,
% 0 означает, что пакет не установлен.

array[1..2] of string: foo_versions = ["1.0.0", "1.1.0"];
array[1..2] of string: shared_versions = ["1.0.0", "2.0.0"];
array[1..2] of string: target_versions = ["1.0.0", "2.0.0"];

var 0..2: foo;
var 0..1: left;
var 0..1: right;
var 0..2: shared;
var 0..2: target;

% root 1.0.0 -> foo ^1.0.0 и target ^2.0.0
constraint foo >= 1;
constraint target = 2;
% foo 1.1.0 -> left ^1.0.0 и right ^1.0.0
constraint foo = 2 -> left = 1 /\ right = 1;
% left 1.0.0 -> shared >=1.0.0
constraint left = 1 -> shared >= 1;
% right 1.0.0 -> shared <2.0.0
constraint right = 1 -> shared = 1;
% shared 1.0.0 -> target ^1.0.0
constraint shared = 1 -> target = 1;

% Пакет ставится, только если он кому-то нужен
constraint left = 1 -> foo = 2;
constraint right = 1 -> foo = 2;
constraint shared >= 1 -> left = 1 \/ right = 1;

% Предпочитаем самые новые версии
solve maximize foo + left + right + shared + target;

function string: ver(var int: v, array[int] of string: names) =
    if fix(v) = 0 then "не установлен" else names[fix(v)] endif;

output [
    "root 1.0.0\n",
    "foo ", ver(foo, foo_versions), "\n",
    "left ", ver(left, ["1.0.0"]), "\n",
    "right ", ver(right, ["1.0.0"]), "\n",
    "shared ", ver(shared, shared_versions), "\n",
    "target ", ver(target, target_versions), "\n"
];
```

Результат:

```
root 1.0.0
foo 1.0.0
left не установлен
right не установлен
shared не установлен
target 2.0.0
----------
==========
```

Почему так: новая `foo 1.1.0` требует `right`, а `right` — `shared <2.0.0`,
то есть `shared 1.0.0`. Та требует `target ^1.0.0`, но `root` требует
`target ^2.0.0` — конфликт. Поэтому выбирается `foo 1.0.0` без зависимостей.

Ограничения «пакет ставится, только если он кому-то нужен» запрещают
решателю ставить лишние пакеты: иначе `maximize` поставил бы,
например, ненужный `shared 2.0.0`.

## Задача 7

> Представить на MiniZinc задачу о зависимостях пакетов в общей форме,
> чтобы конкретный экземпляр задачи описывался только своим набором данных.

Модель [deps.mzn](deps.mzn) не знает ни одного конкретного пакета.
Пакеты, версии и зависимости задаются в файле данных `.dzn`. Каждая
зависимость — это пять чисел: какой пакет, какой его версии, требует
какой пакет в каком диапазоне версий (номера `lo..hi`).

```minizinc
% Задача 7. Задача о зависимостях пакетов в общей форме.
% Конкретный экземпляр задачи описывается только файлом данных .dzn.
%
% Версии каждого пакета пронумерованы по возрастанию: 1, 2, ...
% installed[p] = 0 означает, что пакет p не установлен.

enum PACKAGE;
PACKAGE: root_package;
int: max_versions;
array[PACKAGE] of 1..max_versions: n_versions;
array[PACKAGE, 1..max_versions] of string: version_names;

% Зависимость d: пакет dep_pkg[d] версии dep_ver[d] требует
% пакет dep_on[d] версии из диапазона dep_lo[d]..dep_hi[d]
int: n_deps;
set of int: DEP = 1..n_deps;
array[DEP] of PACKAGE: dep_pkg;
array[DEP] of int: dep_ver;
array[DEP] of PACKAGE: dep_on;
array[DEP] of int: dep_lo;
array[DEP] of int: dep_hi;

array[PACKAGE] of var 0..max_versions: installed;

constraint forall(p in PACKAGE)(installed[p] <= n_versions[p]);
constraint installed[root_package] = 1;

% Если установлена версия с зависимостью, зависимость выполнена
constraint forall(d in DEP)(
    installed[dep_pkg[d]] = dep_ver[d] ->
        installed[dep_on[d]] in dep_lo[d]..dep_hi[d]
);

% Пакет (кроме root) ставится, только если его кто-то требует
constraint forall(p in PACKAGE where p != root_package)(
    installed[p] > 0 -> exists(d in DEP where dep_on[d] = p)(
        installed[dep_pkg[d]] = dep_ver[d]
    )
);

% Предпочитаем самые новые версии
solve maximize sum(installed);

output [
    if fix(installed[p]) > 0 then
        show(p) ++ " " ++ version_names[p, fix(installed[p])] ++ "\n"
    else "" endif
    | p in PACKAGE
];
```

Данные задачи 5 — [menu.dzn](menu.dzn):

```minizinc
% Данные задачи 5 для общей модели deps.mzn
PACKAGE = {root, menu, dropdown, icons};
root_package = root;
max_versions = 6;
n_versions = [1, 6, 5, 2];
version_names = [|
    "1.0.0", "", "", "", "", "" |
    "1.0.0", "1.1.0", "1.2.0", "1.3.0", "1.4.0", "1.5.0" |
    "1.8.0", "2.0.0", "2.1.0", "2.2.0", "2.3.0", "" |
    "1.0.0", "2.0.0", "", "", "", "" |];

% Зависимость: пакет версии dep_ver требует dep_on версий dep_lo..dep_hi
n_deps = 12;
dep_pkg = [root, root,
    menu, menu, menu, menu, menu, menu,
    dropdown, dropdown, dropdown, dropdown];
dep_ver = [1, 1, 1, 2, 3, 4, 5, 6, 2, 3, 4, 5];
dep_on = [menu, icons,
    dropdown, dropdown, dropdown, dropdown, dropdown, dropdown,
    icons, icons, icons, icons];
dep_lo = [1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2];
dep_hi = [6, 1, 1, 5, 5, 5, 5, 5, 2, 2, 2, 2];
```

Данные задачи 6 — [foo.dzn](foo.dzn):

```minizinc
% Данные задачи 6 для общей модели deps.mzn
PACKAGE = {root, foo, left, right, shared, target};
root_package = root;
max_versions = 2;
n_versions = [1, 2, 1, 1, 2, 2];
version_names = [|
    "1.0.0", "" |
    "1.0.0", "1.1.0" |
    "1.0.0", "" |
    "1.0.0", "" |
    "1.0.0", "2.0.0" |
    "1.0.0", "2.0.0" |];

% Зависимость: пакет версии dep_ver требует dep_on версий dep_lo..dep_hi
n_deps = 7;
dep_pkg = [root, root, foo, foo, left, right, shared];
dep_ver = [1, 1, 2, 2, 1, 1, 1];
dep_on = [foo, target, left, right, shared, shared, target];
dep_lo = [1, 2, 1, 1, 1, 1, 1];
dep_hi = [2, 2, 1, 1, 2, 1, 1];
```

Результаты совпадают с частными моделями задач 5 и 6:

```
$ minizinc deps.mzn menu.dzn
root 1.0.0
menu 1.0.0
dropdown 1.8.0
icons 1.0.0
----------
==========

$ minizinc deps.mzn foo.dzn
root 1.0.0
foo 1.0.0
target 2.0.0
----------
==========
```

Все модели задач 4–7 запускает [run_minizinc.sh](run_minizinc.sh):

```bash
#!/bin/bash
# Задачи 4-7. Запуск всех моделей MiniZinc.
# Нужен MiniZinc: https://www.minizinc.org/software.html

cd "$(dirname "$0")" || exit 1

run() {
    echo "=== minizinc $* ==="
    minizinc --solver gecode "$@"
    echo
}

run lucky.mzn
run menu.mzn
run foo.mzn
run deps.mzn menu.dzn
run deps.mzn foo.dzn
```

## Полезные ссылки

- Semver: https://devhints.io/semver
- Скачать MiniZinc: https://www.minizinc.org/software.html
- Документация MiniZinc: https://www.minizinc.org/doc-2.5.5/en/part_2_tutorial.html
