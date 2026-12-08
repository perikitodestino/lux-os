"""Convert controller axes into four signed wheel commands (-100 to 100)."""


def axis(value, deadzone=10):
    delta = value - 128
    if abs(delta) <= deadzone:
        return 0
    span = 127 if delta > 0 else 128
    return (abs(delta) - deadzone) / (span - deadzone) * (1 if delta > 0 else -1)


def mix(x, y, brake=False):
    if brake:
        return [0, 0, 0, 0], "brake"
    steer, throttle = axis(x), -axis(y)
    if not throttle and not steer:
        return [0, 0, 0, 0], "idle"
    if not throttle:
        left, right = steer, -steer
        mode = "rotate"
    else:
        left = throttle * (1 - max(0, -steer))
        right = throttle * (1 - max(0, steer))
        if throttle < 0:
            left, right = right, left
        mode = "turn" if steer else "forward" if throttle > 0 else "reverse"
    left, right = round(100 * left), round(100 * right)
    return [left, right, left, right], mode
