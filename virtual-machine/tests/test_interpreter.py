"""Tests for memory operations and instruction execution."""

import unittest
from pathlib import Path

from assembler import parse_source
from interpreter import VirtualMachine
from machine_code import encode

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def run_source(source):
    """Assemble and execute an iterable of assembly source lines."""
    program = b"".join(encode(item) for item in parse_source(source))
    machine = VirtualMachine(program)
    machine.run()
    return machine


class InterpreterTest(unittest.TestCase):
    """Check execution, unified memory, and decoding errors."""

    def test_copy_array(self):
        """Copy the source array and keep the original cells intact."""
        with (EXAMPLES / "copy_array.asm").open(encoding="utf-8") as source:
            machine = run_source(source)
        self.assertEqual(machine.dump(256, 258), {256: 17, 257: 0, 258: 1234})
        self.assertEqual(
            machine.dump(512, 515), {512: 17, 513: 0, 514: 1234, 515: 0}
        )

    def test_shared_memory(self):
        """Change the next instruction through a regular data write."""
        machine = run_source([
            "load 12, r1",
            "load 0x49, r2",
            "write r1, r2",
            "load 1, r3",
            "load 128, r4",
            "write r4, r3",
        ])
        self.assertEqual(machine.read_memory(128), 2)

    def test_bswap(self):
        """Reverse bytes using both offsets and reverse the result again."""
        with (EXAMPLES / "bswap.asm").open(encoding="utf-8") as source:
            machine = run_source(source)
        self.assertEqual(machine.read_memory(259), 0x01020304)
        self.assertEqual(
            machine.dump(517, 518), {517: 0x04030201, 518: 0x01020304}
        )

    def test_invalid_binary(self):
        """Identify malformed opcodes, short commands, and padding."""
        for data, message in (
            (b"\x00", "неизвестный код операции"),
            (b"\x09", "неполная команда"),
            (bytes.fromhex("CC E2"), "ненулевые биты заполнения"),
        ):
            with self.subTest(data=data):
                with self.assertRaisesRegex(ValueError, f"адрес 0: {message}"):
                    VirtualMachine(data).run()
