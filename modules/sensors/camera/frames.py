"""Read the length-prefixed JPEG frames sent by the Lux dashboard."""

import sys

import cv2
import numpy as np


MAX_FRAME_BYTES = 2 * 1024 * 1024


def camera_frames():
    stream = sys.stdin.buffer
    while header := stream.read(4):
        size = int.from_bytes(header, "big")
        if len(header) != 4 or not 0 < size <= MAX_FRAME_BYTES:
            raise ValueError("Invalid JPEG frame size")
        jpeg = stream.read(size)
        if len(jpeg) != size:
            break
        yield cv2.imdecode(np.frombuffer(jpeg, dtype=np.uint8), cv2.IMREAD_COLOR)
