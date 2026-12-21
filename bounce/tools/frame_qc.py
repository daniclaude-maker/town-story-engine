"""Rendered-frame QC (runs after `make_video.py preview`): finds frames where the camera shows nothing, e.g. it sits
inside a wall, counter or body (sp #40 was a solid teal frame) or a shot is aimed at empty floor. Set geometry is
invisible to the plan checks, so this looks at the pixels. usage: python frame_qc.py <clip dir>"""
import os
import sys

from PIL import Image, ImageStat


def _frames(clip, step):
    """Every `step`-th finished frame as a PIL image: from out.mp4 (the fast renderer keeps no frame PNGs), or from
    <clip>/frames when there is no video yet."""
    mp4 = os.path.join(clip, "out.mp4")
    if os.path.exists(mp4):
        import cv2
        cap = cv2.VideoCapture(mp4)
        k = 0
        while True:
            if not cap.grab():
                break
            if k % step == 0:
                ok, im = cap.retrieve()
                if ok:
                    yield k, Image.fromarray(im[..., ::-1])
            k += 1
        return
    fd = os.path.join(clip, "frames")
    files = sorted(os.listdir(fd))
    for i in range(0, len(files), step):
        yield i, Image.open(os.path.join(fd, files[i]))


def scan(clip, step=6, fps=24):
    bad = []
    for i, frame in _frames(clip, step):
        im = frame.convert("L").resize((54, 96))
        top = im.crop((0, 0, 54, 70))                  # above the caption band
        sd = ImageStat.Stat(top).stddev[0]
        if sd < 9.0:
            bad.append((i / fps, sd))
    runs = []
    for t, sd in bad:
        if runs and t - runs[-1][1] <= step / fps + 0.01:
            runs[-1][1] = t
        else:
            runs.append([t, t])
    return runs


if __name__ == "__main__":
    runs = scan(sys.argv[1])
    for a, b in runs:
        print("FRAME %.1f-%.1fs: almost a single flat colour (camera inside something, or aimed at nothing)" % (a, b))
    print(len(runs), "empty-frame problem(s)")
