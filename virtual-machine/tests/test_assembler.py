"""Tests for assembly parsing and the specification examples."""

import unittest
from pathlib import Path

from assembler import parse_source
from machine_code import encode

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class AssemblerTest(unittest.TestCase):
    """Check fields and source validation for the assembler."""

    def test_specification_fields(self):
        """Match every field in the four instructions from the assignment."""
        with (EXAMPLES / "specification.asm").open(
            encoding="utf-8"
        ) as source:
            program = parse_source(source)
        self.assertEqual(
            [instruction.fields for instruction in program],
            [(9, 487, 5), (24, 7, 124, 1), (12, 22, 24), (8, 45, 30, 21, 455)],
        )

    def test_comments_case_and_hexadecimal(self):
        """Read hexadecimal operands, mixed case, and inline comments."""
        program = parse_source(["# comment", "", "LOAD 0x1e7, R5 # comment"])
        self.assertEqual(
            [instruction.fields for instruction in program], [(9, 487, 5)]
        )

    def test_specification_bytes(self):
        """Match every encoded byte and each instruction's length."""
        with (EXAMPLES / "specification.asm").open(
            encoding="utf-8"
        ) as source:
            program = parse_source(source)
        self.assertEqual(
            [encode(instruction) for instruction in program],
            [
                bytes.fromhex("E9 3C 00 80 02"),
                bytes.fromhex("F8 F0 09"),
                bytes.fromhex("CC 62"),
                bytes.fromhex("A8 85 AF C7 01"),
            ],
        )

    def test_invalid_source(self):
        """Report line numbers for invalid commands and operands."""
        for line in (
            "unknown r1",
            "load 1",
            "load -1, r1",
            "load 0x4000000, r1",
            "load 1, r32",
            "load 1, 5",
            "read r0, 512, r1",
            "write r1, ",
        ):
            with self.subTest(line=line):
                with self.assertRaisesRegex(ValueError, "строка 2:"):
                    parse_source(["", line])
