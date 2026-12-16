"""Temporary paired MDD3A control. Load in RAM after wheel_output.py."""
from machine import Pin, PWM, Timer
from time import sleep_ms, ticks_diff, ticks_ms
from drive import StickMixer, axis
from gamepad import Gamepad

pins = [Pin(i, Pin.OUT, value=0) for i in PAIR_PINS]
channels = [PWM(pin, freq=16000, duty_u16=0) for pin in pins]
a, b, c, d = [ch.duty_u16 for ch in channels]
timer = Timer(-1)
expired = False


def stop():
    a(0)
    b(0)
    c(0)
    d(0)


def trip(_):
    global expired
    expired = True
    stop()


def run():
    global expired
    pad = Gamepad()
    mixer = StickMixer()
    outputs = [WheelOutput() for _ in range(4)]
    armed = False
    link = None
    last = log = ticks_ms()
    while True:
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
        age = ticks_diff(now, pad.report_at) if report else -1
        connected = pad.phase == "connected" and report is not None
        if expired or link != pad.link_id or not connected or elapsed > 150:
            stop()
            armed = False
            expired = False
            link = pad.link_id
        pressed = report[5] if report else 0
        if pressed & 2:
            armed = False
        elif connected and not pressed and not axis(report[0]) and not axis(report[1]):
            armed = True
        enabled = armed and connected and bool(pressed & 1)
        if not (pressed & 1) and connected and (axis(report[0]) or axis(report[1])):
            armed = False
        cmd, mode = mixer.update(report[0], report[1]) if enabled else mixer.update(128, 128)
        values = [out.update(round(v * 0.5), 40) for out, v in zip(outputs, cmd)]
        # Reverse translation, preserve yaw: (L, R) -> (-R, -L).
        duties = paired_pwm([-values[1], -values[0], -values[3], -values[2]], enabled)
        timer.deinit()
        stop()
        if any(duties):
            timer.init(mode=Timer.ONE_SHOT, period=150, callback=trip, hard=True)
            for ch, duty in zip(channels, duties):
                ch.duty_u16(duty)
        if ticks_diff(now, log) >= 120:
            print("RC50H", pad.phase, age, armed, pressed, values, [ch.duty_u16() for ch in channels])
            log = now


try:
    stop()
    run()
finally:
    stop()
    timer.deinit()
    for channel in channels:
        channel.deinit()
    for pin in pins:
        pin.init(Pin.OUT, value=0)
