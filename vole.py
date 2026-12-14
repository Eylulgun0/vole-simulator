# Vole CLI ve cikti modulu iskeleti
import argparse
from memory import Memory
from float8 import float8_to_value
from cpu import CPU, OPCODES

def fmt_hex(val , digits=2):
    return f"{val:0{digits}X}"

def op_load_mem(cpu, memory, r, s, t):
    addr = (s << 4) | t
    cpu.registers[r] = memory.read(addr)

def op_load_imm(cpu , memory, r, s, t):
    cpu.registers[r] = (s << 4) | t

def op_store(cpu, memory, r, s, t):
    addr = (s << 4) | t
    memory.write(addr, cpu.registers[r])

def op_indirect_load(cpu, memory, r, s, t):
    addr = cpu.registers[t]
    cpu.registers[r] = memory.read(addr)

def op_indirect_store(cpu, memory, r, s, t):
    addr = cpu.registers[t]
    memory.write(addr, cpu.registers[r])

def op_output(cpu, memory, r,s, t):
    mode = (s << 4) | t
    val = cpu.registers[r]
    if mode == 0x00:
        cpu.outputs.append(fmt_hex(val))
    elif mode == 0x01:
        signed_val = val - 256 if val >= 128 else val
        cpu.outputs.append(str(signed_val))
    elif mode == 0x02:
        cpu.outputs.append(chr(val))
    elif mode == 0x03: 
        cpu.outputs.append(str(float8_to_value(val)))

def parse_args():
    parser = argparse.ArgumentParser(description="Vole Makinesi Simulatoru")
    parser.add_argument("program_file", help="Yuklenecek program dosyasi")
    parser.add_argument("--start",default="00", help="Baslangic adresi (hex)")
    parser.add_argument("--trace", action="store_true", help="Adim adim  izleme")
    return parser.parse_args()
def register_opcodes():
    OPCODES[0x1]= op_load_mem
    OPCODES[0x2]= op_load_imm
    OPCODES[0x3]= op_store
    OPCODES[0xD]= op_indirect_load
    OPCODES[0xE]=op_indirect_store
    OPCODES[0xF]=op_output
def main():
    args=parse_args()
    mem=Memory()
    errors= mem.load_file(args.program_file)
    if errors:
        for err in errors:
            print(err)
        return
    register_opcodes()
    cpu=CPU()
    cpu.pc=int(args.start,16)
    trace_lines = []
    if args.trace:
        while not cpu.halted and cpu.step_count < 1000:
            prev_pc = cpu.pc
            cpu.step(mem)
            regs = " ".join(f"R{i:X}:{fmt_hex(cpu.registers[i])}" for i in range(16))
            trace_lines.append(f"[STEP{cpu.step_count}] PC={fmt_hex(prev_pc)} IR={fmt_hex(cpu.ir,4)} | {regs}")
        if not cpu.halted:
            cpu.halted = True
            cpu.halt_reason= "STEP LIMIT REACHED"
            cpu.halt_address= cpu.pc
    else:
        cpu.run(mem)
    for out in cpu.outputs:
        print(out)
    for line in trace_lines:
        print(line)
    print("\n=== FINAL STATE ===")
    print(f"PC: {fmt_hex(cpu.pc)} | Steps: {cpu.step_count} | Halt: {cpu.halt_reason} (at {fmt_hex(cpu.halt_address)})")
    print("Registers:")
    for i in range(16):
        end_char="\n" if (i%4==3) else " "
        print(f"R{i:X}: {fmt_hex(cpu.registers[i])}" , end=end_char)

    changed = mem.changed_cells()
    print("Changed memory cells:")
    if not changed:
        print(" (none)")
    else:
        for addr,val in changed:
            print(f" {fmt_hex(addr)}: {fmt_hex(val)}")
if __name__ == "__main__":
    main()


