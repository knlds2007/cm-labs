"""Проверки шести параметров, ошибок YAML и разрешения путей."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import yaml

from config import ConfigError, load_config


class ConfigTests(TestCase):
    """Конфигурация первого этапа."""

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name).resolve() / "config.yaml"
        self.values = {
            "package": "itertools", "repository": "https://index.crates.io/",
            "test_mode": False, "version": "0.13.0", "output": "out/graph.png",
            "ascii_tree": True,
        }

    def load(self, **changes):
        """Записать временную конфигурацию и загрузить её."""
        self.path.write_text(yaml.safe_dump(self.values | changes))
        return load_config(self.path)

    def test_normalizes_urls_and_paths(self):
        config = self.load()
        self.assertEqual(config.repository, "https://index.crates.io")
        self.assertEqual(config.output, self.path.parent / "out" / "graph.png")

    def test_validates_each_field(self):
        for key, value in {
            "package": "../cargo", "repository": "not-a-url",
            "test_mode": "false", "version": "^1.0", "output": "graph.svg",
            "ascii_tree": "true",
        }.items():
            with self.subTest(key=key):
                with self.assertRaisesRegex(ConfigError, key):
                    self.load(**{key: value})

    def test_test_mode_requires_existing_file(self):
        with self.assertRaisesRegex(ConfigError, "файл не найден"):
            self.load(package="A", repository="graph.json", test_mode=True)
        graph = self.path.with_name("graph.json")
        graph.write_text('{"A": []}')
        config = self.load(
            package="A", repository="graph.json", test_mode=True
        )
        self.assertEqual(config.repository, str(graph))

    def test_file_index_uses_yaml_directory(self):
        index = self.path.parent / "index"
        index.mkdir()
        self.assertEqual(self.load(repository="file:index").repository,
                         index.as_uri())

    def test_rejects_missing_unknown_and_malformed_settings(self):
        with self.assertRaisesRegex(ConfigError, "лишний"):
            self.load(лишний=True)
        del self.values["version"]
        with self.assertRaisesRegex(ConfigError, "version"):
            self.load()
        self.path.write_text("package: [")
        with self.assertRaisesRegex(ConfigError, "YAML"):
            load_config(self.path)
