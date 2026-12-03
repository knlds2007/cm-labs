"""Проверки обхода в глубину и тестового репозитория."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from cargo_index import Package
from config import load_config
from graph import dependency_graph, dfs, read_test_graph

EXAMPLES = Path(__file__).resolve().parents[1] / "examples" / "test"


class GraphTests(TestCase):
    """Каждый узел посещается один раз, даже при повторных и обратных рёбрах."""

    def test_depth_first_order_and_cycle(self):
        _, graph = dependency_graph(load_config(EXAMPLES / "cycle.yaml"))
        self.assertEqual(list(map(str, graph)), ["A", "B", "D", "C"])
        self.assertEqual(graph[Package("D")], (Package("A"),))
        self.assertEqual(graph[Package("C")], (Package("D"),))

    def test_long_chain_uses_no_recursion(self):
        size = 2000
        graph = dict(dfs([0], lambda i: (i + 1,) if i < size else ()))
        self.assertEqual(len(graph), size + 1)

    def test_bad_test_graph(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "graph.json"
            for data in ['{"A": ["B"]}', '{"A": "A"}', '{"a": []}']:
                path.write_text(data)
                with self.subTest(data=data), self.assertRaises(ValueError):
                    read_test_graph(path)
