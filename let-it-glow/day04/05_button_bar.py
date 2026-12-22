# Activity 5 – buttons fill and empty the bar (Ctrl+C to stop)
# Red (GP2) lights the next segment, green (GP3) turns the last one off.
# The Day 3 buttons are still wired: 3V3 rail -> button -> GP2 / GP3.
from machine import Pin
import time

segments = [Pin(13, Pin.OUT), Pin(12, Pin.OUT), Pin(11, Pin.OUT),
            Pin(10, Pin.OUT), Pin(9, Pin.OUT)]
redbutton = Pin(2, Pin.IN, Pin.PULL_DOWN)
greenbutton = Pin(3, Pin.IN, Pin.PULL_DOWN)

count = -1                    # index of the last lit segment; -1 means none lit

while True:
    if redbutton.value() == 1:
        if count == 4:        # already full
            pass              # pass means "do nothing": Python needs something here
        else:
            count = count + 1
            segments[count].value(1)
            print("Lit", count + 1)
        time.sleep(0.2)
    if greenbutton.value() == 1:
        if count == -1:       # already empty
            pass
        else:
            segments[count].value(0)
            count = count - 1
            print("Lit", count + 1)
        time.sleep(0.2)
    time.sleep(0.01)
