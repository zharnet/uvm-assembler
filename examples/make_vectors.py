from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BASE = 1000


def program(values):
    lines = ["# Заполняем исходный вектор."]
    for index, value in enumerate(values):
        lines += [f"r0 = {value}", f"mem[{BASE + index}] = r0"]
    lines += ["# Меняем значения на месте.", f"r2 = {BASE}"]
    for index in range(len(values)):
        lines += [f"r1 = {BASE + index}", "r0 = mem[r1]"]
        lines.append(f"mem[r2 + {index}] = bitreverse(r0)")
    return "\n".join(lines) + "\n"


def main():
    output = ROOT / "output"
    output.mkdir(exist_ok=True)
    for source in sorted((ROOT / "examples").glob("vector_*.txt")):
        values = list(map(int, source.read_text().split()))
        if len(values) != 10 or any(not 0 <= n < 32768 for n in values):
            raise ValueError(f"Нужно десять чисел от 0 до 32767: {source}")
        (output / (source.stem + ".asm")).write_text(
            program(values), encoding="utf-8"
        )


if __name__ == "__main__":
    main()
