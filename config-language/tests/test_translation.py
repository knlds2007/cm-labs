"""Check constant evaluation, YAML generation, and CLI errors."""

import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml

from translator import ConfigurationError, translate

MAIN = Path(__file__).resolve().parents[1] / "src" / "main.py"


class TranslationTest(unittest.TestCase):
    """Check translation results and source diagnostics."""

    def test_constants_and_arithmetic(self) -> None:
        """Use previously declared constants and left associativity."""
        source = """
            def Base_1 := 10
            def Earlier := ^{Base_1 - 2}
            begin
                left := ^{Earlier - 6 - 4};
                grouped := ^{Earlier - (6 - 4)};
                added := ^{Earlier + 3};
            end
        """
        self.assertEqual(
            yaml.safe_load(translate(source)),
            {"left": -2, "grouped": 6, "added": 11},
        )

    def test_concatenation(self) -> None:
        """Concatenate arrays without changing any input constant."""
        source = """
            def Original := array(1, begin step := 2; end)
            begin
                merged := ^{concat(Original, concat(array(), array(3)),
                                   array(^{1 + 3}))};
                original := ^{Original};
                empty := ^{concat(array(), array())};
            end
        """
        self.assertEqual(
            yaml.safe_load(translate(source)),
            {
                "merged": [1, {"step": 2}, 3, 4],
                "original": [1, {"step": 2}],
                "empty": [],
            },
        )

    def test_root_values(self) -> None:
        """Allow a scalar, an array, or a dictionary at the root."""
        for source, expected in (
            ("7 NB. скаляр", 7),
            ("array()", []),
            ("begin end", {}),
            ("^{2 + 3}", 5),
            ("begin yes := 1; true := 2; end", {"yes": 1, "true": 2}),
        ):
            with self.subTest(source=source):
                self.assertEqual(yaml.safe_load(translate(source)), expected)

    def test_diagnostics(self) -> None:
        """Locate syntax and evaluation errors in the source."""
        for source, message in (
            ("array(1,)", "синтаксическая ошибка"),
            ("^{missing}", "строка 1, столбец 3: неизвестная константа"),
            ("def a := ^{b} def b := 2 0", "неизвестная константа 'b'"),
            ("def a := 1 def a := 2 0", "повторное имя 'a'"),
            ("begin a := 1; a := 2; end", "повторное имя 'a'"),
            ("^{array() + 1}", "требует чисел"),
            ("^{concat(array(), 1)}", "требует массивы"),
        ):
            with self.subTest(source=source):
                with self.assertRaisesRegex(ConfigurationError, message):
                    translate(source)


class CliTest(unittest.TestCase):
    """Check stream separation and exit statuses through the CLI."""

    def test_bad_sources(self) -> None:
        """Write diagnostics to stderr and keep stdout empty."""
        with TemporaryDirectory() as temporary:
            path = Path(temporary) / "input.cfg"
            for content in (None, b"begin\n  amount := );\nend", b"\xff"):
                with self.subTest(content=content):
                    if content is not None:
                        path.write_bytes(content)
                    result = subprocess.run(
                        [sys.executable, MAIN, "--input", path],
                        capture_output=True,
                        encoding="utf-8",
                    )
                    self.assertEqual(result.returncode, 1)
                    self.assertEqual(result.stdout, "")
                    self.assertIn(str(path), result.stderr)
                    if content and content.startswith(b"begin"):
                        self.assertIn("строка 2", result.stderr)

    def test_required_input_flag(self) -> None:
        """Require the path to be provided with the input option."""
        result = subprocess.run(
            [sys.executable, MAIN], capture_output=True, encoding="utf-8"
        )
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("--input", result.stderr)
