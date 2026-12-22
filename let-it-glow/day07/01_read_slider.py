# Activity 1 – read the slider (Ctrl+C to stop)
# Wiring: slider straddles the two joined breadboards.
#   single front leg -> GND (pin 28), top-left leg -> 3V3 OUT (pin 36, NOT the
#   red rail: that is 5 V since Day 6), top-right leg -> GP28 / ADC2 (pin 34).
# Day 6 LED 1 still on GP2 (data), with 5 V and GND from the rails.
from machine import ADC, Pin
import time

potentiometer = ADC(Pin(28))  # GP28 is one of the Pico's three analogue (ADC) pins

while True:
    print(potentiometer.read_u16())   # 0 at one end up to 65535 at the other
    time.sleep(0.3)
