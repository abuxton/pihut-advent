# Extra – cross-fade between the two LEDs (Ctrl+C to stop)
# Slide one way and LED 1 brightens while LED 2 dims; slide back and they swap.
# One of the project ideas at the end of the guide.
# Wiring: slider straddles the two joined breadboards.
#   single front leg -> GND (pin 28), top-left leg -> 3V3 OUT (pin 36, NOT the
#   red rail: that is 5 V since Day 6), top-right leg -> GP28 / ADC2 (pin 34).
# Day 6 LED 1 still on GP2 (data), with 5 V and GND from the rails.
# LED 2 data on GP5.
from machine import ADC, Pin
from neopixel import NeoPixel
import time

potentiometer = ADC(Pin(28))
led1 = NeoPixel(Pin(2), 1)
led2 = NeoPixel(Pin(5), 1)

try:
    while True:
        level = potentiometer.read_u16() * 255 // 65535
        led1.fill((0, level, 0))          # GRB order: second number is red
        led2.fill((0, 0, 255 - level))    # blue, the other way round
        led1.write()
        led2.write()
        time.sleep_ms(30)
except KeyboardInterrupt:
    for led in (led1, led2):
        led.fill((0, 0, 0))
        led.write()
    print("Stopped, both off")
