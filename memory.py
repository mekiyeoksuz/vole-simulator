class Memory:
    def __init__(self):
        self.cells = [0] * 256

    def read(self, address):
        return self.cells[address]

    def write(self, address, value):
        self.cells[address] = value