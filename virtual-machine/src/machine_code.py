"""Encode virtual machine instructions as little-endian bytes."""

from instructions import OPCODE_BITS, Instruction


def encode(instruction: Instruction) -> bytes:
    """Pack the opcode and operands into the instruction's byte sequence."""
    spec = instruction.spec
    word = spec.opcode
    shift = OPCODE_BITS
    for operand, kind in zip(instruction.operands, spec.operands):
        word |= operand << shift
        shift += kind.value
    return word.to_bytes(spec.size, "little")
