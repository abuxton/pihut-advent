# Activity 4 – switches pick a light pattern, using functions (Ctrl+C to stop)
# Switch 1 ON: sweep one way. Switch 2 ON: sweep back. Both: switch 1 wins.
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
    if dip1.value() == 1:
        program1()            # calling the function runs its indented block
    elif dip2.value() == 1:   # elif = "else if": only checked if the if above was false
        program2()
