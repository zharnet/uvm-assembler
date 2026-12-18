import re
from dataclasses import dataclass


REG = r"r([0-7])"
NUM = r"([0-9]+)"
SYNTAX = (
    (3, rf"{REG}\s*=\s*{NUM}"),
    (5, rf"{REG}\s*=\s*mem\[\s*{REG}\s*\]"),
    (1, rf"mem\[\s*{NUM}\s*\]\s*=\s*{REG}"),
    (6, rf"mem\[\s*{REG}\s*\+\s*{NUM}\s*\]"
        rf"\s*=\s*bitreverse\(\s*{REG}\s*\)"),
)
FIELDS = {3: (3, 15), 5: (3, 3), 1: (3, 17), 6: (3, 15, 3)}
SIZE = 3


@dataclass(frozen=True)
class Instruction:
    opcode: int
    fields: tuple


def parse_line(line):
    for opcode, pattern in SYNTAX:
        match = re.fullmatch(pattern, line)
        if match:
            values = tuple(map(int, match.groups()))
            if opcode in (5, 1, 6):
                values = values[::-1]
            command = Instruction(opcode, values)
            validate(command)
            return command
    raise ValueError(f"неизвестная команда: {line}")


def parse(source):
    commands = []
    for number, line in enumerate(source.splitlines(), start=1):
        line = line.partition("#")[0].strip()
        if line:
            try:
                commands.append(parse_line(line))
            except ValueError as exc:
                raise ValueError(f"Строка {number}: {exc}") from exc
    return commands


def validate(command):
    widths = FIELDS.get(command.opcode)
    if widths is None or len(widths) != len(command.fields):
        raise ValueError(f"неверная команда: {command}")
    for name, value, width in zip("BCD", command.fields, widths):
        if not 0 <= value < 1 << width:
            raise ValueError(f"поле {name} вне диапазона 0..{(1 << width)-1}")


def encode(command):
    validate(command)
    word, shift = command.opcode, 3
    for value, width in zip(command.fields, FIELDS[command.opcode]):
        word |= value << shift
        shift += width
    return word.to_bytes(SIZE, "little")


def decode(data):
    if len(data) != SIZE:
        raise ValueError("неполная машинная команда")
    word = int.from_bytes(data, "little")
    opcode, word = word & 7, word >> 3
    if opcode not in FIELDS:
        raise ValueError(f"неизвестный код операции {opcode}")
    fields = []
    for width in FIELDS[opcode]:
        fields.append(word & ((1 << width) - 1))
        word >>= width
    if word:
        raise ValueError("ненулевые зарезервированные биты")
    return Instruction(opcode, tuple(fields))
