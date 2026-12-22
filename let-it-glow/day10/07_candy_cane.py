# Extra – a candy-cane chase: red, white, red, white... marching along (BOOTSEL or Ctrl+C to stop)
# Modulo again, but with a moving offset: (led + step) % 4 changes every frame,
# so the pattern shifts one LED along each time.
# Wiring: everything from Day 9 is out. Strand wires, left to right:
#   striped (5V) -> VBUS (pin 40), middle (DIN) -> GP2 (pin 4), right (GND) -> GND (pin 3).
# Colours wrong? Run 00_colour_order.py to find your strand's ORDER.
from machine import Pin
from neopixel import NeoPixel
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
RED = (40, 0, 0)
WHITE = (20, 20, 20)

strand = NeoPixel(Pin(2), LEDcount)
strand.ORDER = (2, 1, 0, 3)  # my strand is BGR; delete this line if yours shows red without it

step = 0
try:
    while True:
        for led in range(LEDcount):
            strand[led] = RED if (led + step) % 4 < 2 else WHITE   # 2 red, 2 white
        strand.write()
        step = (step + 1) % 4
        pause(150)
except KeyboardInterrupt:
    strand.fill((0, 0, 0))
    strand.write()
    print("Stopped, strand off")
