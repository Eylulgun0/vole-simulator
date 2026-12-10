#Bellek ve program yukleyici İskeleti
class Memory:
    def __init__(self):
        self.cells=[0] * 256
    def _check_addr(self,addr):
        if not (0<= addr <= 255):
            raise ValueError(f"Gecersiz adress: {addr}")
    def read(self, addr):
        self._check_addr(addr)
        return self.cells[addr]

    def write(self, addr, value):
        self._check_addr(addr)
        self.cells[addr] = value & 0xFF
