# Extra – a remote for the strand: each key picks an animation (BOOTSEL or Ctrl+C to stop)
# 1: candy cane, 2: twinkle, 3: rainbow, 4: off. The animations come from Day 10,
# but now draw one frame at a time, so the keys are checked between every frame
# and a press changes the pattern straight away. DEBUG prints every key change.
# Wiring: strand stays from Day 10 (striped 5V -> VBUS pin 40, DIN -> GP2 pin 4, GND -> pin 3).
# Keypad: 1 -> 3V3 (pin 36), 2 -> GP10 (pin 14), 3 -> GP11 (pin 15), 4 -> GP12 (pin 16), 5 -> GP13 (pin 17).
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
KEYS = {1: Pin(11, Pin.IN, Pin.PULL_DOWN), 2: Pin(10, Pin.IN, Pin.PULL_DOWN),
        3: Pin(13, Pin.IN, Pin.PULL_DOWN), 4: Pin(12, Pin.IN, Pin.PULL_DOWN)}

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
    # The number of the key that's down, or 0 for none
    debug_keys()
    for number, pin in KEYS.items():
        if pin.value() == 1:
            return number
    return 0

def wheel(pos):
    # 0-255 round the colour wheel: red -> green -> blue -> red, at brightness 40
    pos %= 256
    if pos < 85:
        return (40 - pos * 40 // 85, pos * 40 // 85, 0)
    if pos < 170:
        pos -= 85
        return (0, 40 - pos * 40 // 85, pos * 40 // 85)
    pos -= 170
    return (pos * 40 // 85, 0, 40 - pos * 40 // 85)

levels = [0] * LEDcount   # twinkle brightness per LED

def candy_cane(frame):
    for led in range(LEDcount):
        strand[led] = (40, 0, 0) if (led + frame // 3) % 4 < 2 else (20, 20, 20)

def twinkle(frame):
    for led in range(LEDcount):
        levels[led] = max(levels[led] - 2, 0)
    if random.randint(0, 3) == 0:
        levels[random.randint(0, LEDcount - 1)] = 40
    for led in range(LEDcount):
        b = levels[led]
        strand[led] = (b, b * 3 // 4, b // 3)   # warm white

def rainbow(frame):
    for led in range(LEDcount):
        strand[led] = wheel(led * 256 // LEDcount + frame * 4)

def off(frame):
    strand.fill((0, 0, 0))

modes = {1: candy_cane, 2: twinkle, 3: rainbow, 4: off}
names = {1: "candy cane", 2: "twinkle", 3: "rainbow", 4: "off"}
mode = 4
frame = 0

print("1: candy cane, 2: twinkle, 3: rainbow, 4: off")
try:
    while True:
        key = pressed()
        if key and key != mode:
            mode = key
            print("Mode:", names[mode])
        modes[mode](frame)
        strand.write()
        frame += 1
        pause(50)   # 20 frames a second
except KeyboardInterrupt:
    strand.fill((0, 0, 0))
    strand.write()
    print("Stopped, strand off")
