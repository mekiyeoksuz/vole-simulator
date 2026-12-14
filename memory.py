class Memory:
    def __init__(self):
        self.cells = [0] * 256

    def read(self, address):
        if not 0 <= address < 256:
            raise ValueError("Geçersiz bellek adresi")
        return self.cells[address]

    def write(self, address, value):
        if not 0 <= address < 256:
            raise ValueError("Geçersiz bellek adresi")
        self.cells[address] = value

    
    def load_program(self, filename):
        errors = []

        try:
            with open(filename, "r") as file:
                lines = file.readlines()
        except OSError:
            return ["Program dosyası açılamadı"]

        for line_number, line in enumerate(lines, start=1):
            line = line.strip()

            if not line or line.startswith(";"):
                continue

            parts = line.split(":")

            if len(parts) != 2:
                errors.append(f"Satır {line_number}: Geçersiz satır")
                continue

            try:
                address = int(parts[0].strip(), 16)
            except ValueError:
                errors.append(f"Satır {line_number}: Geçersiz adres")
                continue

            value = parts[1].split(";")[0].strip()

            if not (0 <= address <= 255):
                errors.append(f"Satır {line_number}: Adres aralık dışında")
                continue

            if len(value) not in (2, 4):
                errors.append(f"Satır {line_number}: Geçersiz veri uzunluğu")
                continue

            if any(c not in "0123456789ABCDEFabcdef" for c in value):
                errors.append(f"Satır {line_number}: Geçersiz onaltılık veri")
                continue

            number = int(value, 16)

            if len(value) == 2:
                self.cells[address] = number
            else:
                if address >= 255:
                    errors.append(f"Satır {line_number}: Veri bellek sınırını aşıyor")
                    continue

                self.cells[address] = int(value[:2], 16)
                self.cells[address + 1] = int(value[2:], 16)

        if errors:
            self.clear()


        return errors

    def clear(self):
        self.cells = [0] * 256
