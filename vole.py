import argparse
from memory import Memory
from cpu import CPU

parser = argparse.ArgumentParser()
parser.add_argument("filename")
parser.add_argument("--trace", action="store_true")
parser.add_argument("--start", default="00")

args = parser.parse_args()

memory = Memory()
errors = memory.load_program(args.filename)

if errors:
    for error in errors:
        print(error)
    raise SystemExit(1)

try:
    if len(args.start) != 2 or any(c not in "0123456789ABCDEFabcdef" for c in args.start):
        raise ValueError

    start_address = int(args.start, 16)


except ValueError:
    print("Geçersiz başlangıç adresi")
    raise SystemExit(1)

if not (0 <= start_address <= 255):
    print("Başlangıç adresi bellek sınırları dışında")
    raise SystemExit(1)
cpu = CPU(memory)
cpu.PC = start_address
cpu.trace_enabled = args.trace

initial_memory = memory.cells.copy()

cpu.run()


print("\nOUTPUT")
for output in cpu.outputs:
    print(output)

if args.trace:
    print("\nTRACE")
    for line in cpu.trace_lines:
        print(line)

print("\nFINAL STATE")
print(f"Stop reason: {cpu.halt_reason}")

print(f"PC: {cpu.PC:02X}")

print("\nREGISTERS")
for i in range(16):
    print(f"R{i:X}: {cpu.registers[i]:02X}")

print("\nCHANGED MEMORY")
for i in range(256):
    if memory.cells[i] != initial_memory[i]:
        print(f"{i:02X}: {memory.cells[i]:02X}")