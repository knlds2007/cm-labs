"""Построение графа зависимостей обходом DFS без рекурсии."""

import json
from pathlib import Path

from cargo_index import CargoIndex, Package
from config import TEST_NAME, config_parser, load_config


def dfs(roots, neighbors):
    """Обойти граф в глубину, посещая каждый узел один раз."""
    seen = set()
    stack = list(reversed(tuple(roots)))
    while stack:
        package = stack.pop()
        if package in seen:
            continue
        seen.add(package)
        children = tuple(dict.fromkeys(neighbors(package)))
        yield package, children
        stack.extend(reversed(children))


def read_test_graph(path):
    """Загрузить JSON вида {"A": ["B"], "B": []}."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("В тестовом JSON ожидается отображение пакетов")
    nodes = set(data)
    if any(not TEST_NAME.fullmatch(name) for name in nodes):
        raise ValueError("Имена тестовых пакетов должны состоять из букв A–Z")
    for package, children in data.items():
        if not isinstance(children, list) or not all(
            isinstance(child, str) and child in nodes for child in children
        ):
            raise ValueError(
                f"{package}: ожидается список объявленных пакетов"
            )
    return {
        Package(name): tuple(map(Package, dict.fromkeys(deps)))
        for name, deps in data.items()
    }


def required_dependencies(index, package):
    """Разрешить обязательные зависимости normal и build."""
    release = index.exact(package.name, package.version)
    for dep in release.dependencies:
        if dep.kind in {"normal", "build"} and not dep.optional:
            yield index.resolve(dep)


def dependency_graph(config):
    """Построить подграф, достижимый из пакета в конфигурации."""
    if config.test_mode:
        repository = read_test_graph(config.repository)
        root = Package(config.package)
        if root not in repository:
            raise ValueError(f"В тестовом репозитории отсутствует {root}")
        return root, dict(dfs([root], repository.__getitem__))
    index = CargoIndex(config.repository)
    root = index.exact(config.package, config.version).package
    graph = dict(dfs([root], lambda node: required_dependencies(index, node)))
    return root, graph


def main():
    """Вывести список смежности в порядке обхода DFS."""
    parser = config_parser("Транзитивные зависимости")
    try:
        _, graph = dependency_graph(load_config(parser.parse_args().config))
    except (ValueError, OSError) as exc:
        parser.exit(2, f"Ошибка: {exc}\n")
    for package, children in graph.items():
        print(f"{package}: {', '.join(map(str, children)) or '—'}")


if __name__ == "__main__":
    main()
