# Guide 3 – a bright pulse runs down a dim red strand (BOOTSEL or Ctrl+C to stop)
# range(start, stop, step): range(255, 10, -1) counts DOWN from 255 to 11.
# Set PULSE_WHITE = True for the guide's white-pulse version.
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

GPIOnumber = 2
LEDcount = 15
PULSE_WHITE = False
DIM_RED = (10, 0, 0)

strand = NeoPixel(Pin(GPIOnumber), LEDcount)
strand.ORDER = (2, 1, 0, 3)  # my strand is BGR; delete this line if yours shows red without it

strand.fill(DIM_RED)
strand.write()
try:
    while True:
        for led in range(LEDcount):
            for i in range(255, 10, -1):              # bright, fading to dim
                strand[led] = (i, i, i) if PULSE_WHITE else (i, 0, 0)
                strand.write()
                pause(1)
            strand[led] = DIM_RED                      # back to the base colour
            strand.write()
except KeyboardInterrupt:
    strand.fill((0, 0, 0))
    strand.write()
    print("Stopped, strand off")
