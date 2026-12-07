# Activity 4 – random twinkle (Ctrl+C to stop)
from machine import Pin
import time
import random

segments = [Pin(13, Pin.OUT), Pin(12, Pin.OUT), Pin(11, Pin.OUT),
            Pin(10, Pin.OUT), Pin(9, Pin.OUT)]

try:
    while True:
        r = random.randint(0, 4)  # 0 to 4 INCLUDING 4: list indexes start at 0
        segments[r].value(1)      # segments[0] is the first item, segments[4] the fifth
        time.sleep(0.1)
        segments[r].value(0)
except KeyboardInterrupt:
    for led in segments:
        led.value(0)
    print("Stopped, all off")
