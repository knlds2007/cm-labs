"""Обход входящих рёбер графа зависимостей тем же DFS."""

from cargo_index import CargoIndex, Package
from config import NAME, config_parser, load_config, valid_version
from graph import dfs, read_test_graph, required_dependencies


def reverse_dependencies(graph, target):
    """Найти прямые и транзитивные обратные зависимости пакета."""
    if target not in graph:
        raise ValueError(f"Пакет {target} отсутствует в анализируемом графе")
    incoming = {package: [] for package in graph}
    for package, children in graph.items():
        for child in children:
            incoming[child].append(package)
    direct = [node for node in incoming[target] if node != target]
    excluded = {*direct, target}
    transitive = [node for node, _ in dfs([target], incoming.__getitem__)
                  if node not in excluded]
    return direct, transitive


def cargo_scope(config, roots):
    """Объединить подграфы заданных корней из разреженного индекса."""
    if not roots:
        raise ValueError("Для индекса Cargo укажите --within ПАКЕТ@ВЕРСИЯ")
    index = CargoIndex(config.repository)
    target = index.exact(config.package, config.version).package
    packages = []
    for spec in roots:
        name, _, version = spec.partition("@")
        if not NAME.fullmatch(name) or not valid_version(version):
            raise ValueError(f"--within: {spec!r} не имеет вида ПАКЕТ@ВЕРСИЯ")
        packages.append(index.exact(name, version).package)
    graph = dict(
        dfs(packages, lambda node: required_dependencies(index, node))
    )
    return graph, target


def main():
    """Вывести обратные зависимости в заданной области поиска."""
    parser = config_parser("Обратные зависимости")
    parser.add_argument("--within", action="append", metavar="ПАКЕТ@ВЕРСИЯ",
                        help="корень анализируемого подграфа Cargo")
    args = parser.parse_args()
    try:
        config = load_config(args.config)
        if config.test_mode:
            if args.within:
                raise ValueError("В тестовом режиме анализируется весь JSON")
            graph = read_test_graph(config.repository)
            target = Package(config.package)
        else:
            graph, target = cargo_scope(config, args.within)
        direct, transitive = reverse_dependencies(graph, target)
    except (ValueError, OSError) as exc:
        parser.exit(2, f"Ошибка: {exc}\n")
    print(f"Прямые: {', '.join(map(str, direct)) or '—'}")
    print(f"Только транзитивные: {', '.join(map(str, transitive)) or '—'}")


if __name__ == "__main__":
    main()
