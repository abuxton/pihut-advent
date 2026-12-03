# Activity 5 – flash a set number of times with a for loop and range()
from machine import Pin
import time

red = Pin(14, Pin.OUT)

for i in range(10):           # range(10) gives 0, 1, 2 ... 9: ten goes round the loop
    red.value(1)
    time.sleep(0.5)
    red.value(0)
    time.sleep(0.5)

print("Program finished")     # not indented, so it runs once, after the loop
