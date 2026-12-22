# Activity 2 – the same test, with a list and a for loop
from machine import Pin
import time

# A list holds several things in order, inside square brackets
segments = [Pin(13, Pin.OUT), Pin(12, Pin.OUT), Pin(11, Pin.OUT),
            Pin(10, Pin.OUT), Pin(9, Pin.OUT)]

for led in segments:          # led is each item of the list in turn
    led.value(1)
    time.sleep(1)

for led in segments:
    led.value(0)

print("Done: five pins, two short loops")
