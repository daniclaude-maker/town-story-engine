"""candy_store: a bright candy shop (saved set; metadata in candy_store.json).

Back wall (y -10) covered in candy shelves, a big "CANDY" sign above them, glass candy bins on the floor at the sides
(x +-13) and a pink counter on screen-right (x 9..14, y -6..-3). Floor tiles around the origin. Camera side (+y) open.
"""
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane

CANDY = ["#ef4444", "#f59e0b", "#facc15", "#22c55e", "#3b82f6", "#a855f7", "#ec4899", "#06b6d4", "#ffffff"]


def build(rng, lk):
    tiles = [mat("cs_tile_a", "#fdf2f8", 0.4), mat("cs_tile_b", "#fbcfe8", 0.4)]
    B = Batch("candy_store")
    for i in range(-12, 13):
        for j in range(-6, 10):
            B.box((i * 2.0, j * 2.0, -0.1), (2.0, 2.0, 0.2), tiles[(i + j) % 2])
    wall = mat("cs_wall", "#fde68a", 0.7)
    B.box((0, -11.0, 8), (52, 1.0, 16), wall)
    for sx in (-1, 1):
        B.box((sx * 25.5, 0, 8), (1.0, 22, 16), wall)
    wood = mat("cs_shelf", "#f472b6", 0.5)
    cms = [mat("cs_c%d" % i, c, 0.3) for i, c in enumerate(CANDY)]
    for z in (1.5, 4.0, 6.5, 9.0):                                       # shelves full of candy along the back wall
        B.box((0, -9.6, z), (40, 2.2, 0.3), wood)
        for x in range(-19, 20):
            c = cms[int(rng.random() * len(cms))]
            if rng.random() < 0.5:
                B.box((x + rng.uniform(-0.15, 0.15), -9.5, z + 0.75), (0.75, 0.9, 1.2), c)       # candy boxes
            else:
                B.cone((x, -9.5, z + 0.15), 0.42, 0.42, 1.3, c, sides=10)                       # candy jars/tubes
    for sx in (-1, 1):                                                   # floor candy bins
        for k, y in enumerate((-6.0, -2.5)):
            B.box((sx * 14, y, 1.2), (3.0, 3.0, 2.4), mat("cs_bin", "#e0f2fe", 0.15))
            for n in range(14):
                B.cone((sx * 14 + rng.uniform(-1.2, 1.2), y + rng.uniform(-1.2, 1.2), 2.4), 0.35, 0.35, 0.5,
                       cms[int(rng.random() * len(cms))], sides=8)
    B.box((11.5, -4.5, 1.6), (5.0, 3.0, 3.2), mat("cs_counter", "#ec4899", 0.4))
    B.box((11.5, -4.5, 3.25), (5.4, 3.4, 0.2), mat("cs_counter_top", "#fdf2f8", 0.3))
    B.box((11.5, -4.5, 3.8), (1.2, 0.8, 0.9), mat("cs_till", "#374151", 0.4))
    B.build()
    B2 = Batch("cs_sign")
    B2.box((0, -10.3, 12.5), (16, 0.4, 3.2), mat("cs_sign_bg", "#7c3aed", 0.4))
    B2.build()
    K.text("CANDY", (0, -10.0, 11.6), 2.6, "#fde047", emit=2.0)
    for sx in (-1, 1):                                                   # giant lollipops
        S.box("lolly_stick", (sx * 21, -8.0, 3.5), (0.3, 0.3, 7.0), mat("cs_stick", "#ffffff", 0.4))
        S.box("lolly", (sx * 21, -8.0, 8.5), (4.0, 0.6, 4.0), cms[6 if sx < 0 else 4], bevel=1.6)
    S.point((0, 0, 12.0), "#fff1f2", 900.0, 1.0)
