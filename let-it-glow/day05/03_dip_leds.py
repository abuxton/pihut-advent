# Activity 3 – each switch controls one bar graph segment (Ctrl+C to stop)
# Wiring: 3V3 rail -> top leg of each DIP switch; bottom legs ->
#   switch 1 GP6 (pin 9), 2 GP5 (pin 7), 3 GP4 (pin 6), 4 GP3 (pin 5), 5 GP2 (pin 4)
# Bar graph from Day 4: GP13, GP12, GP11, GP10, GP9
from machine import Pin
import time

dip1 = Pin(6, Pin.IN, Pin.PULL_DOWN)
dip2 = Pin(5, Pin.IN, Pin.PULL_DOWN)
dip3 = Pin(4, Pin.IN, Pin.PULL_DOWN)
dip4 = Pin(3, Pin.IN, Pin.PULL_DOWN)
dip5 = Pin(2, Pin.IN, Pin.PULL_DOWN)

seg1 = Pin(13, Pin.OUT)
seg2 = Pin(12, Pin.OUT)
seg3 = Pin(11, Pin.OUT)
seg4 = Pin(10, Pin.OUT)
seg5 = Pin(9, Pin.OUT)

while True:
    if dip1.value() == 1:
        seg1.value(1)
    else:
        seg1.value(0)
    if dip2.value() == 1:
        seg2.value(1)
    else:
        seg2.value(0)
    if dip3.value() == 1:
        seg3.value(1)
    else:
        seg3.value(0)
    if dip4.value() == 1:
        seg4.value(1)
    else:
        seg4.value(0)
    if dip5.value() == 1:
        seg5.value(1)
    else:
        seg5.value(0)
    time.sleep(0.5)           # half a second: feels instant enough for a switch
