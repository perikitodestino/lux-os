"""Lux Pico firmware entry point."""
from time import sleep_ms, ticks_diff, ticks_ms
from machine import Pin
from ubinascii import hexlify
import json

from drive import mix
from gamepad import FACE_BUTTONS, Gamepad

# Release the former button and keep its LED output dark.
Pin(14, Pin.IN)
led = Pin(15, Pin.OUT, value=0)
pad = Gamepad()
last_report = ticks_ms()

while True:
    now = ticks_ms()
    pad.poll(now)
    if ticks_diff(now, last_report) >= 40:
        report = pad.report
        commands, mode = mix(128, 128)
        age = ticks_diff(now, pad.report_at) if report else None
        buttons = []
        if pad.phase == "connected" and report:
            # HID may send only changes. The virtual car follows the held position.
            buttons = [name for name, mask in FACE_BUTTONS if report[5] & mask]
            commands, mode = mix(report[0], report[1], "B" in buttons)
        print("LUXRC1", json.dumps({
            "link": pad.phase, "error": pad.error,
            "report": hexlify(report).decode() if report else None,
            "age": age, "buttons": buttons, "wheels": commands, "mode": mode,
        }))
        last_report = now
    sleep_ms(5)
