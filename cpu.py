# cpu.py - Vole makinesi simülatörünün CPU çekirdeği
# Sorumlu: Eylül Gün (Rol B)
#
# 16 yazmacı, PC'yi ve IR'yi tutar; getir-çöz-yürüt döngüsünü çalıştırır.
# Komutlar: 4, 5, 7, 8, 9, A, B, C. 6 komutu C'nin float8_add fonksiyonunu çağırır,
# 1, 2, 3, D, E, F komutları A tarafından vole.py içinde OPCODES'a eklenir.
# Her adım için --trace satırını (ters çevrilmiş komut ve EFFECT) üretir.

from float8 import float8_add
class CPU:
    def __init__(self):
        self.registers = [0] * 16
        self.pc = 0
        self.ir = 0
        self.step_count = 0 
        self.halted = False
        self.halt_reason = ""
        self.halt_address = 0
        self.outputs = []
        self.trace = []
        self.overflow = False

    # PC'deki iki baytı IR'ye alıp PC'yi 2 artırdığı
    def fetch(self, memory):
        high = memory[self.pc]
        low = memory[(self.pc + 1) % 256]
        self.ir = (high << 8) | low
        self.pc = (self.pc + 2) % 256

    # IR'yi dört onaltılık basamağa ayırdığı
    def decode(self):
        op = (self.ir >> 12) & 0xF
        r = (self.ir >> 8) & 0xF
        s = (self.ir >> 4) & 0xF
        t = self.ir & 0xF
        return op, r, s, t 
    
    # bir komutu çalıştırıp iz satırını oluşturduğu
    def step(self, memory):
        address = self.pc
        self.fetch(memory)
        op, r, s, t = self.decode()
        self.step_count += 1
        regs_before = self.registers.copy()
        mem_before = []
        for i in range(256):
            mem_before.append(memory[i])
        outputs_before = len(self.outputs)   
        if op == 0xC:
            self.halted = True
            self.halt_reason = "HALT"
            self.halt_address = address
        elif op in OPCODES:
            OPCODES[op](self, memory, r, s, t)
        elif op == 0x0:
            self.halted = True
            self.halt_reason = "INVALID INSTRUCTION"
            self.halt_address = address
        else:
            pass
        effects = []
        for i in range(16):
            if self.registers[i] != regs_before[i]:
                effects.append(f"R{i:X}={self.registers[i]:02X}")
        for i in range(256):
            if memory[i] != mem_before[i]:
                effects.append(f"[{i:02X}]={memory[i]:02X}")
        if len(self.outputs) > outputs_before:
            effects.append(f"output: {self.outputs[-1]}")
        if op == 0x5 and self.overflow:
            effects.append("(overflow)")
        if op == 0xB and self.pc != (address + 2) % 256:
            effects.append(f"PC={self.pc:02X}")
        effect = " ".join(effects)
        text = disassemble(op, r, s, t)
        line = f"  {self.step_count:>4} {address:02X} {self.ir:04X}  {text:<23}{effect}"
        self.trace.append(line.rstrip())

    # durana kadar ya da 1000 adıma kadar döndüğü
    def run(self, memory):
        while not self.halted and self.step_count < 1000:
            self.step(memory)
        if not self.halted:
            self.halted = True
            self.halt_reason = "STEP LIMIT REACHED"
            self.halt_address = self.pc

def op_move(cpu, memory, r, s, t):
    cpu.registers[t] = cpu.registers[s]  

def op_or(cpu, memory, r, s, t):
    cpu.registers[r] = cpu.registers[s] | cpu.registers[t]

def op_and(cpu, memory, r, s, t):
    cpu.registers[r] = cpu.registers[s] & cpu.registers[t]

def op_xor(cpu, memory, r, s, t):
    cpu.registers[r] = cpu.registers[s] ^ cpu.registers[t]

# taşma kuralı (aynı işaretli iki sayı, farklı işaretli sonuç)
def op_add_int(cpu, memory, r, s, t):
    a = cpu.registers[s]
    b = cpu.registers[t]
    result = (a + b) % 256
    cpu.registers[r] = result
    sign_a = (a >> 7) & 1
    sign_b = (b >> 7) & 1 
    sign_r = (result >> 7) & 1
    cpu.overflow = (sign_a == sign_b) and (sign_r != sign_a)
def op_jump(cpu, memory, r, s, t):
    xy = (s << 4) | t
    if cpu.registers[r] == cpu.registers[0]:
        cpu.pc = xy

def op_rotate(cpu, memory, r, s, t):
    value = cpu.registers[r]
    for i in range(t):
        bit = value & 1
        value = (value >> 1) | (bit <<7)
    cpu.registers[r] = value

# C'nin float8_add'ini çağırıp taşmada durdurduğu
def op_add_float(cpu, memory, r, s, t):
    try:
        cpu.registers[r] = float8_add(cpu.registers[s], cpu.registers[t])
    except ValueError:
        cpu.halted = True
        cpu.halt_reason = "FLOAT OVERFLOW"
        cpu.halt_address = (cpu.pc - 2 ) % 256

# komutu iz için metne çevirdiği
def disassemble(op, r, s, t):
    xy = (s << 4) | t
    if op == 0x1:
        return f"LOAD R{r:X} <- [{xy:02X}]"
    elif op == 0x2:
        return f"LOAD R{r:X} <- {xy:02X}"
    elif op == 0x3:
        return f"STORE [{xy:02X}] <- R{r:X}"
    elif op == 0x4:
        return f"MOVE R{t:X} <- R{s:X}"
    elif op == 0x5:
        return f"ADD R{r:X} <- R{s:X} + R{t:X}"
    elif op == 0x6:
        return f"ADDF R{r:X} <- R{s:X} + R{t:X}"
    elif op == 0x7:
        return f"OR R{r:X} <- R{s:X} | R{t:X}"
    elif op == 0x8:
        return f"AND R{r:X} <- R{s:X} & R{t:X}"
    elif op == 0x9:
        return f"XOR R{r:X} <- R{s:X} ^ R{t:X}"
    elif op == 0xA:
        return f"ROT R{r:X} {t}"
    elif op == 0xB:
        if r == 0:
            return f"JUMP {xy:02X}"
        return f"JUMP {xy:02X} if R{r:X} = R0"
    elif op == 0xC:
        return "HALT"
    elif op == 0xD:
        return f"LOAD R{r:X} <- [R{t:X}]"
    elif op == 0xE:
        return f"STORE [R{t:X}] <- R{r:X}"
    elif op == 0xF:
        modes = ["hex", "signed", "char", "float"]
        if t <= 3:
            return f"OUT R{r:X} as {modes[t]}"
        return f"OUT R{r:X} as ?"
    else:
        return "INVALID"
    
# işlem kodunu fonksiyonla eşleştirdiği, A'nın komutlarının vole.py'de eklendiği
OPCODES = {
    0x4: op_move,
    0x7: op_or,
    0x8: op_and,
    0x9: op_xor,
    0x5: op_add_int,
    0xB: op_jump,
    0xA: op_rotate,
    0x6: op_add_float,
}  

