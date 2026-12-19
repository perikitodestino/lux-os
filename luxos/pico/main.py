"""Lux Pico 2 W, one Cytron MDD3A, two motors per side."""
import json
import select
import sys
from machine import Pin, PWM, Timer
from time import sleep_ms, ticks_diff, ticks_ms
from ubinascii import hexlify
from drive import SectorDrive, targets, axis
from gamepad import FACE_BUTTONS, Gamepad
from wheel_output import PAIR_PINS, SharedRamp, paired_pwm
import transfer

pins = [Pin(i, Pin.OUT, value=0) for i in PAIR_PINS]
channels = [PWM(pin, freq=16000, duty_u16=0) for pin in pins]
a, b, c, d = [ch.duty_u16 for ch in channels]
timer = Timer(-1)
expired = False
usb = select.poll()
usb.register(sys.stdin, select.POLLIN)
line = ""


def stop():
    a(0)
    b(0)
    c(0)
    d(0)


def trip(_):
    global expired
    expired = True
    stop()


def read_usb():
    global line
    for _ in range(16):
        if not usb.poll(0):
            break
        char = sys.stdin.read(1)
        if char == "\n":
            if line.startswith("LIMIT ") and line[6:].isdigit():
                transfer.command("limit " + line[6:])
            line = ""
        elif char:
            line = (line + char)[-12:]


def run():
    global expired
    try:
        transfer.start()
    except OSError:
        transfer.server = None
    pad = Gamepad()
    mixer = SectorDrive()
    ramp = SharedRamp()
    armed = False
    link = None
    last = ticks_ms()
    while True:
        transfer.poll()
        read_usb()
        if pad.events:
            stop()
        pad.poll(ticks_ms())
        now = ticks_ms()
        elapsed = ticks_diff(now, last)
        if elapsed < 40:
            sleep_ms(3)
            continue
        last = now
        report = pad.report
        connected = pad.phase == "connected" and report is not None
        pressed = report[5] if connected else 0
        neutral = connected and not axis(report[0]) and not axis(report[1])
        if (expired or link != pad.link_id or not connected or elapsed > 150
                or transfer.session or not transfer.limit or pressed & 2):
            armed = False
            expired = False
        elif not pressed and neutral:
            armed = True
        elif not pressed & 1 and not neutral:
            armed = False
        link = pad.link_id
        enabled = armed and bool(pressed & 1)
        transfer.moving = enabled
        x, y = (report[0], report[1]) if enabled else (128, 128)
        mode, duty = mixer.update(x, y, transfer.limit)
        actual, power = ramp.update(mode, duty, transfer.limit)
        values = targets(actual, power)
        # Reverse translation while preserving yaw for the current wiring.
        duties = paired_pwm([-values[1], -values[0]] * 2, enabled)
        timer.deinit()
        stop()
        if any(duties) and not expired:
            timer.init(mode=Timer.ONE_SHOT, period=150, callback=trip, hard=True)
            for channel, value in zip(channels, duties):
                channel.duty_u16(value)
        else:
            values = [0] * 4
        transfer.sample = json.dumps({
            "link": pad.phase, "error": pad.error,
            "report": hexlify(report).decode() if report else None,
            "age": ticks_diff(now, pad.report_at) if report else None,
            "buttons": [name for name, mask in FACE_BUTTONS if pressed & mask],
            "wheels": values, "requested": targets(mode, duty),
            "mode": "brake" if pressed & 2 else actual,
            "armed": armed, "enabled": enabled, "limit": transfer.limit,
            "pwm": [ch.duty_u16() for ch in channels],
        })
        print("LUXRC1", transfer.sample)


try:
    run()
finally:
    timer.deinit()
    stop()
    for channel in channels:
        channel.deinit()
    for pin in pins:
        pin.init(Pin.OUT, value=0)
