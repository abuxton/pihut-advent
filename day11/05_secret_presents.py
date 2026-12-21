# Guide 5 – the secret present list: four keys for a passcode, then the list (BOOTSEL or Ctrl+C to stop)
# userentry collects keys until it holds four, then it's compared with passcode.
# Your keypad reads 4 3 2 1? Reverse passcode, or run 00_key_finder.py.
# Wiring: block LED: GP6 (pin 9) -> resistor -> anode, cathode -> GND (pin 8).
#   Keypad: 1 -> 3V3 (pin 36), 2 -> GP10 (pin 14), 3 -> GP11 (pin 15), 4 -> GP12 (pin 16), 5 -> GP13 (pin 17).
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

presents = ["Train set", "Furby", "Boomerang", "YoYo"]
passcode = [1, 2, 3, 4]
userentry = []
state = 0
key = 0

def appendkey():
    global state     # change the state outside this function, not a new local one
    userentry.append(key)
    print("*", end="")
    state = 1

def myprint(mytext):
    print(mytext)
    pause(500)

try:
    print("Welcome to the secret present list")
    print("Enter the passcode to continue: ", end="")

    while len(userentry) < 4:
        pause(100)
        if state == 0:
            if key1.value() == 1:
                key = 1
                appendkey()
            elif key2.value() == 1:
                key = 2
                appendkey()
            elif key3.value() == 1:
                key = 3
                appendkey()
            elif key4.value() == 1:
                key = 4
                appendkey()
        elif state == 1 and key1.value() == key2.value() == key3.value() == key4.value() == 0:
            state = 0

    print()
    if userentry == passcode:
        blockLED.value(1)
        myprint("ACCESS GRANTED")
        myprint("Presents on the list:")
        for i in presents:
            myprint("- " + i)
        blockLED.value(0)
    else:
        myprint("INCORRECT PASSCODE")
        myprint("ACCESS DENIED")
        pause(1000)
except KeyboardInterrupt:
    blockLED.value(0)
    print()
    print("Stopped")
