# Guide 1 – print which key is pressed (BOOTSEL or Ctrl+C to stop)
# Each key joins the 3.3 V pin to its own GPIO. PULL_DOWN keeps the GPIO at 0
# until then, so a pressed key reads 1.
# Wiring: strand stays from Day 10, slider out. Keypad pins, left to right:
#   1 -> 3V3 (pin 36), 2 -> GP10 (pin 14), 3 -> GP11 (pin 15), 4 -> GP12 (pin 16), 5 -> GP13 (pin 17).
from machine import Pin
import rp2
import time

def pause(ms):
    # Wait ms milliseconds, checking the Pico's BOOTSEL button every 10 ms.
    # Pressing it stops the script just like Ctrl+C.
    for _ in range(max(ms // 10, 1)):
        if rp2.bootsel_button():
            raise KeyboardInterrupt
        time.sleep_ms(min(ms, 10))

key1 = Pin(11, Pin.IN, Pin.PULL_DOWN)
key2 = Pin(10, Pin.IN, Pin.PULL_DOWN)
key3 = Pin(13, Pin.IN, Pin.PULL_DOWN)
key4 = Pin(12, Pin.IN, Pin.PULL_DOWN)

print("Press a key")
try:
    while True:
        if key1.value() == 1:
            print("Button 1")
        if key2.value() == 1:
            print("Button 2")
        if key3.value() == 1:
            print("Button 3")
        if key4.value() == 1:
            print("Button 4")
        pause(300)   # hold a key and it prints again every 0.3 s: activity 4 fixes that
except KeyboardInterrupt:
    print("Stopped")
