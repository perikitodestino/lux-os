"""RP2040 RAM-only paired drive check. Load after wheel_output.py, never at boot."""
from machine import Pin, PWM, Timer
from time import ticks_ms, ticks_diff, sleep_ms
from gamepad import Gamepad
from drive import axis

# Explicit opt-in from the RAM loader only.
powered = globals().get("allow_pulse", False)
pins = [Pin(i, Pin.OUT, value=0) for i in PAIR_PINS]
channels = [PWM(pin, freq=16000, duty_u16=0) for pin in pins]
timer = Timer(-1)
left_off = channels[0].duty_u16
right_off = channels[3].duty_u16


def stop(_=None):
    left_off(0)
    right_off(0)


def run():
    pad = Gamepad()
    link = None
    ready = False
    spent = False
    last = ticks_ms()
    while True:
        now = ticks_ms()
        pad.poll(now)
        report = pad.report
        if pad.phase != "connected" or link != pad.link_id:
            ready = False
            link = pad.link_id
        if pad.phase == "connected" and report and not spent:
            x, y = axis(report[0]), axis(report[1])
            buttons = report[5]
            if buttons & 2:
                ready = False
            elif not x and not y and not buttons:
                ready = True
            elif ready and buttons == 1 and not x and y < -0.5:
                ready = False
                spent = True
                duty = paired_pwm([30]*4, powered)
                start = ticks_ms()
                try:
                    timer.init(mode=Timer.ONE_SHOT, period=200, callback=stop, hard=True)
                    left_off(duty[0])
                    right_off(duty[3])
                    while ticks_diff(ticks_ms(), start) < 180:
                        r = pad.report
                        if (pad.events or not r or r[5] != 1 or axis(r[0])
                                or axis(r[1]) >= -0.5):
                            break
                        sleep_ms(2)
                finally:
                    stop()
                    timer.deinit()
        if ticks_diff(now, last) >= 300:
            print("FLOOR", powered, pad.phase, ready, spent,
                  [ch.duty_u16() for ch in channels], pad.error)
            last = now
        sleep_ms(5)


try:
    stop()
    timer.init(mode=Timer.ONE_SHOT, period=20, callback=stop, hard=True)
    sleep_ms(40)
    timer.deinit()
    run()
finally:
    stop()
    timer.deinit()
    for channel in channels:
        channel.deinit()
    for pin in pins:
        pin.init(Pin.OUT, value=0)
