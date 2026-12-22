# Activity 4 – flashing forever with a while loop (Ctrl+C to stop)
from machine import Pin
import time

red = Pin(14, Pin.OUT)

while True:                   # True is always true, so this loops forever
    # Everything indented under the while line is the loop body.
    # Python uses indentation, not brackets, to decide what's inside.
    red.value(1)
    time.sleep(0.5)
    red.value(0)
    time.sleep(0.5)
