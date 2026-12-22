# Activity 2 – read both buttons (Ctrl+C to stop)
# Red button -> GP2 (physical pin 4), green button -> GP3 (physical pin 5)
from machine import Pin
import time

redbutton = Pin(2, Pin.IN, Pin.PULL_DOWN)
greenbutton = Pin(3, Pin.IN, Pin.PULL_DOWN)

while True:
    if redbutton.value() == 1:
        print("Red button pressed")
    if greenbutton.value() == 1:  # a second, separate if: both can be true at once
        print("Green button pressed")
    time.sleep(0.2)
