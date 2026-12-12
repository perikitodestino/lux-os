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
    steer, throttle = axis(x), -axis(y)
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
