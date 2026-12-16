import argparse
from memory import Memory
from cpu import CPU


# komut satırından program çalıştırmak için argüman ayrıştırıcı oluşturur.
parser = argparse.ArgumentParser()

# çalıştırılacak program dosyasının adı alınır
parser.add_argument("filename")

# trace seçeneği kullanılırsa programın çalışma adımları gösterilir
parser.add_argument("--trace", action="store_true")

# programın başlayacağı bellek adresi belirlenir. varsayılan adres 00'dır.
parser.add_argument("--start", default="00")

# kullanıcının girdiği komut satırı argümanları alınır.
args = parser.parse_args()

# bellek nesnesi oluşturulur.
memory = Memory()

# program dosyası belleğe yüklenir
errors = memory.load_program(args.filename)

# program yüklenirken hata oluşup oluşmadığı kontrol edilir
# oluşan hatalar ekrana yazdırılır
if errors:
    for error in errors:
        print(error)
    # hata varsa program sonlanır
    raise SystemExit(1)

# başlangıç adresinin geçerliliği kontrol edilir
# başlangıç adresinin iki hexadecimal karakterden oluşması kontrol edilir
try:
    if len(args.start) != 2 or any(c not in "0123456789ABCDEFabcdef" for c in args.start):
        raise ValueError

    # hexadecimal başlangıç adresi normal sayıya dönüştürülür
    start_address = int(args.start, 16)

# geçersiz bir adres girilirse hata mesajı gösterilir
except ValueError:
    print("Geçersiz başlangıç adresi")
    raise SystemExit(1)

# başlangıç adresinin 0-255 bellek aralığında olduğu kontrol edilir
if not (0 <= start_address <= 255):
    print("Başlangıç adresi bellek sınırları dışında")
    raise SystemExit(1)

# cpu nesnesi oluşturulur ve bellek nesnesi CPU'ya aktarılır
cpu = CPU(memory)

# cpu'nun program sayacı başlangıç adresine ayarlanır
cpu.PC = start_address

# trace seçeneğinin açık olup olmadığı CPU'ya bildirilir 
cpu.trace_enabled = args.trace

# program çalıştırılmadan önce belleğin kopyası alınır
# böylece program sonrasında değişen bellek hücreleri bulunabilir
initial_memory = memory.cells.copy()

# program CPU üzerinden çalıştırılır 
cpu.run()

# programın ürettiği çıktılar ekrana yazdırılır
print("\nOUTPUT")
for output in cpu.outputs:
    print(output)

# trace seçeneği açıksa çalışma adımları ekrana yazdırılır
if args.trace:
    print("\nTRACE")
    for line in cpu.trace_lines:
        print(line)

# programın son durumu ve durma nedeni gösterilir
print("\nFINAL STATE")
print(cpu.halt_reason)

# program sayacının son değeri hexadecimal olarak gösterilir
print(f"PC: {cpu.PC:02X}")

# cpu'nun 16 register'ının değerleri ekrana yazdırılır
print("\nREGISTERS")
for i in range(16):
    print(f"R{i:X}: {cpu.registers[i]:02X}")

# program çalıştıktan sonra değişen bellek hücreleri gösterilir
print("\nCHANGED MEMORY")
for i in range(256):
    if memory.cells[i] != initial_memory[i]:
        print(f"{i:02X}: {memory.cells[i]:02X}")