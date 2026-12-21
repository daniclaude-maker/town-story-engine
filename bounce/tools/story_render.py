"""Render a segmented story clip end to end.

    python bounce/tools/story_render.py <clip_dir> [--res 540x960] [--samples 12] [--quality preview|final]
                                        [--segs 0,3,5] [--only-post] [--force] [--keep-frames] [--jobs 3]

<clip_dir>/story.py defines SEGMENTS and build(index); timings.json holds word times; audio/vo.wav the voice.

How it runs (fast path, 2026-12):
1. Every segment is baked here in one Python process (about 1 s for a whole video).
2. Segments whose picture inputs did not change since the last render (same bake, size, quality, render code and
   assets) are reused from <clip>/segs/<i>/frames. Only changed segments go to Blender. --force redraws all.
3. A few long-lived Blender workers (tools/farm.py + render/worker.py) draw the rest. No Blender start-up per
   segment, and shaders stay compiled between segments on the same set.
4. As each segment finishes, the CPU finishes it while the GPU keeps drawing: flashes, colour grade, word captions,
   contact-sheet thumbnails, then H.264 -> <clip>/segs/<i>/seg.mp4 (also cached). Nothing is written back to PNG.
5. The audio mix runs alongside; at the end the segment videos are joined without re-encoding, with the sound,
   into <clip>/out.mp4. Contact sheets: <clip>/sheet_NN.jpg (one per 3 s).
--keep-frames also writes every finished frame to <clip>/frames/NNNN.png (slow, only if you need stills).
"""
import argparse
import collections
import glob
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
ROOT = os.path.dirname(B)
sys.path[:0] = [HERE, os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import post  # noqa: E402
import grade  # noqa: E402
import anim  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("clip")
ap.add_argument("--res", default="540x960")
ap.add_argument("--samples", type=int, default=12)
ap.add_argument("--quality", default=None)
ap.add_argument("--segs", default=None, help="only (re)draw these segments, e.g. 0,3,5; the rest are reused")
ap.add_argument("--only-post", action="store_true", help="no drawing: redo grade / captions / sound / encode")
ap.add_argument("--force", action="store_true", help="redraw every segment even if nothing changed")
ap.add_argument("--cache", default="segs", help="folder in the clip for per-segment frames/videos (preview uses its "
                                                  "own, so preview and final don't redraw each other's)")
ap.add_argument("--keep-frames", action="store_true", help="also save finished frames to <clip>/frames")
ap.add_argument("--ambience", action="store_true", help="add per-set ambience beds (off by default: user 2026-11-18)")
ap.add_argument("--jobs", type=int, default=3, help="Blender workers drawing at the same time")
ap.add_argument("--grade", default="vivid", help="colour grade preset from grade.py, or none")
ap.add_argument("--music-db", default="21", help="music bed level under the voice, dB")
args = ap.parse_args()
clip = os.path.abspath(args.clip)
T0 = time.time()
CRF, PRESET = "17", "medium"
THUMB_W = 120


def took(s):
    s = int(round(s))
    return "%dm%02ds" % (s // 60, s % 60) if s >= 60 else "%ds" % s


def sha(*parts):
    h = hashlib.sha1()
    for p in parts:
        h.update(p if isinstance(p, bytes) else json.dumps(p, sort_keys=True, default=str).encode())
        h.update(b"\0")
    return h.hexdigest()


def files_stamp(paths):
    """(name, size, mtime) of every file: changes when any of them is edited."""
    out = []
    for top in paths:
        if os.path.isfile(top):
            st = os.stat(top)
            out.append((os.path.relpath(top, ROOT), st.st_size, int(st.st_mtime)))
            continue
        for d, _dirs, fs in os.walk(top):
            if "__pycache__" in d:
                continue
            for f in fs:
                p = os.path.join(d, f)
                st = os.stat(p)
                out.append((os.path.relpath(p, ROOT), st.st_size, int(st.st_mtime)))
    return sorted(out)


def read(p):
    return open(p).read().strip() if os.path.exists(p) else None


spec = importlib.util.spec_from_file_location("story", os.path.join(clip, "story.py"))
story = importlib.util.module_from_spec(spec)
spec.loader.exec_module(story)
FPS = story.FPS
SEGS = story.SEGMENTS
N = len(SEGS)
todo = set(range(N)) if not args.segs else {int(s) for s in args.segs.split(",")}
seg_dir = lambda i: os.path.join(clip, args.cache, str(i))
frame_range = [story.frames_of(s[1], s[2]) for s in SEGS]

# ------------------------------------------------------------------ 1. bake every segment
bakes = {}
for i in range(N):
    bp = os.path.join(seg_dir(i), "bake.json")
    if args.only_post and os.path.exists(bp):
        bakes[i] = json.load(open(bp))
        continue
    os.environ["SEG"] = str(i)
    data = story.build(i).bake(FPS)
    anim.save(data, bp)
    bakes[i] = json.load(open(bp))      # exactly what Blender will read
print("baked %d segments (%s)" % (N, took(time.time() - T0)), flush=True)

# ------------------------------------------------------------------ 2. what needs drawing
RENDER_CODE = sha(files_stamp([os.path.join(B, "render"), os.path.join(ROOT, "blender")]))
ASSETS = sha(files_stamp([os.path.join(ROOT, "assets", d) for d in os.listdir(os.path.join(ROOT, "assets"))
                          if d not in ("sfx", "fonts", "cache")]))
render_opts = ["--res", args.res, "--samples", str(args.samples), "--blur", "0.0", "--dof", "0"]
if args.quality:
    render_opts += ["--quality", args.quality]
render_key = {i: sha(open(os.path.join(seg_dir(i), "bake.json"), "rb").read(), render_opts, RENDER_CODE, ASSETS,
                     os.environ.get("PAINTED", "")) for i in range(N)}


def frames_of_seg(i):
    return sorted(glob.glob(os.path.join(seg_dir(i), "frames", "*.png")))


def have_render(i):
    f0, f1 = frame_range[i]
    return read(os.path.join(seg_dir(i), "render.key")) == render_key[i] and len(frames_of_seg(i)) >= f1 - f0


need = [] if args.only_post else [i for i in sorted(todo) if args.force or not have_render(i)]
missing = [i for i in range(N) if i not in need and not frames_of_seg(i)]
if missing:
    sys.exit("segment(s) %s were never drawn: run without --segs / --only-post first" % missing)
stale = [i for i in range(N) if i not in need and not have_render(i)]
if stale and not args.only_post:
    print("note: segment(s) %s changed but were not in --segs: using their old pictures" % stale)
reused = N - len(need)
if reused:
    print("%d of %d segments unchanged since the last render: reusing them" % (reused, N), flush=True)

# ------------------------------------------------------------------ 3. sound effects list + audio mix (alongside)
import foley  # noqa: E402
sfx, amb, prev_set = [], [], None
for i, seg in enumerate(SEGS):
    set_name = seg[3]
    base = frame_range[i][0] / FPS
    fx, bed = foley.segment(bakes[i], base, set_name, prev_set)
    sfx += fx
    if bed and args.ambience:          # ambience beds read as hiss/noise to the user: off unless asked for
        amb.append(bed)
    prev_set = set_name
    for e in bakes[i].get("effects", []):
        if e["kind"] == "sfx":
            sfx.append([round(base + e["t"], 3), e["name"], e.get("gain", 1.0), e.get("dur")])
sfx.sort(key=lambda e: e[0])
json.dump(sfx, open(os.path.join(clip, "sfx.json"), "w"))
json.dump(amb, open(os.path.join(clip, "amb.json"), "w"))
tm = json.load(open(os.path.join(clip, "timings.json")))
mix_result = {}


def run_mix():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "audio_tools", "mix.py"), "%.3f" % tm["duration"]],
                       cwd=clip, env=dict(os.environ, MUSIC_DB=args.music_db), capture_output=True, text=True)
    mix_result["r"] = r


mix_thread = threading.Thread(target=run_mix)
mix_thread.start()

# ------------------------------------------------------------------ 4. word captions (one word at a time, lowercase)
words, times = tm["words"], tm["times"]
cp = os.path.join(clip, "captions.json")       # a dub (tools/dub.py): staging keeps the source words, captions
if os.path.exists(cp):                         # show the spoken language
    c = json.load(open(cp, encoding="utf8"))
    words, times = c["words"], c["times"]
caps = []
for k, w in enumerate(words):
    t0 = times[k][0]
    t1 = times[k + 1][0] if k + 1 < len(words) else tm["duration"]
    text = w.strip('".,!?;:¿¡').lower()
    if text:
        caps.append([t0, t1, text, "word"])

# ------------------------------------------------------------------ 5. finishing a segment (CPU, while Blender draws)
POST_CODE = sha(files_stamp([os.path.join(HERE, f) for f in ("post.py", "grade.py", "story_render.py")]))
fdir = os.path.join(clip, "frames")
if args.keep_frames:
    os.makedirs(fdir, exist_ok=True)
frame_pool = ThreadPoolExecutor(max(2, (os.cpu_count() or 4) - 2))
GRADE = None if args.grade == "none" else grade.PRESETS[args.grade]


def post_key(i):
    f0, f1 = frame_range[i]
    t0, t1 = f0 / FPS, f1 / FPS
    mine = [c for c in caps if c[1] > t0 - 1e-6 and c[0] < t1 + 1e-6]
    return sha(read(os.path.join(seg_dir(i), "render.key")), f0, f1, FPS, mine, args.grade, CRF, PRESET, POST_CODE)


def post_segment(i):
    """Raw frames -> flash/caption effects from the bake -> grade -> word captions -> seg.mp4 + thumbnails."""
    d = seg_dir(i)
    key = post_key(i)
    mp4, thumbs_p = os.path.join(d, "seg.mp4"), os.path.join(d, "thumbs.npz")
    if (not args.only_post and not args.keep_frames and read(os.path.join(d, "post.key")) == key
            and os.path.exists(mp4) and os.path.exists(thumbs_p)):
        return "cached"
    f0, f1 = frame_range[i]
    n = f1 - f0
    src = frames_of_seg(i)
    note = ""
    if len(src) != n:
        note = " (had %d frames, expected %d: %s)" % (len(src), n, "padded with the last" if len(src) < n else "cut")
    bake = bakes[i]
    effects, bcaps = bake.get("effects") or [], bake.get("captions") or []
    if not os.path.exists(os.path.join(d, "render.key")):
        effects, bcaps = [], []        # frames from the old renderer: run.py already burned these in

    def one(k):
        im = cv2.imread(src[min(k, len(src) - 1)], cv2.IMREAD_COLOR)
        tl = k / FPS                                       # segment time (what run.py used to burn in)
        im = post.burn_flash(im, effects, tl)
        post.burn_captions(im, bcaps, tl, FPS)
        if GRADE:
            im = grade.grade_bgr(im, GRADE)
        post.burn_captions(im, caps, (f0 + k) / FPS, FPS)  # word captions, video time
        if args.keep_frames:
            cv2.imwrite(os.path.join(fdir, "%04d.png" % (f0 + k + 1)), im)
        return im, post.thumb(im, THUMB_W)

    H, W = cv2.imread(src[0]).shape[:2]
    tmp = mp4 + ".part.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "%dx%d" % (W, H),
                           "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", CRF,
                           "-preset", PRESET, "-video_track_timescale", str(FPS * 1000), tmp],
                          stdin=subprocess.PIPE)
    thumbs = []
    window = collections.deque()
    ahead = 2 * frame_pool._max_workers
    k_next = 0
    while k_next < n or window:
        while k_next < n and len(window) < ahead:
            window.append(frame_pool.submit(one, k_next))
            k_next += 1
        im, th = window.popleft().result()
        ff.stdin.write(im.tobytes())
        thumbs.append(th)
    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError("ffmpeg failed on segment %d" % i)
    os.replace(tmp, mp4)
    np.savez_compressed(thumbs_p, thumbs=np.stack(thumbs))
    open(os.path.join(d, "post.key"), "w").write(key)
    return "finished" + note


post_pool = ThreadPoolExecutor(2)
post_futs = {}

# ------------------------------------------------------------------ 6. draw what changed
for i in range(N):
    if i not in need:
        post_futs[i] = post_pool.submit(post_segment, i)

failed = []
if need:
    import farm
    todo_frames = sum(frame_range[i][1] - frame_range[i][0] for i in need)
    done = {"frames": 0, "segs": 0}
    t_render = time.time()
    lock = threading.Lock()
    jobs = []
    for i in need:
        fd = os.path.join(seg_dir(i), "frames")
        os.makedirs(fd, exist_ok=True)
        for f in glob.glob(os.path.join(fd, "*.png")):
            os.remove(f)
        rk = os.path.join(seg_dir(i), "render.key")
        if os.path.exists(rk):
            os.remove(rk)
        jobs.append(dict(id=i, group=SEGS[i][3], weight=frame_range[i][1] - frame_range[i][0],
                         argv=[os.path.join(seg_dir(i), "bake.json"), fd] + render_opts))

    def on_done(job, ok, secs, tail):
        i = job["id"]
        with lock:
            if ok and len(frames_of_seg(i)) > 0:
                open(os.path.join(seg_dir(i), "render.key"), "w").write(render_key[i])
                post_futs[i] = post_pool.submit(post_segment, i)
            else:
                ok = False
                failed.append(i)
            done["frames"] += job["weight"]
            done["segs"] += 1
            el = time.time() - t_render
            left = el / max(1, done["frames"]) * (todo_frames - done["frames"])
            print("segment %d %s %s  [%d/%d drawn, %s%s]" % (
                i, SEGS[i][0], "ok (%.0fs)" % secs if ok else "FAILED", done["segs"], len(need), took(el),
                ", about %s left" % took(left) if done["segs"] < len(need) else ""), flush=True)
            if not ok:
                print("\n".join(tail[-40:]), flush=True)

    workers = max(1, min(args.jobs, len(need)))
    print("drawing %d segment(s), %d frames, with %d Blender worker(s)..." % (len(need), todo_frames, workers),
          flush=True)
    farm.Farm(workers).run(jobs, on_done)
    print("drawing done in %s" % took(time.time() - t_render), flush=True)
if failed:
    sys.exit("segment(s) %s failed to draw (see above)" % sorted(failed))

# ------------------------------------------------------------------ 7. join: segments + sound -> out.mp4, sheets
states = {}
for i in range(N):
    try:
        states[i] = post_futs[i].result()
    except Exception as e:
        sys.exit("finishing segment %d failed: %s" % (i, e))
post_pool.shutdown()
frame_pool.shutdown()
for i, s in states.items():
    if s != "cached" and s != "finished":
        print("segment %d %s" % (i, s))
mix_thread.join()
r = mix_result["r"]
if r.returncode != 0:
    print(r.stdout[-2000:], r.stderr[-2000:])
    sys.exit("audio mix failed")

lst = os.path.join(clip, args.cache, "concat.txt")
with open(lst, "w", encoding="utf8") as f:
    for i in range(N):
        f.write("file '%s'\n" % os.path.join(seg_dir(i), "seg.mp4").replace("\\", "/").replace("'", "'\\''"))
out = os.path.join(clip, "out.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                "-i", os.path.join(clip, "audio", "final_audio.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], check=True)

for f in glob.glob(os.path.join(clip, "sheet_*.jpg")):
    os.remove(f)
items = []
for i in range(N):
    th = np.load(os.path.join(seg_dir(i), "thumbs.npz"))["thumbs"]
    f0 = frame_range[i][0]
    items += [(f0 + k + 1, th[k]) for k in range(len(th))]
post.sheet_from(items, clip, FPS, per=FPS * 3, cols=8)
for stale_file in ("silent.mp4",):
    p = os.path.join(clip, stale_file)
    if os.path.exists(p):
        os.remove(p)
print("done -> %s   (%s total; %d segment(s) drawn, %d reused)" % (out, took(time.time() - T0), len(need), reused))
