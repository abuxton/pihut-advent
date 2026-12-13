# Extra – a dimmer that really goes OFF, and doesn't twitch (Ctrl+C to stop)
# Real sliders rarely read exactly 0 or 65535, and readings jitter. So:
#  1. average several readings to smooth the jitter
#  2. treat anything below LOW as 0 and above HIGH as full (a "dead zone")
# Run Activity 1, note what you get at each end, and set LOW and HIGH to suit.
# Wiring: slider straddles the two joined breadboards.
#   single front leg -> GND (pin 28), top-left leg -> 3V3 OUT (pin 36, NOT the
#   red rail: that is 5 V since Day 6), top-right leg -> GP28 / ADC2 (pin 34).
# Day 6 LED 1 still on GP2 (data), with 5 V and GND from the rails.
from machine import ADC, Pin
from neopixel import NeoPixel
import time

potentiometer = ADC(Pin(28))
led = NeoPixel(Pin(2), 1)
LOW = 1000                    # at or below this counts as the bottom
HIGH = 64500                  # at or above this counts as the top

def read_smooth(samples=8):
    total = 0
    for _ in range(samples):
        total += potentiometer.read_u16()
    return total // samples   # // is whole-number division

def to_0_255(reading):
    if reading <= LOW:
        return 0
    if reading >= HIGH:
        return 255
    return round((reading - LOW) * 255 / (HIGH - LOW))

last = -1
try:
    while True:
        level = to_0_255(read_smooth())
        if level != last:     # only update and print when it actually changes
            led.fill((0, 0, level))
            led.write()
            print("Level", level)
            last = level
        time.sleep_ms(30)
except KeyboardInterrupt:
    led.fill((0, 0, 0))
    led.write()
    print("Stopped, LED off")
