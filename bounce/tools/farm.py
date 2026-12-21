"""Render farm: a few long-lived Blender workers (bounce/render/worker.py) that share a queue of segment jobs.

    farm = Farm(workers=3)
    farm.run(jobs, on_done)       # jobs: [dict(id=..., argv=[...], group="school_front", weight=frames)]

- Biggest jobs first, so no long segment is left for the end while other workers sit idle.
- A worker prefers jobs on the same set as its last one: EEVEE keeps those shaders compiled.
- A worker that crashes is restarted and its job retried once. Workers are recycled every `recycle` jobs.
on_done(job, ok, seconds, log_tail) is called from the worker's thread as each job finishes.
"""
import collections
import json
import os
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
ROOT = os.path.dirname(B)
WORKER = os.path.join(B, "render", "worker.py")


def blender_exe():
    sys.path.insert(0, ROOT)
    import settings
    return settings.blender_exe()


class _Proc:
    def __init__(self, exe):
        self.p = subprocess.Popen([exe, "-b", "--python", WORKER], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1,
                                  encoding="utf8", errors="replace")
        self.tail = collections.deque(maxlen=80)
        self.jobs = 0

    def wait_for(self, prefix):
        """Read lines until one starts with @@<prefix>; returns it (None if the process died)."""
        for line in self.p.stdout:
            line = line.rstrip("\n")
            if line.startswith("@@" + prefix):
                return line[2:]
            if not line.startswith("@@"):
                self.tail.append(line)
        return None

    def send(self, obj):
        self.p.stdin.write((obj if isinstance(obj, str) else json.dumps(obj)) + "\n")
        self.p.stdin.flush()

    def close(self):
        try:
            self.send("QUIT")
            self.p.stdin.close()
            self.p.wait(timeout=30)
        except Exception:
            self.p.kill()


class Farm:
    def __init__(self, workers=3, recycle=12):
        self.n = max(1, int(workers))
        self.recycle = recycle
        self.exe = blender_exe()
        self.lock = threading.Lock()
        self.procs = []

    def _pick(self, pending, last_group):
        same = [j for j in pending if j.get("group") == last_group]
        pool = same or pending
        j = max(pool, key=lambda j: j.get("weight", 1))
        pending.remove(j)
        return j

    def run(self, jobs, on_done):
        pending = list(jobs)
        retried = set()
        results = {}

        def lane():
            proc, last = None, None
            while True:
                with self.lock:
                    if not pending:
                        break
                    job = self._pick(pending, last)
                if proc is None or proc.p.poll() is not None or proc.jobs >= self.recycle:
                    if proc is not None:
                        proc.close()
                    proc = _Proc(self.exe)
                    with self.lock:
                        self.procs.append(proc)
                if proc.wait_for("READY") is None:
                    ok, secs, msg = False, 0.0, "Blender worker did not start"
                else:
                    proc.tail.clear()
                    t0 = time.time()
                    proc.send(dict(id=job["id"], argv=job["argv"]))
                    proc.jobs += 1
                    line = proc.wait_for("JOB %s START" % job["id"])
                    line = line and proc.wait_for("JOB %s " % job["id"])
                    secs = time.time() - t0
                    ok = bool(line) and " OK " in line
                    msg = line or "Blender crashed"
                if not ok and proc is not None and proc.p.poll() is not None and job["id"] not in retried:
                    retried.add(job["id"])          # the process died (not a script error): fresh worker, once more
                    proc = None
                    with self.lock:
                        pending.append(job)
                    continue
                last = job.get("group")
                tail = list(proc.tail) if proc else []
                if not ok:
                    tail.append(msg)
                results[job["id"]] = ok
                on_done(job, ok, secs, tail)
            if proc is not None:
                proc.close()

        threads = [threading.Thread(target=lane, daemon=True) for _ in range(min(self.n, len(jobs)))]
        for t in threads:
            t.start()
        try:
            for t in threads:
                while t.is_alive():
                    t.join(0.5)          # short waits so Ctrl+C is noticed
        except KeyboardInterrupt:
            for pr in self.procs:        # don't leave Blender running in the background
                if pr.p.poll() is None:
                    pr.p.kill()
            raise
        return results
