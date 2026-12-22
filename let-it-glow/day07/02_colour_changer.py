# Activity 2 – the slider picks a colour: red, amber or green (Ctrl+C to stop)
# Wiring: slider straddles the two joined breadboards.
#   single front leg -> GND (pin 28), top-left leg -> 3V3 OUT (pin 36, NOT the
#   red rail: that is 5 V since Day 6), top-right leg -> GP28 / ADC2 (pin 34).
# Day 6 LED 1 still on GP2 (data), with 5 V and GND from the rails.
from machine import ADC, Pin
from neopixel import NeoPixel
import time

potentiometer = ADC(Pin(28))
GRBled = NeoPixel(Pin(2), 1)

# GRB order, as on Day 6: the first number is green, the second red
red = (0, 255, 0)
amber = (255, 175, 150)
green = (255, 0, 0)

while True:
    reading = potentiometer.read_u16()
    print(reading)
    if reading <= 20000:
        GRBled.fill(red)
    elif 20000 < reading < 40000:     # between the two: Python lets you chain < like maths
        GRBled.fill(amber)
    elif reading >= 40000:
        GRBled.fill(green)
    GRBled.write()
    time.sleep(0.1)
