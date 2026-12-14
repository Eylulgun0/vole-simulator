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
        print("LOAD ERRORS:")
        for err in errors:
            print(err)
        print(f"{len(errors)} error(s) found. Program not run.")
        return
    register_opcodes()
    cpu=CPU()
    start_str = args.start.strip()
    if len(start_str) !=2 or not all(ch in "0123456789abcdefABCDEF" for ch in start_str):
        print(f"Hata: Gecersiz --start adresi: '{args.start}' (00-FF arasi 2 basamakli hex olmali)")
        return
    cpu.pc = int(start_str,16)
    cpu.run(mem)
    if cpu.outputs:
        print("OUTPUT:")
        for out in cpu.outputs:
            print(f"  {out}")
    if args.trace:
        print("TRACE:")
        print("  STEP  PC  IR    INSTRUCTION            EFFECT")
        for line in cpu.trace:
            print(line)
    print("FINAL STATE:")
    print(f"{cpu.halt_reason} at PC={fmt_hex(cpu.pc)} after {cpu.step_count} steps")
    for i in range(16):
        end_char= "\n" if (i%8==7) else " "
        print(f"R{i:X}={fmt_hex(cpu.registers[i])}", end=end_char)
    changed = mem.changed_cells()
    if not changed:
        print("Changed memory: none")
    else:
        parts= [f"[{fmt_hex(addr)}]={fmt_hex(val)}" for addr,val in changed]
        print("Changed memory: " +" ".join(parts))
if __name__ == "__main__":
    main()


