import unittest
from pathlib import Path

from assembler import decode, encode, parse
from machine import Machine


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def load(name):
    return parse((EXAMPLES / name).read_text(encoding="utf-8"))


def run(commands):
    machine = Machine(b"".join(map(encode, commands)))
    machine.run()
    return machine


class MachineTests(unittest.TestCase):
    def test_instruction_fields_and_bytes(self):
        expected = bytes.fromhex("c3 10 00 cd 01 00 31 7d 00 ee dc c0")
        commands = load("spec.asm")
        self.assertEqual([x.fields for x in commands],
                         [(0, 67), (1, 7), (6, 500), (5, 883, 6)])
        self.assertEqual(b"".join(map(encode, commands)), expected)
        actual = [decode(expected[i:i + 3]) for i in range(0, 12, 3)]
        self.assertEqual(actual, commands)

    def test_copy_and_dump(self):
        machine = run(load("copy.asm"))
        cells = machine.dump(1100, 1102).getroot().findall("cell")
        self.assertEqual([cell.text for cell in cells], ["15", "7", "12"])

    def test_bitreverse(self):
        self.assertEqual(run(load("alu.asm")).read(1002), 1 << 31)

    def test_unified_memory(self):
        machine = run(parse("r1 = 0\nr2 = mem[r1]"))
        self.assertEqual(machine.registers[2], 11)

    def test_bad_operand(self):
        with self.assertRaisesRegex(ValueError, "Строка 1"):
            parse("r0 = 32768")
