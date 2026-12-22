# Activity 1 – which DIP switches are ON? (Ctrl+C to stop)
# Wiring: 3V3 rail -> top leg of each DIP switch; bottom legs ->
#   switch 1 GP6 (pin 9), 2 GP5 (pin 7), 3 GP4 (pin 6), 4 GP3 (pin 5), 5 GP2 (pin 4)
from machine import Pin
import time

# Same pull-down idea as Day 3's buttons: 0 until the switch connects 3.3 V
dip1 = Pin(6, Pin.IN, Pin.PULL_DOWN)
dip2 = Pin(5, Pin.IN, Pin.PULL_DOWN)
dip3 = Pin(4, Pin.IN, Pin.PULL_DOWN)
dip4 = Pin(3, Pin.IN, Pin.PULL_DOWN)
dip5 = Pin(2, Pin.IN, Pin.PULL_DOWN)

while True:
    if dip1.value() == 1:
        print("Switch 1: ON")
    if dip2.value() == 1:
        print("Switch 2: ON")
    if dip3.value() == 1:
        print("Switch 3: ON")
    if dip4.value() == 1:
        print("Switch 4: ON")
    if dip5.value() == 1:
        print("Switch 5: ON")
    print("-------------")
    time.sleep(5)             # 5 seconds: time to flick a switch before the next check
