"""Test command calculations on the host without importing the hardware loop."""
import unittest
from drive import mix
from wheel_output import WheelOutput, REVERSAL_HOLD_MS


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
        self.assertEqual(wheel.update(100, 40), 100)
        values = [wheel.update(-100, 40) for _ in range(20)]
        zero = values.index(0)
        reverse = next(i for i, v in enumerate(values) if v < 0)
        self.assertGreaterEqual((reverse - zero) * 40, REVERSAL_HOLD_MS)
        self.assertGreater(values[reverse], -100)
        self.assertEqual(values[-1], -100)
        self.assertEqual(wheel.update(0, 40), 0)
