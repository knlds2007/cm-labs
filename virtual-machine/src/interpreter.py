"""Execute a binary program in the variant 2 virtual machine."""

import argparse
import json
from pathlib import Path

from instructions import BSWAP, LOAD, READ, REGISTER, WRITE, Instruction
from machine_code import decode, spec_from_byte

REGISTER_COUNT = 1 << REGISTER.value
WORD_BYTES = 4


class VirtualMachine:
    """Machine with 32 registers and shared instruction and data memory."""

    def __init__(self, program: bytes):
        """Load the program into memory starting at address zero."""
        self._memory = dict(enumerate(program))
        self._registers = [0] * REGISTER_COUNT
        self._program_size = len(program)

    def read_memory(self, address: int) -> int:
        """Read a cell, returning zero for an untouched address."""
        return self._memory.get(address, 0)

    def dump(self, start: int, end: int) -> dict[int, int]:
        """Return the cells in the inclusive address interval."""
        return {
            address: self.read_memory(address)
            for address in range(start, end + 1)
        }

    def run(self) -> None:
        """Fetch, decode and execute instructions until the program ends."""
        address = 0
        while address < self._program_size:
            try:
                instruction = self._fetch(address)
                self._execute(instruction)
            except ValueError as error:
                raise ValueError(f"адрес {address}: {error}") from None
            address += instruction.spec.size

    def _fetch(self, address: int) -> Instruction:
        """Decode an instruction from its current cells in shared memory."""
        spec = spec_from_byte(self.read_memory(address))
        stop = address + spec.size
        if stop > self._program_size:
            raise ValueError("неполная команда")
        try:
            data = bytes(
                self.read_memory(index) for index in range(address, stop)
            )
        except ValueError:
            message = "ячейка команды содержит число больше байта"
            raise ValueError(message) from None
        return decode(data, spec)

    def _execute(self, instruction: Instruction) -> None:
        """Apply the instruction's register or memory effect."""
        spec = instruction.spec
        if spec is LOAD:
            constant, target = instruction.operands
            self._registers[target] = constant
        elif spec is READ:
            target, offset, base = instruction.operands
            address = self._registers[base] + offset
            self._registers[target] = self.read_memory(address)
        elif spec is WRITE:
            target, source = instruction.operands
            self._memory[self._registers[target]] = self._registers[source]
        elif spec is BSWAP:
            target_offset, target, source, source_offset = instruction.operands
            source_address = self._registers[source] + source_offset
            target_address = self._registers[target] + target_offset
            value = self.read_memory(source_address)
            data = value.to_bytes(WORD_BYTES, "little")
            self._memory[target_address] = int.from_bytes(data, "big")
        else:
            raise ValueError(f"команда {spec.mnemonic} не поддерживается")


def parse_address(text: str) -> int:
    """Parse a nonnegative decimal or hexadecimal address."""
    base = 16 if text.lower().startswith("0x") else 10
    try:
        address = int(text, base)
    except ValueError:
        raise argparse.ArgumentTypeError(f"неверный адрес {text!r}") from None
    if address < 0:
        raise argparse.ArgumentTypeError("адрес должен быть неотрицательным")
    return address


def main() -> None:
    """Run the binary and write the requested memory range as JSON."""
    parser = argparse.ArgumentParser(
        description="Интерпретатор УВМ, вариант 2"
    )
    parser.add_argument("program", type=Path, help="двоичный файл программы")
    parser.add_argument("dump", type=Path, help="файл дампа JSON")
    parser.add_argument("start", type=parse_address, help="начало диапазона")
    parser.add_argument("end", type=parse_address, help="конец включительно")
    args = parser.parse_args()
    if args.start > args.end:
        parser.error("начало диапазона должно быть не больше конца")

    try:
        machine = VirtualMachine(args.program.read_bytes())
        machine.run()
        with args.dump.open("w", encoding="utf-8") as output:
            json.dump(machine.dump(args.start, args.end), output, indent=2)
            output.write("\n")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
