"""Проверки прямых и транзитивных предков с циклами и без."""

from pathlib import Path
from unittest import TestCase

from cargo_index import Package
from graph import read_test_graph
from reverse import reverse_dependencies

EXAMPLES = Path(__file__).resolve().parents[1] / "examples" / "test"


class ReverseTests(TestCase):
    """Обратный DFS сохраняет достижимость и исключает сам корень."""

    def test_chain(self):
        graph = read_test_graph(EXAMPLES / "chain.json")
        direct, transitive = reverse_dependencies(graph, Package("D"))
        self.assertEqual(list(map(str, direct)), ["B", "C"])
        self.assertEqual(list(map(str, transitive)), ["A"])

    def test_cycle(self):
        graph = read_test_graph(EXAMPLES / "cycle.json")
        direct, transitive = reverse_dependencies(graph, Package("A"))
        self.assertEqual(list(map(str, direct)), ["D"])
        self.assertEqual(list(map(str, transitive)), ["B", "C"])

    def test_isolated_package(self):
        graph = read_test_graph(EXAMPLES / "cycle.json")
        self.assertEqual(reverse_dependencies(graph, Package("E")), ([], []))
