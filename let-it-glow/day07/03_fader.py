# Activity 3 – the slider is a dimmer (Ctrl+C to stop)
# Wiring: slider straddles the two joined breadboards.
#   single front leg -> GND (pin 28), top-left leg -> 3V3 OUT (pin 36, NOT the
#   red rail: that is 5 V since Day 6), top-right leg -> GP28 / ADC2 (pin 34).
# Day 6 LED 1 still on GP2 (data), with 5 V and GND from the rails.
from machine import ADC, Pin
from neopixel import NeoPixel
import time

potentiometer = ADC(Pin(28))
GRBled = NeoPixel(Pin(2), 1)

while True:
    analoguereading = potentiometer.read_u16()
    # Scale 0-65535 down to 0-255: multiply by 255/65535, then round to a whole number
    GRBvalue = round(analoguereading * (255 / 65535))
    print("Analogue:", analoguereading, " LED value:", GRBvalue)
    GRBled.fill((0, 0, GRBvalue))     # blue, from off to full
    GRBled.write()
    time.sleep(0.1)
