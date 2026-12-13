class CPU:

    MEMORY_SIZE = 256   #bellek 256 hücreden oluşuyor.
    MAX_STEPS = 1000    #program en fazla 1000 adım çalışabilir.

    def __init__(self, memory):
        
        self.memory = memory
        self.registers = [0] * 16  #16 tane yazmaç oluşturduk ve hepsinin başlangıç değerini 0 yaptık.
        self.PC = 0
        self.IR = "0000"
        self.halted = False
        self.steps = 0
        self.overflow = False
        self.trace_enabled = False

    def fetch(self):
        
        first_byte = self.memory.read(self.PC)
        second_byte = self.memory.read((self.PC+1) % 256)
        self.IR = f"{first_byte:02X}{second_byte:02X}"  #2 baytı birleştirerek 4 basamaklı komut oluşturuyoruz.
        self.PC = (self.PC + 2) % 256

        return self.IR

    def decode(self):
        
        opcode = int(self.IR[0], 16)  #1.karakteri alır.
        r = int(self.IR[1], 16)       #2.karakteri alır.
        s = int(self.IR[2], 16)       #3.karakteri alır.
        t = int(self.IR[3], 16)       #4.karakteri alır.

        return opcode, r, s, t

    def execute(self, opcode, r, s, t):
        
        if opcode == 4:
            self.registers[t] = self.registers[s]
        elif opcode == 5:
            value_s = self.registers[s]
            value_t = self.registers[t]

            if value_s >= 128:
                value_s -= 256

            if value_t >= 128:
                value_t -= 256

            result = value_s + value_t
            self.overflow = result < -128 or result > 127
            self.registers[r] = result & 0xFF
        elif opcode == 7:
            self.registers[r] = self.registers[s] | self.registers[t]
        elif opcode == 8:
            self.registers[r] = self.registers[s] & self.registers[t]
        elif opcode == 9:
            self.registers[r] = self.registers[s] ^ self.registers[t]
        elif opcode == 10:
            value = self.registers[r]
            count = t % 8
            
            if count != 0:
                self.registers[r] = ((value >> count) |(value << (8 - count))) & 0xFF
        elif opcode == 11:
            if self.registers[r] == self.registers[0]:
                self.PC = int(self.IR[2:4], 16)
        elif opcode == 12:
            self.halted = True
        else:
            pass

    def run(self):
        while not self.halted:
            self.steps += 1     #her tekrarda adım sayısını 1 arttır.

            if self.steps > self.MAX_STEPS:
                self.halted = True
                print("STEP LIMIT REACHED")   #1000 adım sınırına ulaşıldı.
                break

            instruction_pc = self.PC
            self.fetch()
            opcode, r, s, t = self.decode()

            if opcode == 0:
                print(f"INVALID INSTRUCTION at PC={instruction_pc:02X}")
                self.halted = True
                self.PC = instruction_pc
                break

            description = self.disassemble(opcode, r, s, t)
            self.overflow = False
            old_registers = self.registers.copy()
            self.execute(opcode, r, s, t)
            
            if self.halted:
                self.PC = instruction_pc
            
            changes =[]
            
            for i in range(16):
                if old_registers[i] != self.registers[i]:
                    changes.append(f"R{i:X}={self.registers[i]:02X}")
            changes_text = ", ".join(changes)
                    
            if self.overflow:
                changes_text += " | OVERFLOW"
                

            if self.trace_enabled:
                self.trace(instruction_pc, self.IR, description, changes_text)

    def disassemble(self, opcode, r, s, t):
        if opcode == 4:
            return f"MOVE R{t} = R{s}"
        elif opcode == 5:
            return f"ADD R{r} = R{s} + R{t}"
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
        else:
            return f"TANINMAYAN KOMUT: {opcode}"
            
    def trace(self, instruction_pc, instruction, description, changes):
        print(f"{self.steps:04d} | PC={instruction_pc:02X} | IR={instruction} | {description} | {changes}")
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        