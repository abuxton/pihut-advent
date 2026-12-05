# Extra – two-player reaction game (Ctrl+C to stop)
# Wait for the LED. First to press their button after it lights wins.
# Press before it lights and you lose the round.
from machine import Pin
import time
import random

red = Pin(2, Pin.IN, Pin.PULL_DOWN)
green = Pin(3, Pin.IN, Pin.PULL_DOWN)
led = Pin(14, Pin.OUT)
score = {"Red": 0, "Green": 0}

def pressed():
    # Returns the name of whoever is pressing, or None
    if red.value():
        return "Red"
    if green.value():
        return "Green"
    return None

try:
    while True:
        led.value(0)
        while pressed():                      # wait until both buttons are released
            time.sleep_ms(10)
        print("\nGet ready...")
        wait_until = time.ticks_add(time.ticks_ms(), random.randint(2000, 5000))
        cheat = None
        while time.ticks_diff(wait_until, time.ticks_ms()) > 0:
            cheat = pressed()
            if cheat:
                break
            time.sleep_ms(1)
        if cheat:
            other = "Green" if cheat == "Red" else "Red"
            print(cheat, "jumped the gun!", other, "wins the round.")
            score[other] += 1
        else:
            led.value(1)
            start = time.ticks_ms()           # ticks_ms: a millisecond clock
            winner = None
            while not winner:
                winner = pressed()
            ms = time.ticks_diff(time.ticks_ms(), start)
            print(winner, "wins in", ms, "ms")
            score[winner] += 1
        print("Score  Red", score["Red"], " Green", score["Green"])
        time.sleep(2)
except KeyboardInterrupt:
    led.value(0)
    print("Game over. Final score  Red", score["Red"], " Green", score["Green"])
