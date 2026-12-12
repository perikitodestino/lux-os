"""Optional GP16 input for the shared bench loop, prepended to the RAM script."""
from machine import Pin
from time import sleep_ms, ticks_add, ticks_diff, ticks_ms


class TouchPad:
    def __init__(self):
        self.pin = Pin(16, Pin.IN, Pin.PULL_DOWN)
        self.down = self.candidate = self.pin.value()
        self.changed_at = ticks_ms()
        self.last_sent = self.changed_at
        self.taps = 0

    def poll(self, now):
        level = self.pin.value()
        if self.candidate != level:
            self.candidate = level
            self.changed_at = now
        if level != self.down and ticks_diff(now, self.changed_at) >= 8:
            self.down = level
            if level:
                self.taps += 1
        elif ticks_diff(now, self.last_sent) < 500:
            return
        self.last_sent = now
        print("TOUCH", self.taps, self.down)

    def wait(self, duration):
        # Poll while the other sensors finish their conversions.
        deadline = ticks_add(ticks_ms(), duration)
        while True:
            now = ticks_ms()
            self.poll(now)
            remaining = ticks_diff(deadline, now)
            if remaining <= 0:
                return
            sleep_ms(min(2, remaining))


touch_wait = TouchPad().wait
