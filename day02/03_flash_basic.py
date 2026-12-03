# Activity 3 – flashing, the long way: each step written out by hand
from machine import Pin
import time                   # the time module gives us sleep()

red = Pin(14, Pin.OUT)

red.value(1)                  # on
time.sleep(1)                 # wait 1 second
red.value(0)                  # off
time.sleep(1)
red.value(1)
time.sleep(1)
red.value(0)
time.sleep(1)
