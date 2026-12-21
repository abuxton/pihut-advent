# Extra – the secret present list, with lights (FLASHING on a wrong code, BOOTSEL or Ctrl+C to stop)
# Each key you press lights an amber LED on the strand. Right code: the strand fills
# green, the block LED comes on and the list prints. Wrong: three red flashes and try
# again. Three wrong codes and the vault locks for ten seconds.
# DEBUG prints every key change; set it False once your keypad behaves, or it gives the code away.
# Wiring: strand stays from Day 10. Block LED: GP6 (pin 9) -> resistor -> anode,
#   cathode -> GND (pin 8). Keypad: 1 -> 3V3 (pin 36), 2 -> GP10 (pin 14),
#   3 -> GP11 (pin 15), 4 -> GP12 (pin 16), 5 -> GP13 (pin 17).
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

LEDcount = 15
KEYS = {1: Pin(11, Pin.IN, Pin.PULL_DOWN), 2: Pin(10, Pin.IN, Pin.PULL_DOWN),
        3: Pin(13, Pin.IN, Pin.PULL_DOWN), 4: Pin(12, Pin.IN, Pin.PULL_DOWN)}
blockLED = Pin(6, Pin.OUT)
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

PASSCODE = [3, 1, 4, 1]   # change me; keys can repeat
PRESENTS = ["Train set", "Furby", "Boomerang", "YoYo"]
OFF = (0, 0, 0)

def show(colour, count=LEDcount):
    for led in range(LEDcount):
        strand[led] = colour if led < count else OFF
    strand.write()

def next_key():
    # Wait for a key to go down, then for every key to come back up.
    # Returns the key's number: one press is one key, however long it's held.
    while True:
        debug_keys()
        for number, pin in KEYS.items():
            if pin.value() == 1:
                while any(p.value() == 1 for p in KEYS.values()):
                    debug_keys()
                    pause(20)
                debug_keys()
                return number
        pause(20)

try:
    wrong = 0
    while True:
        show(OFF)
        print("Enter the passcode: ", end="")
        entry = []
        while len(entry) < len(PASSCODE):
            entry.append(next_key())
            print("*", end="")
            show((40, 20, 0), len(entry) * 3)   # 3 amber LEDs per key
        print()

        if entry == PASSCODE:
            for led in range(LEDcount):          # fill green, one at a time
                strand[led] = (0, 40, 0)
                strand.write()
                pause(40)
            blockLED.value(1)
            print("ACCESS GRANTED. Presents on the list:")
            for present in PRESENTS:
                print("-", present)
                pause(500)
            print("Press any key to lock the vault again")
            next_key()
            blockLED.value(0)
            wrong = 0
        else:
            wrong += 1
            print("ACCESS DENIED (%d of 3)" % wrong)
            for _ in range(3):
                show((50, 0, 0))
                pause(200)
                show(OFF)
                pause(200)
            if wrong == 3:
                print("Vault locked for 10 seconds")
                show((10, 0, 0))
                pause(10000)
                wrong = 0
except KeyboardInterrupt:
    show(OFF)
    blockLED.value(0)
    print()
    print("Stopped, lights off")
