"""obby_tower: inside a giant colourful parkour tower (an original Roblox-style obby; saved set, metadata in
obby_tower.json).

Actors stand on a wide striped platform around the origin (top at z 0, x -35..35, y -8..10). Behind them (-y) the
tower's back wall rises with coloured floor bands; floating jump pads stepping up from left to right, a truss ladder
(x -52), neon-red kill bricks and a red spinner bar (centre x 0, y -10, z 9) fill the space between platform and wall.
The tower sides close in at x = +-64. The world's green baseplate is far below (z -260).
"""
import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane

COLS = ["#22c55e", "#3b82f6", "#a855f7", "#f59e0b", "#ec4899", "#06b6d4"]


def build(rng, lk):
    far = _noise_mat("ob_far", "#4ade80", "#16a34a", scale=8.0, rough=0.9)
    plane("ob_baseplate", -3000, -3000, 3000, 3000, -260.0, far)
    mats = [mat("ob_c%d" % i, c, 0.35) for i, c in enumerate(COLS)]
    wall, grey = mat("ob_wall", "#475569", 0.6), mat("ob_grey", "#94a3b8", 0.4)
    kill = emit_mat("ob_kill", "#ff2d2d", 2.2)
    B = Batch("obby")
    for i, x in enumerate(range(-30, 31, 10)):                     # main platform: coloured stripes, top at z 0
        B.box((x, 1.0, -1.5), (10, 18, 3), mats[i % len(mats)])
    B.box((0, -24, 0), (132, 4, 520), wall)                         # tower back wall
    for k, z in enumerate(range(-240, 241, 22)):                    # coloured floor bands
        B.box((0, -21.85, z), (132, 0.4, 2.2), mats[k % len(mats)])
    for sx in (-1, 1):                                              # tower sides
        B.box((sx * 64, -10, 0), (4, 32, 520), wall)
        for k, z in enumerate(range(-240, 241, 22)):
            B.box((sx * 61.85, -10, z), (0.4, 32, 2.2), mats[(k + 3) % len(mats)])
    pads = [(-44, -12, 4), (-32, -16, 8), (-20, -12, 12), (-8, -17, 16), (6, -12, 20), (20, -16, 24), (34, -12, 28),
            (46, -16, 32), (30, -18, 38), (12, -14, 44), (-6, -18, 50), (-26, -14, 56)]
    for i, (x, y, z) in enumerate(pads):                            # floating jump pads
        B.box((x, y, z - 0.6), (6, 5, 1.2), kill if i in (1, 5, 9) else mats[(i + 2) % len(mats)])
    for x in (-53.5, -50.5):                                        # truss ladder
        B.box((x, -18, 20), (0.6, 0.6, 44), grey)
    for z in range(0, 42, 2):
        B.box((-52, -18, z), (3.0, 0.4, 0.4), grey)
    B.box((0, -10, 4.5), (1.6, 1.6, 9), grey)                       # spinner pole + bar
    B.box((0, -10, 9.4), (44, 1.0, 1.0), kill, yaw=22)
    B.box((40, -8, 14), (8, 1.2, 8), mats[1])                       # wall-hop blocks
    B.box((-40, -8, 18), (8, 1.2, 8), mats[4])
    B.build()
