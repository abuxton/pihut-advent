# Activity 5 – count up with green, down with red (Ctrl+C to stop)
from machine import Pin
import time

redbutton = Pin(2, Pin.IN, Pin.PULL_DOWN)
greenbutton = Pin(3, Pin.IN, Pin.PULL_DOWN)

count = 0                         # a variable that remembers a number between loops

while True:
    if greenbutton.value() == 1:
        count = count + 1         # take the old value, add 1, store it back
        print(count)
    if redbutton.value() == 1:
        count = count - 1
        print(count)
    time.sleep(0.2)
