#!/usr/bin/env python3
"""Record the current X display to an MP4 using PIL + OpenCV.

This is used by scripts/run_5min_demo.sh to capture the Gazebo/RViz demo.
It avoids depending on ffmpeg being installed system-wide.
"""

import argparse
import time

import cv2
import numpy as np
from PIL import ImageGrab


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    parser.add_argument('--seconds', type=float, default=300.0)
    parser.add_argument('--fps', type=float, default=6.0)
    parser.add_argument('--width', type=int, default=960)
    args = parser.parse_args()

    first = ImageGrab.grab()
    width = min(args.width, first.width)
    height = round(first.height * width / first.width)
    size = (width, height)

    writer = cv2.VideoWriter(
        args.output, cv2.VideoWriter_fourcc(*'mp4v'), args.fps, size)
    if not writer.isOpened():
        raise RuntimeError(f'Could not open video writer for {args.output}')

    started = time.monotonic()
    frame_index = 0
    try:
        while time.monotonic() - started < args.seconds:
            frame_started = time.monotonic()
            image = ImageGrab.grab().resize(size)
            frame = cv2.cvtColor(np.asarray(image), cv2.COLOR_RGB2BGR)
            writer.write(frame)
            frame_index += 1
            remaining = 1.0 / args.fps - (time.monotonic() - frame_started)
            if remaining > 0:
                time.sleep(remaining)
    finally:
        writer.release()

    print(f'Wrote {frame_index} frames to {args.output}')


if __name__ == '__main__':
    main()
