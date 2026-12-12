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
    exit()
try:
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