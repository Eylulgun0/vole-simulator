#Bellek ve program yukleyici İskeleti
class Memory:
    def __init__(self):
        self.cells=[0] * 256
        self.initial_cells = self.cells.copy()
    def _check_addr(self,addr):
        if not (0<= addr <= 255):
            raise ValueError(f"Gecersiz adress: {addr}")
    def read(self, addr):
        self._check_addr(addr)
        return self.cells[addr]

    def write(self, addr, value):
        self._check_addr(addr)
        self.cells[addr] = value & 0xFF
    def load_file(self, filename):
        self.cells=[0] * 256
        errors = []
        _HEX_CHARS =set("0123456789abcdefABCDEF")
        def _is_valid_hex(text: str) -> bool:
         return len(text) > 0 and all(ch in _HEX_CHARS for ch in text)
        try:
            with open(filename, 'r', encoding='utf-8-sig') as f:
             for line_num, raw_line in enumerate(f, start=1):
                line = raw_line.split(';')[0].strip()
                if not line:
                    continue
                if ':' not in line:
                    errors.append(f"satir {line_num}: ':' eksik")
                    continue
                addr_str, val_str = line.split(':', 1)
                addr_str = addr_str.strip()
                val_str= val_str.strip()

                if len(addr_str) != 2:
                    errors.append(f"satir {line_num}: Gecersiz adres uzunlugu")
                    continue

                try:
                    if addr_str.startswith('-') or val_str.startswith('-'):
                        raise ValueError("Negatif deger gecersiz")
                    if not _is_valid_hex(addr_str):
                        raise ValueError(f"Gecersiz hex adres: {addr_str}")
                    addr = int(addr_str, 16)

                    if len(val_str) == 2:
                        if not _is_valid_hex(val_str):
                            raise ValueError(f"Gecersiz hex deger: {val_str}")
                        self.write(addr, int(val_str, 16))
                    elif len(val_str) == 4:
                        if not _is_valid_hex(val_str):
                            raise ValueError(f"Gecersiz hex deger: {val_str}")
                        self.write(addr, int(val_str[:2], 16))
                        self.write(addr + 1, int(val_str[2:], 16))
                    else:
                        raise ValueError(f"Gecersiz deger uzunlugu: {val_str}")
                except ValueError as e:
                    errors.append(f"satir {line_num}: {e}")
        except FileNotFoundError:
            errors.append(f"Dosya bulunamadi: {filename}")
        except UnicodeDecodeError:
            errors.append("Dosya okunamadi: gecersiz karakter kodlamasi")
        except OSError as e:
            errors.append(f"Dosya okuma hatasi: {e}")
        if errors:
                    self.cells = [0]*256
                    self.initial_cells = self.cells.copy()
                    return errors
        self.initial_cells=self.cells.copy()
        return errors
    def changed_cells(self):
            changes=[]
            for addr in range(256):
                if self.cells[addr] !=self.initial_cells[addr]:
                    changes.append((addr, self.cells[addr]))
            return changes
    def __getitem__(self,addr):
        return self.read(addr)
    def __setitem__(self, addr,value):
        self.write(addr, value )
                         
           