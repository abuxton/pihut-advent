# Guide 3 – hold a key to flash the block LED; each key is a different speed (FLASHING, BOOTSEL or Ctrl+C to stop)
# A while loop *inside* the main loop keeps running for as long as its key is held.
# DEBUG prints every key change, to check the keypad is seen.
# Wiring: block LED is back from Day 2: GP6 (pin 9) -> resistor -> anode (text side),
#   cathode -> GND (pin 8). Keypad: 1 -> 3V3 (pin 36), 2 -> GP10 (pin 14),
#   3 -> GP11 (pin 15), 4 -> GP12 (pin 16), 5 -> GP13 (pin 17).
from machine import Pin
import rp2
import time

def pause(ms):
    # Wait ms milliseconds, checking the Pico's BOOTSEL button every 10 ms.
    # Pressing it stops the script just like Ctrl+C: the except below tidies up.
    for _ in range(max(ms // 10, 1)):
        if rp2.bootsel_button():
            raise KeyboardInterrupt
        time.sleep_ms(min(ms, 10))

key1 = Pin(11, Pin.IN, Pin.PULL_DOWN)
key2 = Pin(10, Pin.IN, Pin.PULL_DOWN)
key3 = Pin(13, Pin.IN, Pin.PULL_DOWN)
key4 = Pin(12, Pin.IN, Pin.PULL_DOWN)
blockLED = Pin(6, Pin.OUT)

DEBUG = True   # print every change on the key pins: is the keypad being seen at all?
last_seen = None

def debug_keys():
    # Prints the four keys as 0 (up) or 1 (down) whenever any of them changes.
    # A key you're pressing that stays 0 isn't reaching the Pico: push the header back in.
    global last_seen
    seen = (key1.value(), key2.value(), key3.value(), key4.value())
    if DEBUG and seen != last_seen:
        print("keys 1 2 3 4:", *seen)
    last_seen = seen

flash = 0   # seconds on, then the same off

def program1():
    debug_keys()
    blockLED.value(1)
    pause(int(flash * 1000))
    blockLED.value(0)
    pause(int(flash * 1000))

print("Hold a key: 1 is slow, 4 is frantic")
try:
    while True:
        while key1.value() == 1:
            flash = 1
            program1()
        while key2.value() == 1:
            flash = 0.5
            program1()
        while key3.value() == 1:
            flash = 0.1
            program1()
        while key4.value() == 1:
            flash = 0.05
            program1()
        debug_keys()
        pause(10)   # nothing held: check again shortly (and keep BOOTSEL working)
except KeyboardInterrupt:
    blockLED.value(0)
    print("Stopped, LED off")
