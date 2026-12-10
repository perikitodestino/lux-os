"""Read length-prefixed JPEG frames from Lux and emit one JSON result per frame."""

import json
import sys

import cv2
import numpy as np


ANALYSIS_SIZE = (480, 270)
MAX_FRAME_BYTES = 2 * 1024 * 1024
MAX_MISSES = 4
Box = tuple[float, float, float, float]


def overlap(first: Box, second: Box) -> float:
    ax, ay, aw, ah = first
    bx, by, bw, bh = second
    width = max(0, min(ax + aw, bx + bw) - max(ax, bx))
    height = max(0, min(ay + ah, by + bh) - max(ay, by))
    intersection = width * height
    return intersection / (aw * ah + bw * bh - intersection)


def normalized_boxes(detections) -> list[Box]:
    if detections is None:
        return []
    width, height = ANALYSIS_SIZE
    boxes = []
    for x, y, w, h, *_ in detections:
        left, top = max(0, float(x) / width), max(0, float(y) / height)
        right, bottom = min(1, float(x + w) / width), min(1, float(y + h) / height)
        if right > left and bottom > top:
            boxes.append((left, top, right - left, bottom - top))
    return boxes


class FaceTrack:
    def __init__(self):
        self.previous: Box | None = None
        self.misses = 0

    def update(self, boxes: list[Box]) -> Box | None:
        if self.previous is None and boxes:
            self.previous = max(boxes, key=lambda box: box[2] * box[3])
            self.misses = 0
            return self.previous
        if self.previous is not None and boxes:
            previous = self.previous
            best = max(boxes, key=lambda box: overlap(previous, box))
            if overlap(previous, best) >= 0.15:
                # Smooth small detector jumps while comparing new hits with the last raw box.
                self.previous = best
                self.misses = 0
                x, y, w, h = (old + 0.65 * (new - old) for old, new in zip(previous, best))
                return x, y, w, h
        self.misses += 1
        if self.misses >= MAX_MISSES:
            self.previous = None
        return None


def main(model):
    cv2.setNumThreads(2)
    detector = cv2.FaceDetectorYN.create(model, "", ANALYSIS_SIZE, 0.75)
    track = FaceTrack()
    stream = sys.stdin.buffer
    while header := stream.read(4):
        size = int.from_bytes(header, "big")
        if len(header) != 4 or not 0 < size <= MAX_FRAME_BYTES:
            raise ValueError("Invalid JPEG frame size")
        jpeg = stream.read(size)
        if len(jpeg) != size:
            break
        frame = cv2.imdecode(np.frombuffer(jpeg, dtype=np.uint8), cv2.IMREAD_COLOR)
        boxes = []
        if frame is not None:
            _, hits = detector.detect(cv2.resize(frame, ANALYSIS_SIZE, interpolation=cv2.INTER_AREA))
            boxes = normalized_boxes(hits)
        box = track.update(boxes)
        result = None
        if box is not None:
            x, y, width, height = box
            result = {
                "box": [round(value, 5) for value in box],
                "offsetX": round(2 * x + width - 1, 5),
                "offsetY": round(2 * y + height - 1, 5),
            }
        print(json.dumps(result, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
