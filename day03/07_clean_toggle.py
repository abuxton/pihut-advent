# Extra – a toggle that fires once per press, however long you hold it (Ctrl+C to stop)
# Instead of asking "is it pressed?", ask "has it JUST been pressed?": was it 0
# last time and 1 now? That change is called an edge.
from machine import Pin
import time

redbutton = Pin(2, Pin.IN, Pin.PULL_DOWN)
redled = Pin(14, Pin.OUT)

last = 0
presses = 0

try:
    while True:
        now = redbutton.value()
        if now == 1 and last == 0:    # rising edge: the moment it goes down
            redled.toggle()
            presses += 1
            print("Press", presses, "LED", "on" if redled.value() else "off")
        last = now
        # A button's metal contacts bounce for a few ms when pressed, flickering
        # 0-1-0-1. Checking every 20 ms is slow enough to ignore that ("debounce")
        # and fast enough to feel instant.
        time.sleep_ms(20)
except KeyboardInterrupt:
    redled.value(0)
    print("Stopped, LED off")
