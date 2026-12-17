import unittest

from drive import SectorDrive, targets
from wheel_output import SharedRamp, paired_pwm


class SectorTests(unittest.TestCase):
    def test_hysteresis_and_full_radius(self):
        drive = SectorDrive()
        for x, y, expected in ((128, 1, "forward"), (218, 38, "forward"),
                               (238, 64, "right"), (218, 38, "right"),
                               (128, 255, "reverse"), (0, 128, "left")):
            self.assertEqual(drive.update(x, y, 50), (expected, 50))
        self.assertEqual(drive.update(128, 128, 100), ("idle", 0))
        self.assertEqual(drive.update(218, 38, 100), ("right", 100))
        self.assertEqual(drive.update(218, 38, 0), ("idle", 0))

    def test_same_magnitude_through_reversal(self):
        ramp = SharedRamp()
        for _ in range(4):
            ramp.update("forward", 50, 50)
        samples = [targets(*ramp.update("right", 50, 50)) for _ in range(9)]
        self.assertEqual([v[1] for v in samples], [34,18,2,0,0,-16,-32,-48,-50])
        self.assertTrue(all(abs(v[0]) == abs(v[1]) for v in samples))
        self.assertEqual(ramp.update("forward", 10, 10)[1], 10)
        self.assertEqual(ramp.update("idle", 0, 50), ("idle", 0))

    def test_signed_map(self):
        for mode, pins in (("forward", (0,1,1,0)), ("reverse", (1,0,0,1)),
                           ("right", (1,0,1,0)), ("left", (0,1,0,1))):
            left, right = targets(mode, 100)[:2]
            self.assertEqual(paired_pwm([-right, -left]*2, True),
                             tuple(v * 65535 for v in pins))
