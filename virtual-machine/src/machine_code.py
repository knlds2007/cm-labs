"""Encode and decode little-endian virtual machine instructions."""

from instructions import (
    OPCODE_BITS,
    SPECS_BY_OPCODE,
    Instruction,
    InstructionSpec,
)

OPCODE_MASK = (1 << OPCODE_BITS) - 1


def encode(instruction: Instruction) -> bytes:
    """Pack the opcode and operands into the instruction's byte sequence."""
    spec = instruction.spec
    word = spec.opcode
    shift = OPCODE_BITS
    for operand, kind in zip(instruction.operands, spec.operands):
        word |= operand << shift
        shift += kind.value
    return word.to_bytes(spec.size, "little")


def spec_from_byte(first_byte: int) -> InstructionSpec:
    """Find the instruction layout using the first byte."""
    opcode = first_byte & OPCODE_MASK
    try:
        return SPECS_BY_OPCODE[opcode]
    except KeyError:
        raise ValueError(f"неизвестный код операции {opcode}") from None


def decode(data: bytes, spec: InstructionSpec) -> Instruction:
    """Unpack the operands using the layout identified from the first byte."""
    word = int.from_bytes(data, "little") >> OPCODE_BITS
    operands = []
    for kind in spec.operands:
        mask = (1 << kind.value) - 1
        operands.append(word & mask)
        word >>= kind.value
    if word:
        raise ValueError("ненулевые биты заполнения команды")
    return Instruction(spec, tuple(operands))
