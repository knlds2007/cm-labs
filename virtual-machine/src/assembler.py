"""Translate variant 2 assembly source into instructions."""

import argparse
from collections.abc import Iterable
from pathlib import Path

from instructions import REGISTER, SPECS_BY_MNEMONIC, Instruction, OperandKind
from machine_code import encode


def parse_operand(text: str, kind: OperandKind) -> int:
    """Parse and validate a register index or an unsigned integer."""
    operand = text.strip().lower()
    if kind is REGISTER:
        if not operand.startswith("r") or not operand[1:].isdecimal():
            raise ValueError(f"ожидался регистр, получено {text.strip()!r}")
        operand = operand[1:]
    base = 16 if operand.startswith("0x") else 10
    try:
        value = int(operand, base)
    except ValueError:
        message = f"ожидалось целое число, получено {text.strip()!r}"
        raise ValueError(message) from None
    if not 0 <= value < 1 << kind.value:
        limit = (1 << kind.value) - 1
        raise ValueError(f"{text.strip()!r} вне диапазона 0..{limit}")
    return value


def parse_line(line: str) -> Instruction | None:
    """Parse one source line, skipping comments and blank lines."""
    parts = line.partition("#")[0].split(maxsplit=1)
    if not parts:
        return None

    mnemonic, *argument_text = parts
    spec = SPECS_BY_MNEMONIC.get(mnemonic.lower())
    if spec is None:
        raise ValueError(f"неизвестная команда {mnemonic!r}")
    arguments = argument_text[0].split(",") if argument_text else []
    operand_count = len(spec.operands)
    if len(arguments) != operand_count:
        raise ValueError(f"{spec.mnemonic}: нужно операндов {operand_count}")
    operands = tuple(
        parse_operand(argument, kind)
        for argument, kind in zip(arguments, spec.operands)
    )
    return Instruction(spec, operands)


def parse_source(lines: Iterable[str]) -> list[Instruction]:
    """Translate source lines and annotate errors with their line number."""
    program = []
    for line_number, line in enumerate(lines, start=1):
        try:
            instruction = parse_line(line)
        except ValueError as error:
            raise ValueError(f"строка {line_number}: {error}") from None
        if instruction is not None:
            program.append(instruction)
    return program


def main() -> None:
    """Assemble a source file and optionally display machine code."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ, вариант 2")
    parser.add_argument("source", type=Path, help="исходный файл")
    parser.add_argument("output", type=Path, help="путь к двоичному файлу")
    parser.add_argument("--test", action="store_true", help="показать байты")
    args = parser.parse_args()

    try:
        with args.source.open(encoding="utf-8") as source:
            program = parse_source(source)
        instructions = [encode(instruction) for instruction in program]
        binary = b"".join(instructions)
        args.output.write_bytes(binary)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    if args.test:
        for data in instructions:
            print(", ".join(f"0x{byte:02X}" for byte in data))
    print(f"Размер двоичного файла: {len(binary)} байт")


if __name__ == "__main__":
    main()
