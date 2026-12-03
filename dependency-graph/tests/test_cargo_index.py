"""Проверки индекса Cargo и выбора версий без сетевых запросов."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from cargo_index import CargoIndex, Dependency, crate_path, read_release
from direct import format_dependency
from versions import parse_comparator, precedence, requirement_matches


class IndexTests(TestCase):
    """Индекс с несколькими выпусками и зависимостью с псевдонимом."""

    def test_cargo_paths(self):
        names = {"a": "1/a", "aB": "2/ab", "abc": "3/a/abc",
                 "My-Crate": "my/-c/my-crate"}
        for name, path in names.items():
            self.assertEqual(crate_path(name), path)

    def test_exact_and_compatible_version_from_file_url(self):
        with TemporaryDirectory() as temp:
            source = Path(temp)
            path = source / crate_path("crate")
            path.parent.mkdir(parents=True)
            records = [
                {
                    "name": "crate",
                    "vers": version,
                    "deps": [],
                    "yanked": yanked,
                }
                for version, yanked in (
                    ("1.0.0", False), ("1.2.0", False), ("1.3.0", True),
                    ("1.4.0-alpha", False), ("2.0.0", False),
                )
            ]
            path.write_text("\n".join(map(json.dumps, records)))
            index = CargoIndex(source.as_uri())
            self.assertTrue(index.exact("crate", "1.3.0").yanked)
            self.assertEqual(index.resolve(Dependency("crate", "^1")).version,
                             "1.2.0")
            with self.assertRaisesRegex(ValueError, "отсутствует"):
                index.exact("crate", "2.1.0")

    def test_renamed_target_dependency(self):
        release = read_release({"name": "crate", "vers": "2.0.0", "deps": [{
            "name": "alias", "package": "other", "req": "^1", "kind": "build",
            "optional": True, "target": "cfg(unix)",
        }]})
        self.assertEqual(format_dependency(release.dependencies[0]),
                         "other ^1 [build, optional, cfg(unix), alias=alias]")

    def test_requirement_syntax(self):
        cases = [
            ("0.0.3", "^0.0.3", True), ("0.0.4", "^0.0.3", False),
            ("0.2.3", "^0.2", True), ("0.3.0", "~0.2", False),
            ("1.2.9", "1.2.*", True), ("1.3.0", "1.2.*", False),
            ("1.2.3+meta", "=1.2.3", True), ("2.0.0", ">=1.2, <2", False),
            ("1.2.8", ">1.2", False), ("1.2.8", "<=1.2", True),
            ("1.0.0-beta.2", "^1.0.0-beta.1", True),
            ("1.0.1-beta.2", "^1.0.0-beta.1", False),
            ("1.0.0-beta.2", "*", False), ("1.5.0", "^1.0.0-beta.1", True),
        ]
        for version, requirement, matches in cases:
            with self.subTest(version=version, requirement=requirement):
                parts = tuple(map(parse_comparator, requirement.split(",")))
                result = requirement_matches(precedence(version), parts)
                self.assertEqual(result, matches)
