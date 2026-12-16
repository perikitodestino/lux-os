"""Test command calculations on the host without importing the hardware loop."""
import unittest
from drive import mix, StickMixer
from wheel_output import paired_pwm, PAIR_PINS, WheelOutput, REVERSAL_HOLD_MS


class Wheels(unittest.TestCase):
    def test_idle_brake_turn_and_pivot(self):
        self.assertEqual(mix(128, 128), ([0]*4, "idle"))
        self.assertEqual(mix(128, 0), ([100]*4, "forward"))
        self.assertEqual(mix(128, 255), ([-100]*4, "reverse"))
        self.assertEqual(mix(255, 0), ([100, 0, 100, 0], "turn"))
        self.assertEqual(mix(255, 128), ([100, -100, 100, -100], "rotate"))
        self.assertEqual(mix(255, 0, True), ([0]*4, "brake"))

    def test_reversal_waits_at_zero_and_stop_is_immediate(self):
        wheel = WheelOutput()
        self.assertEqual([wheel.update(100, 40) for _ in range(7)],
                         [16, 32, 48, 64, 80, 96, 100])
        values = [wheel.update(-100, 40) for _ in range(20)]
        zero = values.index(0)
        reverse = next(i for i, v in enumerate(values) if v < 0)
        self.assertGreaterEqual((reverse - zero) * 40, REVERSAL_HOLD_MS)
        self.assertGreater(values[reverse], -100)
        self.assertEqual(values[-1], -100)
        self.assertEqual(wheel.update(0, 40), 0)

    def test_paired_mapping(self):
        self.assertEqual(PAIR_PINS, (10, 11, 12, 13))
        full = 65535
        for x, y, expected in (
            (128, 0, (full, 0, 0, full)),
            (128, 255, (0, full, full, 0)),
            (255, 0, (full, 0, 0, 0)),
            (0, 0, (0, 0, 0, full)),
            (255, 128, (full, 0, full, 0)),
            (0, 128, (0, full, 0, full)),
        ):
            self.assertEqual(paired_pwm(mix(x, y)[0], True), expected)

    def test_disabled_invalid_and_stop(self):
        off = (0,) * 4
        self.assertEqual(paired_pwm([100] * 4), off)
        for values in ([100, 0, 0, 0], [101]*4, [1.5]*4, [], [0]*4):
            self.assertEqual(paired_pwm(values, True), off)
        outputs = [WheelOutput() for _ in range(4)]
        for brake in (False, True):
            commands, _ = mix(128, 0, brake)
            wheels = [w.update(c, 40) for w, c in zip(outputs, commands)]
            self.assertEqual(paired_pwm(wheels, True), off if brake else (10486, 0, 0, 10486))

    def test_reverse_after_brief_neutral(self):
        wheel = WheelOutput()
        self.assertEqual(wheel.update(-100, 40), -16)
        self.assertEqual(wheel.update(0, 40), 0)
        self.assertEqual(wheel.update(100, 40), 0)
        self.assertEqual(wheel.update(100, 40), 16)

    def test_pivot_and_straight_hysteresis(self):
        stick = StickMixer()
        for x in (28, 228):
            for y in (102, 96, 160, 154):
                self.assertEqual(stick.update(x, y), mix(x, 128))
            stick.update(x, 93)
            self.assertIsNone(stick.lock)
            stick.update(x, 98)
            self.assertIsNone(stick.lock)
            stick.update(128, 128)
        for y in (28, 228):
            for x in (145, 152, 104):
                self.assertEqual(stick.update(x, y), mix(128, y))
            stick.update(153, y)
            self.assertIsNone(stick.lock)
            self.assertEqual(stick.update(128, 128), mix(128, 128))

    def test_diagonals_preserve_original_mix(self):
        stick = StickMixer()
        for x in (38, 218):
            for y in (38, 218):
                self.assertEqual(stick.update(x, y), mix(x, y))
