# Activity 2 – light both LEDs: the onboard one (green) and the block one (red)
from machine import Pin

green = Pin(25, Pin.OUT)      # onboard LED
red = Pin(14, Pin.OUT)        # your block LED on GP14

green.value(1)
red.value(1)
print("Both LEDs ON!")
