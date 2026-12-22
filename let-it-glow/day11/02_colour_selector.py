# Guide 2 – each key picks a pair of colours for the strand (BOOTSEL or Ctrl+C to stop)
# blinky1() takes two colours as arguments: evens get the first, odds the second.
# Key 4 turns the strand off. DEBUG prints every key change, to check the keypad is seen.
# Wiring: strand stays from Day 10 (striped 5V -> VBUS pin 40, DIN -> GP2 pin 4, GND -> pin 3).
# Keypad: 1 -> 3V3 (pin 36), 2 -> GP10 (pin 14), 3 -> GP11 (pin 15), 4 -> GP12 (pin 16), 5 -> GP13 (pin 17).
# Colours wrong? Run let-it-glow/day10/00_colour_order.py to find your strand's ORDER.
from machine import Pin
from neopixel import NeoPixel
import rp2
import time

def pause(ms):
    # Wait ms milliseconds, checking the Pico's BOOTSEL button every 10 ms.
    # Pressing it stops the script just like Ctrl+C: the except below tidies up.
    for _ in range(max(ms // 10, 1)):
        if rp2.bootsel_button():
            raise KeyboardInterrupt
        time.sleep_ms(min(ms, 10))

GPIOnumber = 2
LEDcount = 15

key1 = Pin(11, Pin.IN, Pin.PULL_DOWN)
key2 = Pin(10, Pin.IN, Pin.PULL_DOWN)
key3 = Pin(13, Pin.IN, Pin.PULL_DOWN)
key4 = Pin(12, Pin.IN, Pin.PULL_DOWN)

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

strand = NeoPixel(Pin(GPIOnumber), LEDcount)
strand.ORDER = (2, 1, 0, 3)  # my strand is BGR; delete this line if yours shows red without it

off = (0, 0, 0)
green = (0, 50, 0)
blue = (0, 0, 50)
white = (30, 30, 30)
yellow = (50, 40, 0)
pink = (50, 10, 25)
aqua = (0, 40, 40)

def blinky1(colour1, colour2):
    for ledindex in range(LEDcount):
        if ledindex % 2 == 0:
            strand[ledindex] = colour1
        else:
            strand[ledindex] = colour2
        strand.write()        # one LED at a time, so you see it fill along

strand.fill(off)
strand.write()
print("Keys 1-3 pick colours, key 4 turns the strand off")

try:
    while True:
        pause(100)
        debug_keys()
        if key1.value() == 1:
            print("Key 1: aqua and green")
            blinky1(aqua, green)
        elif key2.value() == 1:
            print("Key 2: white and blue")
            blinky1(white, blue)
        elif key3.value() == 1:
            print("Key 3: yellow and pink")
            blinky1(yellow, pink)
        elif key4.value() == 1:
            print("Key 4: off")
            blinky1(off, off)
except KeyboardInterrupt:
    strand.fill(off)
    strand.write()
    print("Stopped, strand off")
