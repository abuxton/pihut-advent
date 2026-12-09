# Activity 2 – ON or OFF for every switch, using else (Ctrl+C to stop)
# Wiring: 3V3 rail -> top leg of each DIP switch; bottom legs ->
#   switch 1 GP6 (pin 9), 2 GP5 (pin 7), 3 GP4 (pin 6), 4 GP3 (pin 5), 5 GP2 (pin 4)
from machine import Pin
import time

dip1 = Pin(6, Pin.IN, Pin.PULL_DOWN)
dip2 = Pin(5, Pin.IN, Pin.PULL_DOWN)
dip3 = Pin(4, Pin.IN, Pin.PULL_DOWN)
dip4 = Pin(3, Pin.IN, Pin.PULL_DOWN)
dip5 = Pin(2, Pin.IN, Pin.PULL_DOWN)

while True:
    if dip1.value() == 1:
        print("Switch 1: ON")
    else:                     # else runs when the if test was false
        print("Switch 1: OFF")
    if dip2.value() == 1:
        print("Switch 2: ON")
    else:
        print("Switch 2: OFF")
    if dip3.value() == 1:
        print("Switch 3: ON")
    else:
        print("Switch 3: OFF")
    if dip4.value() == 1:
        print("Switch 4: ON")
    else:
        print("Switch 4: OFF")
    if dip5.value() == 1:
        print("Switch 5: ON")
    else:
        print("Switch 5: OFF")
    print("-------------")
    time.sleep(5)
