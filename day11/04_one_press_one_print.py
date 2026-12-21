# Guide 4 – one press, one print, however long you hold it (BOOTSEL or Ctrl+C to stop)
# state remembers whether a key is already down. 0: waiting for a press.
# 1: a key was pressed; wait until every key is up before listening again.
# Wiring: keypad: 1 -> 3V3 (pin 36), 2 -> GP10 (pin 14), 3 -> GP11 (pin 15),
#   4 -> GP12 (pin 16), 5 -> GP13 (pin 17).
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

state = 0

print("Press a key, then try holding one")
try:
    while True:
        pause(100)
        if state == 0:
            if key1.value() == 1:
                print("Button 1")
                state = 1
            elif key2.value() == 1:
                print("Button 2")
                state = 1
            elif key3.value() == 1:
                print("Button 3")
                state = 1
            elif key4.value() == 1:
                print("Button 4")
                state = 1
        # Chained comparison: true only when all four read 0, every key is up
        elif state == 1 and key1.value() == key2.value() == key3.value() == key4.value() == 0:
            state = 0
except KeyboardInterrupt:
    print("Stopped")
