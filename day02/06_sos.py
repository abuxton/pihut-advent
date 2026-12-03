# Extra – flash SOS in Morse code on the block LED (Ctrl+C to stop)
# Change MESSAGE to flash anything you like.
from machine import Pin
import time

red = Pin(14, Pin.OUT)
UNIT = 0.15                   # seconds: a dot is 1 unit, a dash is 3
MESSAGE = "SOS"
MORSE = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.",
    "G": "--.", "H": "....", "I": "..", "J": ".---", "K": "-.-", "L": ".-..",
    "M": "--", "N": "-.", "O": "---", "P": ".--.", "Q": "--.-", "R": ".-.",
    "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-",
    "Y": "-.--", "Z": "--..",
}

def flash(units):
    red.value(1)
    time.sleep(UNIT * units)
    red.value(0)
    time.sleep(UNIT)          # 1-unit gap between dots and dashes

while True:
    for letter in MESSAGE.upper():
        if letter == " ":
            time.sleep(UNIT * 4)  # word gap is 7 units (3 already waited after the letter)
            continue
        for symbol in MORSE.get(letter, ""):
            flash(1 if symbol == "." else 3)
        time.sleep(UNIT * 2)      # 3-unit gap between letters (1 already waited)
    print("Sent", MESSAGE)
    time.sleep(UNIT * 7)
