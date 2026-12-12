"""Move a 28BYJ-48 through a ULN2003."""
from machine import Pin
from time import sleep_ms


def move(segments, delay_ms):
    phases = (1, 3, 2, 6, 4, 12, 8, 9)
    pins = []
    try:
        for gpio in (15, 14, 13, 12):
            pins.append(Pin(gpio, Pin.OUT, value=0))
        position = 0
        for segment, steps in enumerate(segments):
            if segment:
                sleep_ms(500)
            direction = 1 if steps > 0 else -1
            for _ in range(abs(steps)):
                position += direction
                phase = phases[position % len(phases)]
                for index, pin in enumerate(pins):
                    pin.value((phase >> index) & 1)
                sleep_ms(delay_ms)
    finally:
        for pin in pins:
            pin.off()
    print("STEPPER_DONE", sum(abs(steps) for steps in segments))
