"""Offline steering study for Lux. Run with Python 3, no USB or BLE."""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "luxos" / "pico"))
from drive import StickMixer, axis
from wheel_output import WheelOutput, paired_pwm, REVERSAL_HOLD_MS

LIMIT = 50
STEP = 40
SIGNS = {"F": (1, 1), "B": (-1, -1), "L": (-1, 1), "R": (1, -1), "-": (0, 0)}


def sample(angle, radius=100):
    """Integer HID coordinates. Heading clockwise from 12 o'clock."""
    a = math.radians(angle)
    r = 127 * radius / 100
    return 128 + round(r * math.sin(a)), 128 - round(r * math.cos(a))


def current(x, y, mixer):
    return tuple(round(v * 0.5) for v in mixer.update(x, y)[0][:2])


def select(x, y, previous="-", margin=7):
    """Return one of four motions and a radial duty. Exact initial ties pivot."""
    dx, dy = x - 128, 128 - y
    if not axis(x) and not axis(y):
        return "-", 0
    angle = math.degrees(math.atan2(abs(dx), abs(dy)))
    threshold = 45
    if previous in ("F", "B"):
        threshold += margin
    elif previous in ("R", "L"):
        threshold -= margin
    if angle >= threshold:
        mode = "R" if dx > 0 else "L"
    else:
        mode = "F" if dy > 0 else "B"
    radius = min(127, math.hypot(dx, dy))
    return mode, max(1, round(LIMIT * (radius - 10) / 117))


def pair(mode, value):
    return tuple(sign * value for sign in SIGNS[mode])


class SharedRamp:
    """Use a virtual sign change to request a common ramp down and reversal."""
    def __init__(self):
        self.last = "-"
        self.sign = 1
        self.ramp = WheelOutput()

    def update(self, mode, value):
        if mode == "-":
            self.ramp.update(0, STEP)
            return (0, 0)
        target_sign = self.sign if self.last in ("-", mode) else -self.sign
        speed = self.ramp.update(target_sign * value, STEP)
        # Until the opposite sign actually comes through, keep the old motion.
        if speed * target_sign > 0:
            self.last, self.sign = mode, target_sign
        return pair(self.last, abs(speed))


def electrical(logical):
    left, right = logical
    return paired_pwm([-right, -left, -right, -left], True)


def trace(angles, margin):
    mode = "-"
    states = []
    for angle in angles:
        mode, _ = select(*sample(angle), mode, margin)
        states.append(mode)
    return "".join(states)


def orbit(period_ms):
    """Measure the last of three continuous clockwise laps, after startup."""
    ramp = SharedRamp()
    mixer = StickMixer()
    separate = [WheelOutput(), WheelOutput()]
    mode = "-"
    frames = period_ms // STEP
    records = []
    for i in range(3 * frames):
        x, y = sample(360 * i / frames)
        old = tuple(w.update(v, STEP) for w, v in zip(separate, current(x, y, mixer)))
        mode, value = select(x, y, mode)
        new = ramp.update(mode, value)
        assert abs(new[0]) == abs(new[1]) <= LIMIT
        records.append((old, new))
    return records[-frames:]


def verify():
    # Test every byte pair with every possible preceding direction.
    for x in range(256):
        for y in range(256):
            for prev in SIGNS:
                state, duty = select(x, y, prev)
                left, right = pair(state, duty)
                assert abs(left) == abs(right) <= LIMIT
                assert (duty == 0) == (not axis(x) and not axis(y))
                assert (state == "-") == (duty == 0)
                if state in ("F", "B"):
                    assert (128 - y) * left > 0
                elif state in ("L", "R"):
                    assert (x - 128) * left > 0
                a, b, c, d = electrical((left, right))
                assert max(a, b) == max(c, d) and not (a and b or c and d)
    for first in "FBLR":
        for second in "FBLR":
            ramp = SharedRamp()
            for _ in range(4):
                previous = ramp.update(first, LIMIT)
            assert previous == pair(first, LIMIT)
            samples = [ramp.update(second, LIMIT) for _ in range(9)]
            if first != second:
                assert samples[:3] == [pair(first, v) for v in (34, 18, 2)]
                assert samples[3:5] == [(0, 0), (0, 0)]
                assert samples[5] == pair(second, 16)
            else:
                assert all(s == previous for s in samples)
            assert samples[-1] == pair(second, LIMIT)
            assert ramp.update("-", 0) == (0, 0)
    # A release mid-transition must stop both. Changing one's mind while
    # slowing down must never cause an early polarity change on either side.
    for sequence in ("FFFFR-RRRRRRRRR", "FFFFRRRFFFBBLLRRLLLLLLLLL",
                     "BBBBLLL-RRRRR-----FFRRLLBB", "LLLFRB" * 10):
        ramp = SharedRamp()
        last_signs, stopped = [0, 0], [0, 0]
        for mode in sequence:
            values = ramp.update(mode, LIMIT if mode != "-" else 0)
            assert abs(values[0]) == abs(values[1]) <= LIMIT
            if mode == "-":
                assert values == (0, 0)
            for i, v in enumerate(values):
                if v == 0:
                    stopped[i] += STEP
                else:
                    if v * last_signs[i] < 0:
                        assert stopped[i] >= REVERSAL_HOLD_MS
                    last_signs[i], stopped[i] = v, 0
    print("OK: 65536 HID pairs x 5 histories, 16 transitions, neutral and PWM")


def report():
    print("degrees | HID | RC50H | from center / straight / pivot")
    for angle in (0, 30, 38, 40, 45, 50, 52, 55, 60, 75, 90):
        xy = sample(angle)
        print(angle, xy, current(*xy, StickMixer()),
              *(pair(*select(*xy, prev)) for prev in "-FR"))
    print("square corner", current(255, 0, StickMixer()), select(255, 0))
    for radius in (25, 50, 75, 100):
        ring = [sample(a, radius) for a in range(360)]
        old = [min(map(abs, current(*xy, StickMixer()))) for xy in ring]
        new = [select(*xy)[1] for xy in ring]
        dominant = [round(LIMIT * max(abs(axis(x)), abs(axis(y)))) for x, y in ring]
        print("radius", radius, "old min side <=10", sum(n <= 10 for n in old),
              "zero", old.count(0), "dominant range", min(dominant), max(dominant),
              "radial range", min(new), max(new))
    # Compare identical gestures with different direction hysteresis.
    for margin in (0, 4, 7, 12):
        print("margin", margin)
        for angles in ([0] + [42, 48] * 10, [0] + [39, 51] * 10,
                       [0] + [36, 54] * 10, range(91), range(90, -1, -1)):
            states = trace(angles, margin)
            print("switches", sum(a != b for a, b in zip(states, states[1:])),
                  "first change", next((a for a, s in zip(angles, states) if s != states[0]), None))
    # Isolate output shaping by feeding the same abrupt turn to both ramps.
    independent = [WheelOutput(), WheelOutput()]
    shared = SharedRamp()
    for i, mode in enumerate("FFFFRRRRRRRRRR"):
        separate = tuple(w.update(v, STEP) for w, v in zip(independent, pair(mode, LIMIT)))
        print("ms", (i - 4) * STEP, "independent", separate, "shared", shared.update(mode, LIMIT))
    for period in (1000, 2000, 4000):
        lap = orbit(period)
        print("lap ms", period, "frames", len(lap),
              "old unbalanced", sum(abs(a) != abs(b) for (a, b), _ in lap),
              "shared both zero", sum(a == 0 for _, (a, b) in lap),
              "shared both full", sum(abs(a) == LIMIT for _, (a, b) in lap))


def build():
    # Table of targets, not a time series. The browser never talks to a device.
    rows = []
    for radius in range(0, 101, 5):
        row = []
        for angle in range(360):
            xy = sample(angle, radius)
            row.append([*xy, *current(*xy, StickMixer()), select(*xy)[1],
                        "".join(select(*xy, prev)[0] for prev in "-FR")])
        rows.append(row)
    target = HERE / "dist" / "stick.html"
    target.parent.mkdir(exist_ok=True)
    template = (HERE / "template.html").read_text(encoding="utf-8")
    target.write_text(template.replace("__TABLE__", json.dumps(rows, separators=(",", ":"))), encoding="utf-8")
    print(target)


if __name__ == "__main__":
    verify()
    report()
    if "--html" in sys.argv:
        build()
