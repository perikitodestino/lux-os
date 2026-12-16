"""Convert controller axes into four signed wheel commands (-100 to 100)."""

ROLLING_TURN_THRESHOLD = 0.40


def axis(value, deadzone=10):
    delta = value - 128
    if abs(delta) <= deadzone:
        return 0
    span = 127 if delta > 0 else 128
    return (abs(delta) - deadzone) / (span - deadzone) * (1 if delta > 0 else -1)


def mix(x, y, brake=False):
    if brake:
        return [0, 0, 0, 0], "brake"
    return blend(axis(x), -axis(y))


def blend(steer, throttle):
    if not throttle and not steer:
        return [0, 0, 0, 0], "idle"
    rolling_left = throttle * (1 - max(0, -steer))
    rolling_right = throttle * (1 - max(0, steer))
    if throttle < 0:
        rolling_left, rolling_right = rolling_right, rolling_left

    # Fade out the pivot progressively as forward or reverse input increases.
    # Straight commands use the throttle directly across its entire range.
    progress = min(1, abs(throttle) / ROLLING_TURN_THRESHOLD)
    rolling = progress * progress * (3 - 2 * progress)
    if steer:
        left = steer * (1 - rolling) + rolling_left * rolling
        right = -steer * (1 - rolling) + rolling_right * rolling
        mode = "turn" if rolling >= 0.5 else "rotate"
    else:
        left = right = throttle
        mode = "forward" if throttle > 0 else "reverse"
    left, right = round(100 * left), round(100 * right)
    return [left, right, left, right], mode


class StickMixer:
    # Raw stick slopes: tan(15/19 degrees) and tan(10/14 degrees).
    def __init__(self):
        self.lock = None

    def update(self, x, y):
        dx, dy = abs(x - 128), abs(y - 128)
        steer, throttle = axis(x), -axis(y)
        if not steer and not throttle:
            self.lock = None
        elif dy <= dx * (0.34433 if self.lock == "pivot" else 0.26795):
            self.lock = "pivot"
            throttle = 0
        elif dx <= dy * (0.24933 if self.lock == "straight" else 0.17633):
            self.lock = "straight"
            steer = 0
        else:
            self.lock = None
            # Ease into diagonals over the next few degrees, retaining full
            # diagonal authority without a sudden jump at the release angle.
            if dx > dy:
                throttle *= min(1, max(0, (dy / dx - 0.26795) / 0.36)) ** 2
            else:
                steer *= min(1, max(0, (dx / dy - 0.17633) / 0.35)) ** 2
        return blend(steer, throttle)
