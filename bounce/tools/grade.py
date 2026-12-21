"""Vivid colour grade applied to rendered frames (post, no re-render needed).

    python bounce/tools/grade.py <src_dir> <dst_dir> [--preset vivid] [--jobs N]

Target look (user references 2026-11-18): saturated, contrasty, warm-lit Roblox renders - bright colour that
reads instantly on a phone, never flat or washed. Order of operations, in display (sRGB) space:
  1. local contrast ("clarity"): luminance detail against a wide blur, so shapes separate from the background
  2. S-curve contrast pivoting on mid grey, with a slightly deeper black point
  3. vibrance: muted colours get a big chroma boost, already-strong colours a small one (no clipping skin/red)
  4. warmth on everything that is not sky-blue (warm subjects against a cool sky = complementary contrast)
"""
import argparse
import glob
import os
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np

PRESETS = {
    # v2 (user 2026-11-18: "slightly brighter, slightly less contrast and saturation, don't change it a lot")
    "vivid": dict(clarity=0.35, clarity_sigma=0.022, contrast=0.30, black=0.012, gamma=0.93, vibrance=0.55,
                  sat=1.05, warm=0.04, shadow_cool=0.0, green_damp=0.3, green_warm=0.10),
    "vivid_v1": dict(clarity=0.45, clarity_sigma=0.022, contrast=0.42, black=0.025, gamma=1.0, vibrance=0.75,
                     sat=1.12, warm=0.05, shadow_cool=0.0, green_damp=0.3, green_warm=0.10),
}


def grade(rgb, p):
    """rgb float32 HxWx3 in 0..1 (sRGB) -> graded."""
    x = rgb
    L = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    # 1. clarity
    sig = p["clarity_sigma"] * x.shape[1]
    blur = cv2.GaussianBlur(L, (0, 0), sig)
    Ln = np.clip(L + p["clarity"] * (L - blur) * (1 - np.abs(2 * L - 1)), 0, 1)
    x = x * ((Ln + 1e-4) / (L + 1e-4))[..., None]
    # 2. contrast S-curve + black point
    s = x * x * (3 - 2 * x)
    x = x + p["contrast"] * (s - x)
    x = (x - p["black"]) / (1 - p["black"])
    x = np.clip(x, 0, 1) ** p.get("gamma", 1.0)          # gamma < 1 lifts the mids (brighter, no clipping)
    # 3. vibrance + saturation
    L = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    mx, mn = x.max(2, keepdims=True), x.min(2, keepdims=True)
    sat = (mx - mn) / (mx + 1e-4)
    green = np.clip((x[..., 1:2] - np.maximum(x[..., 0:1], x[..., 2:3])) * 4, 0, 1)
    k = p["sat"] * (1 + p["vibrance"] * 4 * sat * (1 - sat)) - p["green_damp"] * green
    x = L + (x - L) * k
    x[..., 0:1] += p["green_warm"] * green * x[..., 1:2]          # grass toward yellow-green, like the refs
    # 4. warm the non-sky, cool the deep shadows a touch
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    sky = np.clip((b - np.maximum(r, g)) * 5, 0, 1)
    w = p["warm"] * (1 - sky) * np.clip(L[..., 0] * 2, 0, 1)
    x[..., 0] = r * (1 + w)
    x[..., 2] = b * (1 - w)
    sh = p["shadow_cool"] * np.clip(1 - L[..., 0] * 3, 0, 1)
    x[..., 2] += sh
    return np.clip(x, 0, 1)


_LW = np.array([0.2126, 0.7152, 0.0722], np.float32)


def grade_bgr(bgr, p, band=48):
    """Same maths as grade(), on a uint8 BGR frame (cv2 layout) -> uint8 BGR, about 2x faster on many threads.
    Only the clarity blur needs the whole frame; everything else runs in strips of `band` rows, so the temporary
    arrays stay in the CPU cache instead of streaming ~15 full-frame float copies through memory."""
    if isinstance(p, str):
        p = PRESETS[p]
    H, W = bgr.shape[:2]
    f = bgr.astype(np.float32)
    f *= 1.0 / 255
    Lf = f @ _LW[::-1].copy()                                        # luminance (f is BGR)
    blur = cv2.GaussianBlur(Lf, (0, 0), p["clarity_sigma"] * W)
    out = np.empty_like(bgr)
    c, cl, bk, gm = p["contrast"], p["clarity"], p["black"], p.get("gamma", 1.0)
    for y0 in range(0, H, band):
        x = f[y0:y0 + band][..., ::-1]                               # RGB view of the strip
        L, bl = Lf[y0:y0 + band], blur[y0:y0 + band]
        Ln = np.clip(L + cl * (L - bl) * (1 - np.abs(2 * L - 1)), 0, 1)
        x = x * ((Ln + 1e-4) / (L + 1e-4))[..., None]                # 1. clarity
        s = x * x * (3 - 2 * x)                                      # 2. contrast + black point + gamma
        x += c * (s - x)
        x -= bk
        x *= 1 / (1 - bk)
        np.clip(x, 0, 1, out=x)
        if gm != 1.0:
            np.power(x, gm, out=x)
        L2 = (x @ _LW)[..., None]                                    # 3. vibrance + saturation
        mx, mn = x.max(2, keepdims=True), x.min(2, keepdims=True)
        sat = (mx - mn) / (mx + 1e-4)
        green = np.clip((x[..., 1:2] - np.maximum(x[..., 0:1], x[..., 2:3])) * 4, 0, 1)
        k = p["sat"] * (1 + p["vibrance"] * 4 * sat * (1 - sat)) - p["green_damp"] * green
        x = L2 + (x - L2) * k
        x[..., 0:1] += p["green_warm"] * green * x[..., 1:2]
        r, g, b = x[..., 0], x[..., 1], x[..., 2]                    # 4. warmth, shadow cool
        sky = np.clip((b - np.maximum(r, g)) * 5, 0, 1)
        w = p["warm"] * (1 - sky) * np.clip(L2[..., 0] * 2, 0, 1)
        x[..., 0] = r * (1 + w)
        x[..., 2] = b * (1 - w)
        if p["shadow_cool"]:
            x[..., 2] += p["shadow_cool"] * np.clip(1 - L2[..., 0] * 3, 0, 1)
        np.clip(x, 0, 1, out=x)
        x *= 255
        x += 0.5
        out[y0:y0 + band] = x[..., ::-1]
    return out


def _one(job):
    src, dst, preset = job
    cv2.imwrite(dst, grade_bgr(cv2.imread(src, cv2.IMREAD_COLOR), PRESETS[preset]))


def grade_files(pairs, preset="vivid", jobs=None):
    # threads, not processes: numpy/cv2 release the GIL, and this is safe to call from any script on Windows
    with ThreadPoolExecutor(jobs or max(1, (os.cpu_count() or 2) - 1)) as ex:
        list(ex.map(_one, [(s, d, preset) for s, d in pairs]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--preset", default="vivid")
    ap.add_argument("--jobs", type=int, default=None)
    a = ap.parse_args()
    os.makedirs(a.dst, exist_ok=True)
    fs = sorted(glob.glob(os.path.join(a.src, "*.png")))
    grade_files([(f, os.path.join(a.dst, os.path.basename(f))) for f in fs], a.preset, a.jobs)
    print("graded", len(fs))
