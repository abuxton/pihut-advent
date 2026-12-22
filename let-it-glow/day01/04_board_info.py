# Explore – what is this board?
import sys, os, gc, machine, ubinascii

print("Platform :", sys.platform)
print("MicroPy  :", sys.version)
print("Machine  :", os.uname().machine)
print("CPU freq :", machine.freq() // 1_000_000, "MHz")
print("Unique ID:", ubinascii.hexlify(machine.unique_id()).decode())
gc.collect()
print("Free RAM :", gc.mem_free(), "bytes")
s = os.statvfs("/")
print("Flash fs :", s[0] * s[3], "of", s[0] * s[2], "bytes free")
print("Files    :", os.listdir("/"))
