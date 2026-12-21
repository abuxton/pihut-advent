# Extra – whack-a-light: a section of the strand lights up, press its key as fast as you can
# (BOOTSEL or Ctrl+C to stop). Five rounds, then your average time in milliseconds.
# The strand is split into four sections of three LEDs, one per key, with a dark LED
# between each. Press before the light, or the wrong key, and that round doesn't count.
# DEBUG prints every key change; printing takes a moment, so set it False for your best time.
# Wiring: strand stays from Day 10. Keypad: 1 -> 3V3 (pin 36), 2 -> GP10 (pin 14),
#   3 -> GP11 (pin 15), 4 -> GP12 (pin 16), 5 -> GP13 (pin 17).
from machine import Pin
from neopixel import NeoPixel
import random
import rp2
import time

def pause(ms):
    # Wait ms milliseconds, checking the Pico's BOOTSEL button every 10 ms.
    # Pressing it stops the script just like Ctrl+C: the except below tidies up.
    for _ in range(max(ms // 10, 1)):
        if rp2.bootsel_button():
            raise KeyboardInterrupt
        time.sleep_ms(min(ms, 10))

LEDcount = 15
ROUNDS = 5
KEYS = {1: Pin(11, Pin.IN, Pin.PULL_DOWN), 2: Pin(10, Pin.IN, Pin.PULL_DOWN),
        3: Pin(13, Pin.IN, Pin.PULL_DOWN), 4: Pin(12, Pin.IN, Pin.PULL_DOWN)}
SECTIONS = {1: (0, 1, 2), 2: (4, 5, 6), 3: (8, 9, 10), 4: (12, 13, 14)}
COLOURS = {1: (40, 0, 0), 2: (0, 40, 0), 3: (0, 0, 40), 4: (40, 30, 0)}
strand = NeoPixel(Pin(2), LEDcount)

DEBUG = True   # print every change on the key pins: is the keypad being seen at all?
last_seen = None

def debug_keys():
    # Prints the four keys as 0 (up) or 1 (down) whenever any of them changes.
    # A key you're pressing that stays 0 isn't reaching the Pico: push the header back in.
    global last_seen
    seen = tuple(KEYS[n].value() for n in (1, 2, 3, 4))
    if DEBUG and seen != last_seen:
        print("keys 1 2 3 4:", *seen)
    last_seen = seen
strand.ORDER = (2, 1, 0, 3)  # my strand is BGR; delete this line if yours shows red without it

def pressed():
    debug_keys()
    for number, pin in KEYS.items():
        if pin.value() == 1:
            return number
    return 0

def light(section):
    strand.fill((0, 0, 0))
    if section:
        for led in SECTIONS[section]:
            strand[led] = COLOURS[section]
    strand.write()

def wait_all_up():
    while pressed():
        pause(10)

try:
    times = []
    print("Get ready...")
    for rnd in range(1, ROUNDS + 1):
        light(0)
        wait_all_up()
        # A random wait, watching for anyone jumping the gun
        deadline = time.ticks_add(time.ticks_ms(), random.randint(1000, 3000))
        early = False
        while time.ticks_diff(deadline, time.ticks_ms()) > 0:
            if pressed():
                early = True
                break
            pause(10)
        if early:
            print("Round %d: too soon!" % rnd)
            continue

        target = random.randint(1, 4)
        light(target)
        start = time.ticks_ms()
        key = 0
        while not key:
            key = pressed()
            pause(1)
        took = time.ticks_diff(time.ticks_ms(), start)
        if key == target:
            times.append(took)
            print("Round %d: %d ms" % (rnd, took))
        else:
            print("Round %d: wrong key (%d, not %d)" % (rnd, key, target))
    light(0)
    if times:
        print("Average: %d ms over %d rounds" % (sum(times) // len(times), len(times)))
    else:
        print("No hits. The elves are unimpressed.")
except KeyboardInterrupt:
    light(0)
    print("Stopped, strand off")
