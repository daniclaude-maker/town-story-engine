"""Long-lived Blender render worker: renders many segments in ONE Blender process.

    blender -b --python bounce/render/worker.py

Reads one JSON job per line on stdin: {"id": <any>, "argv": [<blender_render.py args after "--">]}, or "QUIT".
Each job runs bounce/render/blender_render.py exactly as a fresh `blender -b --python blender_render.py -- argv`
would (the script starts with read_factory_settings, and every project module is re-imported per job, so no state
leaks between jobs). Saves per segment: the ~3 s Blender start-up, and most of the EEVEE shader compile when the
next segment uses the same set (compiled shaders stay cached in the process).

Prints "@@JOB <id> START", "@@JOB <id> OK <seconds>" or "@@JOB <id> FAIL <message>" and "@@READY" when it wants
the next job. Driven by bounce/tools/farm.py.
"""
import json
import os
import runpy
import sys
import time
import traceback

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normcase(os.path.dirname(os.path.dirname(HERE)))
SCRIPT = os.path.join(HERE, "blender_render.py")


def _purge_project_modules():
    """Forget every module loaded from this project, so the next job imports fresh copies (module-level caches such
    as material dicts would otherwise point at data that read_factory_settings deleted)."""
    for name, mod in list(sys.modules.items()):
        f = getattr(mod, "__file__", None)
        if f and os.path.normcase(os.path.abspath(f)).startswith(ROOT):
            del sys.modules[name]


def _clear_handlers():
    h = bpy.app.handlers
    for lst in (h.frame_change_pre, h.frame_change_post, h.render_pre, h.render_post, h.render_init,
                h.render_complete, h.render_cancel):
        lst.clear()


def say(msg):
    sys.stdout.write("@@" + msg + "\n")
    sys.stdout.flush()


def main():
    base_path = list(sys.path)
    while True:
        say("READY")
        line = sys.stdin.readline()
        if not line or line.strip() == "QUIT":
            break
        job = json.loads(line)
        jid = job["id"]
        say("JOB %s START" % jid)
        t0 = time.time()
        try:
            _clear_handlers()
            _purge_project_modules()
            sys.path[:] = base_path
            sys.argv = ["blender", "--"] + [str(a) for a in job["argv"]]
            runpy.run_path(SCRIPT, run_name="__main__")
            say("JOB %s OK %.2f" % (jid, time.time() - t0))
        except BaseException as e:          # SystemExit included: one bad segment must not kill the worker
            traceback.print_exc()
            sys.stdout.flush()
            say("JOB %s FAIL %s" % (jid, ("%s: %s" % (type(e).__name__, e)).replace("\n", " ")[:300]))


main()
