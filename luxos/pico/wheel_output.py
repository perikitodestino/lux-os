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

    def update(self, target, elapsed_ms):
        step = RAMP_POINTS_PER_SECOND * elapsed_ms / 1000
        wanted = direction(target)
        if not wanted:
            if self.value:
                self.zero_ms = 0
            else:
                self.zero_ms = min(REVERSAL_HOLD_MS, self.zero_ms + elapsed_ms)
            self.value = 0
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

        self.last_direction = wanted
        self.zero_ms = 0
        if abs(self.value) + step < abs(target):
            self.value += wanted * step
        else:
            self.value = target
        return round(self.value)


# Temporary single MDD3A, in header order M1A, M1B, M2A, M2B.
PAIR_PINS = (10, 11, 12, 13)


def paired_pwm(wheels, enabled=False):
    """Convert protected FL/FR/RL/RR percentages to four unsigned duties."""
    off = (0, 0, 0, 0)
    if not enabled or len(wheels) != 4:
        return off
    left, right, rear_left, rear_right = wheels
    if left != rear_left or right != rear_right:
        return off
    if any(type(v) is not int or abs(v) > 100 for v in wheels):
        return off
    # Positive left drives M1A. Positive right drives M2B.
    return tuple((max(0, v) * 65535 + 50) // 100
                 for v in (left, -left, -right, right))

class SharedRamp:
    """Use one signed ramp so every maneuver change reverses through zero."""
    def __init__(self):
        self.mode = "idle"
        self.sign = 1
        self.ramp = WheelOutput()

    def update(self, mode, duty, limit):
        if not duty:
            self.ramp.update(0, 40)
            return "idle", 0
        sign = self.sign if self.mode in ("idle", mode) else -self.sign
        speed = self.ramp.update(sign * duty, 40)
        if speed * sign > 0:
            self.mode, self.sign = mode, sign
        return self.mode if speed else "idle", min(limit, abs(speed))
