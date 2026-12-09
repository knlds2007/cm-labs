"""Instruction layouts for the variant 2 virtual machine."""

from dataclasses import dataclass
from enum import Enum

OPCODE_BITS = 5


class OperandKind(Enum):
    """Operand kinds with their encoded widths."""

    REGISTER = 5
    OFFSET = 9
    CONSTANT = 26


@dataclass(frozen=True)
class InstructionSpec:
    """Mnemonic, opcode, encoded size, and operands in field order."""

    mnemonic: str
    opcode: int
    size: int
    operands: tuple[OperandKind, ...]


@dataclass(frozen=True)
class Instruction:
    """Decoded instruction with operands in field order."""

    spec: InstructionSpec
    operands: tuple[int, ...]

    @property
    def fields(self) -> tuple[int, ...]:
        """Return the opcode followed by operands."""
        return (self.spec.opcode, *self.operands)


REGISTER = OperandKind.REGISTER
OFFSET = OperandKind.OFFSET
CONSTANT = OperandKind.CONSTANT

LOAD = InstructionSpec("load", 9, 5, (CONSTANT, REGISTER))
READ = InstructionSpec("read", 24, 3, (REGISTER, OFFSET, REGISTER))
WRITE = InstructionSpec("write", 12, 2, (REGISTER, REGISTER))
BSWAP = InstructionSpec("bswap", 8, 5, (OFFSET, REGISTER, REGISTER, OFFSET))

SPECS_BY_MNEMONIC = {
    spec.mnemonic: spec for spec in (LOAD, READ, WRITE, BSWAP)
}
SPECS_BY_OPCODE = {spec.opcode: spec for spec in SPECS_BY_MNEMONIC.values()}
