import xml.etree.ElementTree as ET

from assembler import SIZE, decode


WORD_BITS = 32
MASK = (1 << WORD_BITS) - 1
ADDRESS_LIMIT = MASK + 0x7fff


def bitreverse(value):
    result = 0
    for _ in range(WORD_BITS):
        result = (result << 1) | (value & 1)
        value >>= 1
    return result


class Machine:
    def __init__(self, program):
        if len(program) % SIZE:
            raise ValueError("размер программы должен быть кратен трём")
        self.memory = dict(enumerate(program))
        self.program_size = len(program)
        self.registers = [0] * 8

    def read(self, address):
        return self.memory.get(address, 0)

    def execute(self, command):
        b, c, *rest = command.fields
        registers = self.registers
        if command.opcode == 3:
            registers[b] = c
        elif command.opcode == 5:
            registers[c] = self.read(registers[b])
        elif command.opcode == 1:
            self.memory[c] = registers[b]
        elif command.opcode == 6:
            self.memory[registers[rest[0]] + c] = bitreverse(registers[b])

    def run(self):
        for pc in range(0, self.program_size, SIZE):
            try:
                data = bytes(self.read(pc + offset) for offset in range(SIZE))
                self.execute(decode(data))
            except ValueError as exc:
                raise ValueError(f"Адрес команды {pc}: {exc}") from exc

    def dump(self, start, end):
        if not 0 <= start <= end <= ADDRESS_LIMIT:
            raise ValueError("неверный диапазон адресов")
        root = ET.Element("memory", start=str(start), end=str(end))
        for address in range(start, end + 1):
            cell = ET.SubElement(root, "cell", address=str(address))
            cell.text = str(self.read(address))
        ET.indent(root, space="  ")
        return ET.ElementTree(root)
