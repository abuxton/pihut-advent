# Extra – which pin is which key? Press each key and read off its GPIO (BOOTSEL or Ctrl+C to stop)
# The keypad's pins aren't in key order: the guide has key 1 on GP11, key 2 on GP10,
# key 3 on GP13 and key 4 on GP12. Some keypads are wired the other way round, so check yours.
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

# PULL_DOWN holds each pin at 0 until a key joins it to 3.3 V.
pins = {gp: Pin(gp, Pin.IN, Pin.PULL_DOWN) for gp in (10, 11, 12, 13)}
expected = {11: 1, 10: 2, 13: 3, 12: 4}   # the guide's mapping

print("Press each key in turn, 1 to 4")
was_down = set()
try:
    while True:
        down = {gp for gp, pin in pins.items() if pin.value() == 1}
        for gp in sorted(down - was_down):     # only keys that have just gone down
            print("GP%d is down: the guide calls that key %d" % (gp, expected[gp]))
        was_down = down
        pause(20)
except KeyboardInterrupt:
    print("Stopped")
