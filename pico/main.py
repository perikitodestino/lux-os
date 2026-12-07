from machine import Pin
from time import ticks_ms, ticks_diff, sleep_ms
import select
import sys

BUTTON_ENABLED = False

button = Pin(14, Pin.IN, Pin.PULL_UP if BUTTON_ENABLED else None)
led = Pin(15, Pin.OUT, value=0)
poll = select.poll()
poll.register(sys.stdin, select.POLLIN)
raw = pressed = BUTTON_ENABLED and button.value() == 0
changed = ticks_ms()
last_report = ticks_ms() - 300
last_grant = ticks_ms() - 2000
sequence = 0
line = ""

while True:
    now = ticks_ms()
    sample = BUTTON_ENABLED and button.value() == 0
    if sample != raw:
        raw = sample
        changed = now
    if raw != pressed and ticks_diff(now, changed) >= 25:
        pressed = raw
        if pressed:
            sequence += 1
        led.off()
        last_report = now - 300

    if poll.poll(0):
        char = sys.stdin.read(1)
        if char == "\n":
            if pressed and line == "LED " + str(sequence):
                last_grant = now
                led.on()
            line = ""
        elif char and char != "\r":
            line = (line + char)[-32:]

    if not pressed or ticks_diff(now, last_grant) > 900:
        led.off()

    if ticks_diff(now, last_report) >= 200:
        print("LUX1", sequence, int(pressed))
        last_report = now
    sleep_ms(5)
