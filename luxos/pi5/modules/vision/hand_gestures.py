"""Count distinct middle-finger gestures from the dashboard's live frames."""

import json
from math import dist
import sys
from time import monotonic_ns

import cv2
import mediapipe as mp

from frames import camera_frames


ANALYSIS_SIZE = (640, 360)
CONFIRM_FRAMES = 3
RELEASE_FRAMES = 4


def finger_extension(points, base):
    joints = points[base:base + 4]
    length = sum(dist(start, end) for start, end in zip(joints, joints[1:]))
    return dist(joints[0], joints[-1]) / length if length else 0


def is_middle_finger(landmarks):
    points = [(point.x, point.y, point.z) for point in landmarks]
    index, middle, ring, little = (finger_extension(points, base) for base in (5, 9, 13, 17))
    most_extended_other = max(index, ring, little)
    return middle >= 0.88 and most_extended_other <= 0.85 and middle - most_extended_other >= 0.10


class GestureCounter:
    def __init__(self):
        self.active = False
        self.count = 0
        self.transition_frames = 0

    def update(self, detected):
        if detected == self.active:
            self.transition_frames = 0
            return
        self.transition_frames += 1
        required = CONFIRM_FRAMES if detected else RELEASE_FRAMES
        if self.transition_frames >= required:
            self.active = detected
            self.count += int(detected)
            self.transition_frames = 0


def main(model):
    cv2.setNumThreads(2)
    options = mp.tasks.vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=model),
        running_mode=mp.tasks.vision.RunningMode.VIDEO,
        num_hands=2,
    )
    counter = GestureCounter()
    with mp.tasks.vision.HandLandmarker.create_from_options(options) as detector:
        for frame in camera_frames():
            hands = []
            if frame is not None:
                resized = cv2.resize(frame, ANALYSIS_SIZE, interpolation=cv2.INTER_AREA)
                rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
                image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                result = detector.detect_for_video(image, monotonic_ns() // 1_000_000)
                hands = result.hand_world_landmarks
            counter.update(any(is_middle_finger(hand) for hand in hands))
            print(json.dumps({
                "count": counter.count,
                "active": counter.active,
                "hand": bool(hands),
            }, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
