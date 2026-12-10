"""Run one nominal turn of a 28BYJ-48 through a ULN2003."""
from machine import Pin
from time import sleep_ms


def turn_once():
    phases = (1, 3, 2, 6, 4, 12, 8, 9)
    pins = []
    try:
        for gpio in (15, 14, 13, 12):
            pins.append(Pin(gpio, Pin.OUT, value=0))
        for step in range(4096):
            phase = phases[step % len(phases)]
            for index, pin in enumerate(pins):
                pin.value((phase >> index) & 1)
            sleep_ms(4)
    finally:
        for pin in pins:
            pin.off()
    print("STEPPER_DONE 4096")


turn_once()
