# Vole CLI ve cikti modulu iskeleti
import argparse
from memory import Memory
#from cpu import CPU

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

def op_jump_gt( cpu, memory, r, s, t):
    if cpu.registers[r] > cpu.registers[0]:
        cpu.pc = (s << 4) | t

def op_jump_lt(cpu, memory, r, s, t):
    if cpu.registers[r] < cpu.registers[0]:
        cpu.pc = (s << 4) | t

def op_output(cpu, memory, r,s, t):
    mode = (s << 4) | t
    val = cpu.registers[r]
    if mode == 0x00:
        cpu.outputs.append(str(val))
    elif mode == 0x01:
        signed_val = val - 256 if val >= 128 else val
        cpu.outputs.append(str(signed_val))
    elif mode == 0x02:
        cpu.outputs.append(chr(val))

def parse_args():
    parser = argparse.ArgumentParser(description="Vole Makinesi Simulatoru")
    parser.add_argument("program_file", help="Yuklenecek program dosyasi")
    parser.add_argument("--start",default="00", help="Baslangic adresi (hex)")
    parser.add_argument("--trace", action="store_true", help="Adim adim  izleme")
    return parser.parse_args()