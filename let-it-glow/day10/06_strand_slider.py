# Guide 6 – slide the lights up and down the strand (BOOTSEL or Ctrl+C to stop)
# 65535 / 15 = 4369, so every 4369 of slider reading lights one more LED.
# Set RANDOM = True for the guide's twinkling random-colour version (FLASHING).
# Wiring: everything from Day 9 is out. Strand wires, left to right:
#   striped (5V) -> VBUS (pin 40), middle (DIN) -> GP2 (pin 4), right (GND) -> GND (pin 3).
# Slider (as Day 7): front leg -> GND (pin 28), top-left -> 3V3 OUT (pin 36), top-right -> GP28 (pin 34).
# Colours wrong? Run 00_colour_order.py to find your strand's ORDER.
from machine import ADC, Pin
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

GPIOnumber = 2
LEDcount = 15
RANDOM = False

strand = NeoPixel(Pin(GPIOnumber), LEDcount)
strand.ORDER = (2, 1, 0, 3)  # my strand is BGR; delete this line if yours shows red without it
potentiometer = ADC(Pin(28))
LEDdivision = 65535 / LEDcount

try:
    while True:
        reading = round(potentiometer.read_u16() / LEDdivision)
        if RANDOM:
            colour = (random.randint(0, 50), random.randint(0, 50), random.randint(0, 50))
        else:
            colour = (0, 0, 50)
        for ledon in range(reading):                 # these are on
            strand[ledon] = colour
        for ledoff in range(reading, LEDcount, 1):   # start, stop, step: the rest are off
            strand[ledoff] = (0, 0, 0)
        strand.write()
        pause(100)
except KeyboardInterrupt:
    strand.fill((0, 0, 0))
    strand.write()
    print("Stopped, strand off")
