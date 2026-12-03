"""Экспорт D2, PNG и текстового дерева зависимостей."""

import json
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from config import config_parser, load_config
from graph import dependency_graph


def d2_source(graph):
    """Сформировать D2 с уникальными идентификаторами узлов."""
    ids = {node: f"n{i}" for i, node in enumerate(graph)}
    lines = ["direction: right"]
    lines.extend(f"{ids[node]}: {json.dumps(str(node))}" for node in graph)
    lines.extend(f"{ids[node]} -> {ids[child]}"
                 for node, children in graph.items() for child in children)
    return "\n".join(lines) + "\n"


def dot_source(graph):
    """Представить те же узлы и рёбра для PNG-экспорта через Graphviz."""
    ids = {node: f"n{i}" for i, node in enumerate(graph)}
    lines = ["digraph dependencies {", "  rankdir=LR;",
             '  node [shape=box, style=rounded, fontname="Helvetica"];']
    for node in graph:
        lines.append(f"  {ids[node]} [label={json.dumps(str(node))}];")
    lines.extend(f"  {ids[node]} -> {ids[child]};"
                 for node, children in graph.items() for child in children)
    return "\n".join([*lines, "}", ""])


def tree_lines(root, graph):
    """Напечатать общий узел повторно, разворачивая его ветви один раз."""
    pending = [(root, "", "", frozenset())]
    seen = set()
    while pending:
        node, prefix, branch, ancestors = pending.pop()
        label = f"{prefix}{branch}{node}"
        if node in ancestors:
            yield f"{label} [cycle]"
            continue
        if node in seen:
            yield f"{label} [seen]"
            continue
        yield label
        seen.add(node)
        children = graph[node]
        if branch:
            prefix += "|   " if branch == "|-- " else "    "
        path = ancestors | {node}
        for index in reversed(range(len(children))):
            connector = "`-- " if index == len(children) - 1 else "|-- "
            pending.append((children[index], prefix, connector, path))


def render_png(d2_path, output, graph):
    """Сохранить PNG через D2 или, при его отсутствии, через Graphviz."""
    d2 = shutil.which("d2")
    dot = shutil.which("dot")
    if not (d2 or dot):
        raise ValueError("Для экспорта PNG установите D2 или Graphviz (dot)")
    with TemporaryDirectory(dir=output.parent) as temp:
        image = Path(temp) / "graph.png"
        if d2:
            subprocess.run([d2, str(d2_path), str(image)], check=True)
        else:
            subprocess.run([dot, "-Tpng", "-o", str(image)], check=True,
                           input=dot_source(graph), text=True)
        image.replace(output)


def main():
    """Построить и сохранить граф для заданной конфигурации."""
    parser = config_parser("Визуализация зависимостей")
    try:
        config = load_config(parser.parse_args().config)
        root, graph = dependency_graph(config)
        config.output.parent.mkdir(parents=True, exist_ok=True)
        source = config.output.with_suffix(".d2")
        source.write_text(d2_source(graph), encoding="utf-8")
        render_png(source, config.output, graph)
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.exit(2, f"Ошибка: {exc}\n")
    print(f"D2: {source}\nPNG: {config.output}")
    if config.ascii_tree:
        print("\n".join(tree_lines(root, graph)))


if __name__ == "__main__":
    main()
