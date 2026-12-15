import float8
class CPU:

    MEMORY_SIZE = 256        #bellek 256 hücreden oluşuyor.
    MAX_STEPS = 1000         #program en fazla 1000 adım çalışabilir.

    def __init__(self, memory):
        
        self.memory = memory
        self.registers = [0] * 16       #16 tane yazmaç oluşturduk ve hepsinin başlangıç değerini 0 yaptık.
        self.PC = 0
        self.IR = "0000"
        self.halted = False
        self.steps = 0
        self.overflow = False
        self.trace_enabled = False
        self.outputs = []
        self.trace_lines = []
        self.halt_reason = ""
        self.current_pc = 0

    def fetch(self):
        
        first_byte = self.memory.read(self.PC)
        second_byte = self.memory.read((self.PC+1) % 256)
        self.IR = f"{first_byte:02X}{second_byte:02X}"       #2 baytı birleştirerek 4 basamaklı komut oluşturuyoruz.
        self.PC = (self.PC + 2) % 256

        return self.IR

    def decode(self):
        
        opcode = int(self.IR[0], 16)  #1.karakteri alır.
        r = int(self.IR[1], 16)       #2.karakteri alır.
        s = int(self.IR[2], 16)       #3.karakteri alır.
        t = int(self.IR[3], 16)       #4.karakteri alır.

        return opcode, r, s, t

    def execute(self, opcode, r, s, t):
        if opcode == 1:                 #LOAD komutu, bellekten veri okuma
            address = (s << 4) | t      #s değerini 4 bit sola kaydırır
            self.registers[r] = self.memory.read(address)

        elif opcode == 2:               #LOAD komutu
            value = (s << 4) | t
            self.registers[r] = value

        elif opcode == 3:               #STORE komutu,registerdeki veriyi belleğe yazar
            address = (s << 4) | t
            self.memory.write(address, self.registers[r])

        elif opcode == 4:                          #MOVE komutu,s registerindeki komutu t registerine kopyalar
            self.registers[t] = self.registers[s]
            
        elif opcode == 5:
            value_s = self.registers[s]
            value_t = self.registers[t]

            if value_s >= 128:         #Bilgisayar sayıları 8 bit olarak  saklıyor.
                value_s -= 256         #128 ve üzerindeki sayıları negatife çeviriyoruz.

            if value_t >= 128:
                value_t -= 256

            result = value_s + value_t
            self.overflow = result < -128 or result > 127    #Bu aralığın dışında taşma oluyor.
            self.registers[r] = result & 0xFF                #Sonucu 8 bit şeklinde saklıyor.

        elif opcode == 6:
            self.registers[r] = float8.add(self.registers[s], self.registers[t])  #Bu komut 8 bitlik kayan noktalı sayı biçiminde çalışıyor.
            
        elif opcode == 7:       #OR komutu
            self.registers[r] = self.registers[s] | self.registers[t]
            
        elif opcode == 8:       #AND komutu
            self.registers[r] = self.registers[s] & self.registers[t]
            
        elif opcode == 9:       #XOR komutu
            self.registers[r] = self.registers[s] ^ self.registers[t]
            
        elif opcode == 10:     #ROTATE 
            value = self.registers[r]
            count = t % 8               #8'e bölümünden kalan kadar döndürüyoruz.
            
            if count != 0:
                self.registers[r] = ((value >> count) | (value << (8 - count))) & 0xFF
                
        elif opcode == 11:     #JUMP komutu
            if self.registers[r] == self.registers[0]:
                self.PC = int(self.IR[2:4], 16)  #normal sıra yerine belirtilen adresten devam ediliyor. 
                
        elif opcode == 12:    #HALT komutu
            self.halted = True

        elif opcode == 13:  #D kısmı
            address = self.registers[s]
            self.registers[r] = self.memory.read(address)

        elif opcode == 14:  #E kısmı
            address = self.registers[s]
            self.memory.write(address, self.registers[r])

        elif opcode == 15:  #F kısmı
            value = self.registers[r]

            if t == 0:
                self.outputs.append(f"{value:02X}")

            elif t == 1:
                if value >= 128:
                    value -= 256
                self.outputs.append(str(value))               # t çıktının hangi türde gösterileceğini ifade ediyor.

            elif t == 2:
                self.outputs.append(chr(value))

            elif t == 3:
                self.outputs.append(str(float8.to_float(value)))

            else:
                 raise ValueError("Invalid output mode")      # geçersiz çıktı
        else:
            raise ValueError(f"INVALID OPCODE: {opcode}")     # tanımlanmamış opcode gelirse yine hata veriyor.

    def run(self):
        while not self.halted:

            if self.steps >= self.MAX_STEPS:
                self.halted = True
                self.halt_reason = "STEP LIMIT REACHED"       #durma nedeni kaydediliyor.
                self.current_pc = self.PC
                break

            self.steps += 1

            instruction_pc = self.PC
            self.current_pc = instruction_pc

            self.fetch()
            opcode, r, s, t = self.decode()

            description = self.disassemble(opcode, r, s, t)

            if opcode == 0:
                self.halted = True
                self.PC = instruction_pc
                self.halt_reason = f"INVALID INSTRUCTION at PC={instruction_pc:02X}"
                self.current_pc = instruction_pc

                if self.trace_enabled:
                    self.trace_lines.append(
                        f"{self.steps:04d} | PC={instruction_pc:02X} | IR={self.IR} | {description}"
                    )
                break

            self.overflow = False
            old_registers = self.registers.copy()
            old_pc = self.PC

            try:
                self.execute(opcode, r, s, t)

            except float8.FloatOverflow:
                self.halted = True
                self.PC = instruction_pc
                self.halt_reason = f"FLOAT OVERFLOW at PC={instruction_pc:02X}"
                self.current_pc = instruction_pc

            except ValueError as error:
                self.halted = True
                self.PC = instruction_pc
                self.halt_reason = f"INVALID INSTRUCTION at PC={instruction_pc:02X}: {error}"
                self.current_pc = instruction_pc


            if self.halted and opcode != 12:
                break
            if opcode == 12:

                self.halted = True
                self.PC = instruction_pc
                self.halt_reason = f"HALT at PC={instruction_pc:02X}"
                self.current_pc = instruction_pc

            pc_changed = self.PC != old_pc      # işlem öncesi ve işlem sonrası pc değerleri karşılaştırılıyor.
            changes = []                        

            for i in range(16):
                if old_registers[i] != self.registers[i]:
                    changes.append(
                        f"R{i:X}={self.registers[i]:02X}"
                    )

            changes_text = ", ".join(changes)

            if pc_changed:
                changes_text += f" | PC={self.PC:02X}"

            if self.overflow:
                changes_text += " | OVERFLOW"

            if self.trace_enabled:
                self.trace_lines.append(
                    f"{self.steps:04d} | PC={instruction_pc:02X} | IR={self.IR} | {description} | {changes_text}"
                )

    def disassemble(self, opcode, r, s, t):                  #trace çıktısında komutları anlaşılır bir şekilde göstermemizi sağlıyor.
        if opcode == 1:
            return f"LOAD R{r} FROM MEMORY[{s:X}{t:X}]"
        elif opcode == 2:
            return f"LOAD R{r} WITH {s:X}{t:X}"
        elif opcode == 3:
            return f"STORE R{r} TO MEMORY[{s:X}{t:X}]"
        elif opcode == 4:
            return f"MOVE R{t} = R{s}"
        elif opcode == 5:
            return f"ADD R{r} = R{s} + R{t}"
        elif opcode ==6:
            return f"FLOAT ADD R{r} = R{s} + R{t}"
        elif opcode == 7:
            return f"OR R{r} = R{s} OR R{t}"
        elif opcode == 8:
            return f"AND R{r} = R{s} AND R{t}"
        elif opcode == 9:
            return f"XOR R{r} = R{s} XOR R{t}"
        elif opcode == 10:
            return f"ROTATE R{r} RIGHT {t}"
        elif opcode == 11:
            return f"JUMP R{r} == R0 TO {self.IR[2:4]}"
        elif opcode == 12:
            return "HALT"
        elif opcode == 13:
              return f"LOAD INDIRECT R{r} FROM ADDRESS IN R{s}"
        elif opcode == 14:
              return f"STORE INDIRECT R{r} TO ADDRESS IN R{s}"
        elif opcode == 15:
              return f"OUTPUT R{r}, MODE {t:X}"
        else:
            return f"TANINMAYAN KOMUT: {opcode}"
            
    def trace(self, instruction_pc, instruction, description, changes):
        print(f"{self.steps:04d} | PC={instruction_pc:02X} | IR={instruction} | {description} | {changes}")
        