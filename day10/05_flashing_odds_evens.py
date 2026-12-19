# Guide 5 – flashing odds and evens: swap red and green twice a second
# (FLASHING, BOOTSEL or Ctrl+C to stop)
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
red = (50, 0, 0)
green = (0, 50, 0)

strand = NeoPixel(Pin(GPIOnumber), LEDcount)
strand.ORDER = (2, 1, 0, 3)  # my strand is BGR; delete this line if yours shows red without it

def paint(even_colour, odd_colour):
    for led in range(LEDcount):
        strand[led] = even_colour if led % 2 == 0 else odd_colour
    strand.write()

try:
    while True:
        paint(red, green)
        pause(500)
        paint(green, red)
        pause(500)
except KeyboardInterrupt:
    strand.fill((0, 0, 0))
    strand.write()
    print("Stopped, strand off")
