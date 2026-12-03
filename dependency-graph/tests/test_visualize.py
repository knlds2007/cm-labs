"""Проверки общего узла, цикла и совпадения связей в экспорте."""

from unittest import TestCase

from visualize import d2_source, dot_source, tree_lines


class VisualizationTests(TestCase):
    """Экспорт сохраняет рёбра и оставляет деревья конечными."""

    graph = {"A": ("B", "C"), "B": ("C",), "C": ("A",)}

    def test_graph_formats(self):
        edges = ["n0 -> n1", "n0 -> n2", "n1 -> n2", "n2 -> n0"]
        for source in (d2_source(self.graph), dot_source(self.graph)):
            found = [line.strip().rstrip(";") for line in source.splitlines()
                     if "->" in line]
            self.assertEqual(found, edges)

    def test_ascii_cycle_and_shared_node(self):
        self.assertEqual(list(tree_lines("A", self.graph)), [
            "A", "|-- B", "|   `-- C", "|       `-- A [cycle]", "`-- C [seen]",
        ])
