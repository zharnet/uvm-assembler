import argparse
from pathlib import Path

from assembler import encode, parse
from machine import Machine


def output_path(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def assemble(args):
    commands = parse(args.input.read_text(encoding="utf-8"))
    if args.ir:
        for command in commands:
            values = (command.opcode,) + command.fields
            print(", ".join(f"{key}={v}" for key, v in zip("ABCD", values)))
        return
    if args.output is None:
        raise ValueError("для двоичного выхода укажите --output")
    encoded = [encode(command) for command in commands]
    output_path(args.output).write_bytes(b"".join(encoded))
    print(f"Команд: {len(commands)}")
    if args.test:
        for data in encoded:
            print(", ".join(f"0x{value:02X}" for value in data))


def interpret(args):
    machine = Machine(args.input.read_bytes())
    machine.run()
    tree = machine.dump(*args.range)
    tree.write(output_path(args.output), encoding="utf-8", xml_declaration=True)


def main(argv=None):
    cli = argparse.ArgumentParser(description="Ассемблер и интерпретатор УВМ")
    sub = cli.add_subparsers(dest="command", required=True)
    asm = sub.add_parser("assemble", help="ассемблировать текст")
    vm = sub.add_parser("run", help="выполнить машинный код")
    for parser in (asm, vm):
        parser.add_argument("-i", "--input", required=True, type=Path)
        parser.add_argument("-o", "--output", required=parser is vm, type=Path)
    mode = asm.add_mutually_exclusive_group()
    mode.add_argument("--ir", action="store_true", help="показать поля команд")
    mode.add_argument("--test", action="store_true", help="показать байты")
    vm.add_argument("--range", nargs=2, required=True, type=int,
                    metavar=("START", "END"))
    args = cli.parse_args(argv)
    try:
        (assemble if args.command == "assemble" else interpret)(args)
    except (OSError, ValueError) as exc:
        cli.exit(1, f"Ошибка: {exc}\n")


if __name__ == "__main__":
    main()
