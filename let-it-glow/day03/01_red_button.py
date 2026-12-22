# Activity 1 – read the red button (Ctrl+C to stop)
# Wiring: 3V3 OUT (physical pin 36) -> red rail -> one leg of each button
#         red button's opposite leg -> GP2 (physical pin 4)
from machine import Pin
import time

# Pin.IN makes GP2 an input. PULL_DOWN uses a resistor inside the Pico to hold
# the pin LOW (0) until the button connects it to 3.3 V (1).
redbutton = Pin(2, Pin.IN, Pin.PULL_DOWN)

while True:
    if redbutton.value() == 1:    # 1 = pressed
        print("Red button pressed")
    time.sleep(0.2)               # short delay, so one press isn't printed dozens of times
