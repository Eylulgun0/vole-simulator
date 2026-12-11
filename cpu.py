# CPU çekirdeği: yazmaçlar, PC, IR, getir-çöz-yürüt döngüsü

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

if __name__== "__main__":
    c = CPU()
    print(c.registers)
    print(c.pc)
