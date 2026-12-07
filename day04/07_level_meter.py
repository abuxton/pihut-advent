# Extra – a tidier bar: one press, one step, and a function that draws any level
# Red adds a segment, green takes one away, both together clear it (Ctrl+C to stop)
from machine import Pin
import time

segments = [Pin(13, Pin.OUT), Pin(12, Pin.OUT), Pin(11, Pin.OUT),
            Pin(10, Pin.OUT), Pin(9, Pin.OUT)]
red = Pin(2, Pin.IN, Pin.PULL_DOWN)
green = Pin(3, Pin.IN, Pin.PULL_DOWN)

def show_level(level):
    # Light the first `level` segments and turn the rest off
    for i, led in enumerate(segments):   # enumerate gives the index and the item
        led.value(1 if i < level else 0)

level = 0
last_red = last_green = 0
show_level(level)

try:
    while True:
        r, g = red.value(), green.value()
        if r and g:
            level = 0                         # both pressed: clear
        elif r and not last_red:              # Day 3's rising edge: once per press
            level = min(level + 1, 5)         # min/max keep it between 0 and 5
        elif g and not last_green:
            level = max(level - 1, 0)
        show_level(level)
        last_red, last_green = r, g
        time.sleep_ms(20)                     # debounce
except KeyboardInterrupt:
    show_level(0)
    print("Stopped, all off")
