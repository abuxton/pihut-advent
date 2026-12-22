# Activity 4 – the slider sets the flash speed, random colours (Ctrl+C to stop)
# WARNING: fast flashing light, very fast at the low end of the slider.
# Wiring: slider straddles the two joined breadboards.
#   single front leg -> GND (pin 28), top-left leg -> 3V3 OUT (pin 36, NOT the
#   red rail: that is 5 V since Day 6), top-right leg -> GP28 / ADC2 (pin 34).
# Day 6 LED 1 still on GP2 (data), with 5 V and GND from the rails.
from machine import ADC, Pin
from neopixel import NeoPixel
import time
import random

potentiometer = ADC(Pin(28))
GRBled = NeoPixel(Pin(2), 1)
flash = 0

try:
    while True:
        flash = potentiometer.read_u16() / 65000   # about 0 to 1 second
        g = random.randint(0, 255)
        r = random.randint(0, 255)
        b = random.randint(0, 255)
        GRBled.fill((g, r, b))
        GRBled.write()
        time.sleep(flash)
except KeyboardInterrupt:
    GRBled.fill((0, 0, 0))
    GRBled.write()
    print("Stopped, LED off")
