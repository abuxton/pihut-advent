# Activity 3 – green button turns the LED on, red turns it off (Ctrl+C to stop)
# The LED is still on GP14 from Day 2.
from machine import Pin
import time

redbutton = Pin(2, Pin.IN, Pin.PULL_DOWN)
greenbutton = Pin(3, Pin.IN, Pin.PULL_DOWN)
redled = Pin(14, Pin.OUT)

while True:
    if greenbutton.value() == 1:
        redled.value(1)           # on
    if redbutton.value() == 1:
        redled.value(0)           # off
    time.sleep(0.2)
