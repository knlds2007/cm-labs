"""End-to-end tests for the three vector programs."""

import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

PROJECT = Path(__file__).resolve().parents[1]
SOURCE = PROJECT / "src"
EXAMPLES = PROJECT / "examples"
DESTINATION = 512
EXPECTED_VECTORS = {
    "vector_sequence": (
        0x01000000, 0x02000000, 0x03000000, 0x04000000,
        0x05000000, 0x06000000, 0x07000000, 0x08000000,
    ),
    "vector_patterns": (
        0x04030201, 0x03020100, 0x34120000, 0xFF000000,
        0x00800000, 0x00000001, 0x05040302, 0x00010203,
    ),
    "vector_boundaries": (
        0x00000000, 0xFFFFFF03, 0x80000000, 0x00010000,
        0x00000100, 0x01000001, 0xFF00FF00, 0x01010101,
    ),
}


class VectorTest(unittest.TestCase):
    """Compare interpreter JSON results with the expected vectors."""

    def test_vector_examples(self):
        """Assemble and execute all three examples through the CLI."""
        with TemporaryDirectory() as temporary:
            binary = Path(temporary) / "program.bin"
            dump = Path(temporary) / "dump.json"
            for name, vector in EXPECTED_VECTORS.items():
                with self.subTest(program=name):
                    source = EXAMPLES / f"{name}.asm"
                    end = DESTINATION + len(vector) - 1
                    subprocess.run(
                        [
                            sys.executable, SOURCE / "assembler.py",
                            source, binary,
                        ],
                        check=True,
                        capture_output=True,
                    )
                    subprocess.run(
                        [
                            sys.executable, SOURCE / "interpreter.py", binary,
                            dump, str(DESTINATION), str(end),
                        ],
                        check=True,
                        capture_output=True,
                    )
                    expected = {
                        str(address): value
                        for address, value in enumerate(vector, DESTINATION)
                    }
                    self.assertEqual(
                        json.loads(dump.read_text(encoding="utf-8")), expected
                    )
