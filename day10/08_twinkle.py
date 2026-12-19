# Extra – gentle twinkling fairy lights (BOOTSEL or Ctrl+C to stop)
# Each LED has its own brightness that fades down; now and then a random LED
# sparkles back up in a warm white. Slow and soft: not a disco.
# Wiring: everything from Day 9 is out. Strand wires, left to right:
#   striped (5V) -> VBUS (pin 40), middle (DIN) -> GP2 (pin 4), right (GND) -> GND (pin 3).
# Colours wrong? Run 00_colour_order.py to find your strand's ORDER.
from machine import Pin
from neopixel import NeoPixel
import random
import rp2
import time

def pause(ms):
    # Wait ms milliseconds, checking the Pico's BOOTSEL button every 10 ms.
    # Pressing it stops the script just like Ctrl+C: the except below tidies up.
    for _ in range(max(ms // 10, 1)):
        if rp2.bootsel_button():
            raise KeyboardInterrupt
        time.sleep_ms(min(ms, 10))

LEDcount = 15
WARM = (255, 140, 40)         # warm white, scaled down by each LED's level
MAX_LEVEL = 0.25              # 0 to 1: how bright a sparkle gets

strand = NeoPixel(Pin(2), LEDcount)
strand.ORDER = (2, 1, 0, 3)  # my strand is BGR; delete this line if yours shows red without it
level = [random.random() * MAX_LEVEL for _ in range(LEDcount)]   # a list, one per LED

try:
    while True:
        if random.randint(0, 3) == 0:                 # about 1 frame in 4
            level[random.randint(0, LEDcount - 1)] = MAX_LEVEL
        for led in range(LEDcount):
            level[led] = max(level[led] * 0.93, 0.01) # fade, but never fully out
            strand[led] = tuple(int(c * level[led]) for c in WARM)
        strand.write()
        pause(40)
except KeyboardInterrupt:
    strand.fill((0, 0, 0))
    strand.write()
    print("Stopped, strand off")
