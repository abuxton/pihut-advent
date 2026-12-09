# Extra – Activity 3 in a few lines, with lists and zip() (Ctrl+C to stop)
# The guide says there are more code-efficient ways. This is one.
# Wiring: 3V3 rail -> top leg of each DIP switch; bottom legs ->
#   switch 1 GP6 (pin 9), 2 GP5 (pin 7), 3 GP4 (pin 6), 4 GP3 (pin 5), 5 GP2 (pin 4)
from machine import Pin
import time

dips = [Pin(p, Pin.IN, Pin.PULL_DOWN) for p in (6, 5, 4, 3, 2)]   # a list comprehension
segments = [Pin(p, Pin.OUT) for p in (13, 12, 11, 10, 9)]

try:
    while True:
        for dip, led in zip(dips, segments):   # zip pairs them up: dip 1 with segment 1...
            led.value(dip.value())             # the switch's 0 or 1 goes straight to the LED
        time.sleep_ms(50)
except KeyboardInterrupt:
    for led in segments:
        led.value(0)
    print("Stopped, all off")
