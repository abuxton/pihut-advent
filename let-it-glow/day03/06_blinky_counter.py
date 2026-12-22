# Activity 6 – the counter, with an LED blink on every press (Ctrl+C to stop)
from machine import Pin
import time

redbutton = Pin(2, Pin.IN, Pin.PULL_DOWN)
greenbutton = Pin(3, Pin.IN, Pin.PULL_DOWN)
redled = Pin(14, Pin.OUT)

count = 0

while True:
    redled.value(0)               # off at the start of every loop...
    if greenbutton.value() == 1:
        count = count + 1
        print(count)
        redled.value(1)           # ...on for this loop if a button was pressed
    if redbutton.value() == 1:
        count = count - 1
        print(count)
        redled.value(1)
    time.sleep(0.2)               # so a press shows as a 0.2 s blink
