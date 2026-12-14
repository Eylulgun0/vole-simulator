# CPU çekirdeği: yazmaçlar, PC, IR, getir-çöz-yürüt döngüsü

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

    def fetch(self, memory):
        high= memory[self.pc]
        low = memory[(self.pc + 1) % 256]
        self.ir = (high << 8) | low
        self.pc = (self.pc + 2) % 256

    def decode(self):
        op = (self.ir >> 12) & 0xF
        r = (self.ir >> 8) & 0xF
        s = (self.ir >> 4) & 0xF
        t = self.ir & 0xF
        return op, r, s, t 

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

def op_add_float(cpu, memory, r, s, t):
    try:
        cpu.registers[r] = float8_add(cpu.registers[s], cpu.registers[t])
    except ValueError:
        cpu.halted = True
        cpu.halt_reason = "FLOAT OVERFLOW"
        cpu.halt_address = (cpu.pc - 2 ) % 256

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

            
if __name__== "__main__":
    c = CPU()
    memory = [0] * 256
    # memory[0] = 0x20
    # memory[1] = 0x05
    # memory[2] = 0x21
    # memory[3] = 0x07
    # memory[4] = 0x52
    # memory[5] = 0x01
    # memory[6] = 0x32
    # memory[7] = 0x80
    # memory[8] = 0xF2
    # memory[9] = 0x01
    # memory[10] = 0xC0
    # memory[11] = 0X00
    
    # MOVE testi (4): R0'ı R1'e kopyala 
    # memory[0] = 0x20
    # memory[1] = 0x5A
    # memory[2] = 0x40
    # memory[3] = 0x01
    # memory[4] = 0xC0
    # memory[5] = 0x00
    # c.registers[0] = 0x5A

     # OR / AND / XOR testi (7, 8, 9) 
    # c.registers[1] = 0x3C
    # c.registers[2] = 0x0F
    # memory[0] = 0x70
    # memory[1] = 0x12
    # memory[2] = 0x83
    # memory[3] = 0x12
    # memory[4] = 0x94
    # memory[5] = 0x12
    # memory[6] = 0xC0
    # memory[7] = 0x00

     #ADD testi
    # c.registers[1] = 0x7F
    # c.registers[2] = 0x01
    # c.registers[3] = 0x05
    # c.registers[4] = 0x07
    # memory[0] = 0x55
    # memory[1] = 0x34
    # memory[2] = 0x50
    # memory[3] = 0x12
    # memory[4] = 0xC0
    # memory[5] = 0x00

     # JUMP testi
    # c.registers[0] = 0x05
    # c.registers[1] = 0x05
    # memory[0] = 0xB1
    # memory[1] = 0x06
    # memory[2] = 0xC0
    # memory[3] = 0x00
    # memory[6] = 0xC0
    # memory[7] = 0x00

    # ROTATE testi (A): 96 üç kez → D2, 01 bir kez → 80 
    # c.registers[1] = 0x96
    # c.registers[2] = 0x01
    # memory[0] = 0xA1
    # memory[1] = 0x03
    # memory[2] = 0xA2
    # memory[3] = 0x01
    # memory[4] = 0xC0
    # memory[5] = 0x00

    #FLOAT testi (6): 2½ + ⅛ = 2½, sonra 7.5 + 7.5 → FLOAT OVERFLOW 
    c.registers[1] = 0x6A
    c.registers[2] = 0x28
    c.registers[4] = 0x7F
    memory[0] = 0x60
    memory[1] = 0x12
    memory[2] = 0x63
    memory[3] = 0x44
    memory[4] = 0xC0
    memory[5] = 0x00

    c.run(memory)
    print(c.halt_reason, f"{c.halt_address:02X}", c.step_count, f"{c.registers[0]:02X}")