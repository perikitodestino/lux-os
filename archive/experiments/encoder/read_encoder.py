from machine import Pin
from time import sleep_ms, ticks_diff, ticks_ms


CLK = Pin(10, Pin.IN, Pin.PULL_UP)
DT = Pin(11, Pin.IN, Pin.PULL_UP)
SW = Pin(12, Pin.IN, Pin.PULL_UP)
trace = globals().get("TRACE", False)

# Gray-code transitions. Reversed edges cancel contact bounce.
TRANSITIONS = (0, -1, 1, 0, 1, 0, 0, -1, -1, 0, 0, 1, 0, 1, -1, 0)
previous = (CLK.value() << 1) | DT.value()
movement = 0
raw_switch = switch = SW.value()
changed_at = ticks_ms()
print("ENC ready")
if trace:
    print("ENC state", previous)

while True:
    now = ticks_ms()
    position = (CLK.value() << 1) | DT.value()
    if position != previous:
        movement = 0 if (previous ^ position) == 3 else movement + TRANSITIONS[previous * 4 + position]
        previous = position
        if trace:
            print("ENC state", now, position, movement)
        if position in (0, 3) and abs(movement) >= 2:
            print("ENC", "up" if movement > 0 else "down")
            movement = 0

    sample = SW.value()
    if sample != raw_switch:
        raw_switch = sample
        changed_at = now
    elif sample != switch and ticks_diff(now, changed_at) >= 35:
        switch = sample
        if switch == 0:
            print("ENC mute")
    sleep_ms(1)
