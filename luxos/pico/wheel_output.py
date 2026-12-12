"""Shape direction changes before sending commands to the wheel drivers."""

RAMP_POINTS_PER_SECOND = 400
REVERSAL_HOLD_MS = 80


def direction(value):
    return (value > 0) - (value < 0)


class WheelOutput:
    def __init__(self):
        self.value = 0.0
        self.last_direction = 0
        self.zero_ms = REVERSAL_HOLD_MS
        self.ramping_up = False

    def update(self, target, elapsed_ms):
        step = RAMP_POINTS_PER_SECOND * elapsed_ms / 1000
        wanted = direction(target)
        if not wanted:
            if self.value:
                self.zero_ms = 0
            else:
                self.zero_ms = min(REVERSAL_HOLD_MS, self.zero_ms + elapsed_ms)
            self.value = 0
            self.ramping_up = False
            return 0

        if self.last_direction and wanted != self.last_direction:
            if self.value:
                magnitude = max(0, abs(self.value) - step)
                self.value = self.last_direction * magnitude
                self.zero_ms = 0
                return round(self.value)
            self.zero_ms += elapsed_ms
            if self.zero_ms < REVERSAL_HOLD_MS:
                return 0
            self.ramping_up = True

        self.last_direction = wanted
        self.zero_ms = 0
        if self.ramping_up and abs(self.value) + step < abs(target):
            self.value += wanted * step
        else:
            self.value = target
            self.ramping_up = False
        return round(self.value)
