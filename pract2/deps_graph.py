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
