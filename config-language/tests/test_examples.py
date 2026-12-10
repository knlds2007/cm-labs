"""Verify three domain examples through the public runner."""

import os
import subprocess
import sys
import unittest
from pathlib import Path

import yaml

PROJECT = Path(__file__).resolve().parents[1]
EXPECTED = {
    "monitoring": {
        "collector": {"timeout": 20, "ports": [80, 443, 9100]},
        "jobs": [{"id": 1, "interval": 15}, {"id": 2, "interval": 10}],
    },
    "greenhouse": {
        "watering": [6, 8, 18, 20],
        "sensors": [
            {"id": 101, "calibration": -2},
            {"id": 102, "calibration": 3},
        ],
    },
    "transport": {
        "route": [101, 102, 103, 104, 105, 106],
        "timetables": {
            "weekday": {"first": 6, "interval": 8},
            "weekend": {"first": 7, "interval": 9},
        },
    },
}


class ExampleTest(unittest.TestCase):
    """Compare example YAML documents with their expected values."""

    def test_examples(self) -> None:
        """Translate each file successfully with an empty stderr."""
        environment = os.environ | {"PYTHON": sys.executable}
        for name, value in EXPECTED.items():
            with self.subTest(example=name):
                result = subprocess.run(
                    [PROJECT / "run.sh", "-i", f"examples/{name}.cfg"],
                    cwd=PROJECT,
                    env=environment,
                    capture_output=True,
                    encoding="utf-8",
                    check=True,
                )
                self.assertEqual(result.stderr, "")
                self.assertEqual(yaml.safe_load(result.stdout), value)
