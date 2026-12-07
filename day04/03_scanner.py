# Activity 3 – scanner: a light sweeps left and right (Ctrl+C to stop)
from machine import Pin
import time

segments = [Pin(13, Pin.OUT), Pin(12, Pin.OUT), Pin(11, Pin.OUT),
            Pin(10, Pin.OUT), Pin(9, Pin.OUT)]
DELAY = 0.08

try:
    while True:
        for led in segments:              # left to right
            led.value(1)
            time.sleep(DELAY)
            led.value(0)
        for led in reversed(segments):    # right to left
            led.value(1)
            time.sleep(DELAY)
            led.value(0)
except KeyboardInterrupt:
    for led in segments:
        led.value(0)
    print("Stopped, all off")
