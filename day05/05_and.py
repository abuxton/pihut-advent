# Activity 5a – two switches at once with and (Ctrl+C to stop)
# Switches 1 AND 2 ON: sweep one way. Switches 3 AND 4 ON: sweep back.
# Wiring: 3V3 rail -> top leg of each DIP switch; bottom legs ->
#   switch 1 GP6 (pin 9), 2 GP5 (pin 7), 3 GP4 (pin 6), 4 GP3 (pin 5), 5 GP2 (pin 4)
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
segments = [seg1, seg2, seg3, seg4, seg5]

def program1():               # def defines a function: a named block you can run later
    for led in segments:      # sweep one way
        led.value(1)
        time.sleep(0.1)
        led.value(0)

def program2():
    for led in reversed(segments):   # sweep the other way
        led.value(1)
        time.sleep(0.1)
        led.value(0)

while True:
    if dip1.value() == 1 and dip2.value() == 1:     # and: both must be true
        program1()
    elif dip3.value() == 1 and dip4.value() == 1:
        program2()
