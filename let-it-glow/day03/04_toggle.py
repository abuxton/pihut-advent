# Activity 4 – one button toggles the LED (Ctrl+C to stop)
# Try holding the button down: the LED flickers, because every 0.2 s the loop
# sees "still pressed" and toggles again. Extra 07 fixes that.
from machine import Pin
import time

redbutton = Pin(2, Pin.IN, Pin.PULL_DOWN)
redled = Pin(14, Pin.OUT)

while True:
    if redbutton.value() == 1:
        redled.toggle()           # on becomes off, off becomes on
    time.sleep(0.2)
