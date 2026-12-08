"""Lux Pico firmware entry point."""
from time import sleep_ms, ticks_diff, ticks_ms
from machine import Pin
from ubinascii import hexlify
import json

from drive import axis, mix
from gamepad import FACE_BUTTONS, Gamepad
from wheel_output import WheelOutput

# Release the former button and keep its LED output dark.
Pin(14, Pin.IN)
led = Pin(15, Pin.OUT, value=0)
pad = Gamepad()
outputs = [WheelOutput() for _ in range(4)]
last_report = ticks_ms()
armed = False
link_id = None

while True:
    now = ticks_ms()
    pad.poll(now)
    if pad.phase != "connected" or link_id != pad.link_id:
        armed = False
        link_id = pad.link_id
    elapsed = ticks_diff(now, last_report)
    if elapsed >= 40:
        report = pad.report
        commands, mode = mix(128, 128)
        age = ticks_diff(now, pad.report_at) if report else None
        buttons = []
        if pad.phase == "connected" and report:
            # HID may send only changes. The virtual car follows the held position.
            buttons = [name for name, mask in FACE_BUTTONS if report[5] & mask]
            if not armed:
                armed = not axis(report[0]) and not axis(report[1])
            if armed:
                commands, mode = mix(report[0], report[1], "B" in buttons)
            else:
                mode = "await-neutral"
        wheels = [output.update(command, min(elapsed, 40))
                  for output, command in zip(outputs, commands)]
        print("LUXRC1", json.dumps({
            "link": pad.phase, "error": pad.error,
            "report": hexlify(report).decode() if report else None,
            "age": age, "buttons": buttons, "wheels": wheels, "requested": commands,
            "mode": mode, "armed": armed,
        }))
        last_report = now
    sleep_ms(5)
