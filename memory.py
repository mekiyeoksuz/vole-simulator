class Memory:
    def __init__(self):
        self.cells = [0] * 256
         
        # bellek 256 hücreden oluşur
        # başlangıçta bütün hücrelerin değeri 0'dır.


    def read(self, address):
        if not 0 <= address < 256:
            raise ValueError("Geçersiz bellek adresi")

        # verilen adresin bellek sınırı içinde olup olmadığını kontrol eder
        # belirtilen adresteki veri döndürülür.


        return self.cells[address]


    def write(self, address, value):
        if not 0 <= address < 256:
            raise ValueError("Geçersiz bellek adresi")

        # yazma işlemi öncesinde adres geçerli mi diye kontrol eder.
        # verilen değer belirtilen bellek adresine yazılır.


        self.cells[address] = value

    
    def load_program(self, filename):
        errors = []

        # program yüklenirken oluşabilecek hatalar bu listede tutulur.



        # program dosyası açılır ve satırlar okunur

        try:
            with open(filename, "r") as file:
                lines = file.readlines()


        # dosya açılmazsa hata mesajı döndürür.

        except OSError:
            return ["Program dosyası açılamadı"]



        # dosyadaki satırlar tek tek kontrol edilir.


        for line_number, line in enumerate(lines, start=1):


            # satır başı ve sonu boşlukları temizler

            line = line.strip()


            # boş satırlar ve yorum satırları atlanır.

            if not line or line.startswith(";"):
                continue


            # satırdaki adres ve veri iki parçaya ayrılır.

            parts = line.split(":")


            # satırda iki parça yoksa hata eklenir.

            if len(parts) != 2:
                errors.append(f"Satır {line_number}: Geçersiz satır")
                continue


            # bellek adresi on altılık sayı (hexadecimal) sisteminde okunur.

            try:
                address = int(parts[0].strip(), 16)
            except ValueError:
                errors.append(f"Satır {line_number}: Geçersiz adres")
                continue


            value = parts[1].split(";")[0].strip()



            # adresin 0-255 arasında olup olmadığını kontrol eder.

            if not (0 <= address <= 255):
                errors.append(f"Satır {line_number}: Adres aralık dışında")
                continue



            # veri uzunluğu 2 veya 4 hexadecimal karakter olmalıdır.

            if len(value) not in (2, 4):
                errors.append(f"Satır {line_number}: Geçersiz veri uzunluğu")
                continue



            # verinin geçerli hexadecimal karakterlerden oluştuğu kontrol edilir

            if any(c not in "0123456789ABCDEFabcdef" for c in value):
                errors.append(f"Satır {line_number}: Geçersiz onaltılık veri")
                continue


            # hexadecimal veri normal sayıya dönüştürülür.

            number = int(value, 16)



            # veri 2 karakterliyse tek bellek hücresine yazılır.

            if len(value) == 2:
                self.cells[address] = number


            # veri 4 karakterliyse iki ayrı bellek hücresine yazılır.
            # iki hücreye yazma işleminin bellek sınırını aşması önlenir.

            else:
                if address >= 255:
                    errors.append(f"Satır {line_number}: Veri bellek sınırını aşıyor")
                    continue



                # ilk iki karakter ilk hücreye yazılır.

                self.cells[address] = int(value[:2], 16)


                # son iki karakter bir sonraki hücreye yazılır.

                self.cells[address + 1] = int(value[2:], 16)


        # herhangi bir hata oluşursa bellek temizlenir.

        if errors:
            self.clear()


        # oluşan hata listesi döndürülür.

        return errors

    def clear(self):
        self.cells = [0] * 256

        # bellekteki bütün hücreler tekrar 0 yapılır
