# 12 Projects of Codemas – Maker Advent Calendar 2022

The Pi Hut's [12 Projects of Codemas](https://thepihut.com/pages/maker-advent-2022-guides) calendar, also on a Raspberry Pi Pico H in MicroPython. Not started yet: this folder is waiting for next December.

| Day | Topic | New parts |
|---|---|---|
| 1 | Getting Started | Pico H, half breadboard, micro-USB cable |
| 2 | Let's Get Blinky | 3× 5 mm LEDs (red, amber, green), 3× 330 Ω resistors |
| 3 | Bashing Buttons | 3× tactile buttons + caps, mini breadboard |
| 4 | Amazing Analogue | 10K panel-mount potentiometer + knob |
| 5 | Hear My Code | Piezo transducer |
| 6 | Looking for Light | Phototransistor, 10K resistor |
| 7 | Monitoring Motion | Mini PIR sensor |
| 8 | Tracking Temps | Waterproof DS18B20 temperature sensor, 4.7K resistor |
| 9 | Full Tilt | Ball tilt switch |
| 10 | Breaking Beams | IR break-beam sensor, 10K resistor |
| 11 | OMG OLED | Mini OLED display |
| 12 | RGB LED Strip | 50 cm WS2812 RGB LED strip |

When it starts, follow the same pattern as [Let it Glow](../let-it-glow/README.md): a `dayNN/` folder per day with the scripts, a `README.md` and a `teach.sh` that starts with `cd "$(dirname "$0")/../.."` and sources `lib/do-nothing.sh`. Day 1's setup (venv, `mpremote`, firmware) is shared, so [Let it Glow Day 1](../let-it-glow/day01/README.md) covers it already.
