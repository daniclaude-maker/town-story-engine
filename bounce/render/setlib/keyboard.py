"""keyboard: tiny town living inside a real person's keyboard (saved set; metadata in keyboard.json).

Actors walk the dark "street" between key rows around the origin. Behind them (-y) the front row of giant keycaps
stands like buildings, labels on their front faces (W F J SPACE BACKSPACE DELETE, left to right), with two more
rows stepping up behind (letters, then numbers). Far back: the giant's wooden desk, a glowing monitor and a mug.
Key x centres for staging: Z -86, CTRL -71, W -54, F -40, J -26, SPACE 0 (34 wide), BACKSPACE 31, DELETE 56. Key tops at z 5.5.
"""
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane

FRONT = [("Z", -86, 10), ("CTRL", -71, 14), ("W", -54, 10), ("F", -40, 10), ("J", -26, 10), ("SPACE", 0, 32), ("BACKSPACE", 31, 22),
         ("DELETE", 56, 18)]
ROW2 = "Q E R T Y U I O P A S".split()
ROW3 = "1 2 3 4 5 6 7 8 9 0".split()


def _key(B, x, y, z0, w, d, h, body, top):
    S.box("key", (x, y, z0 + h * 0.45), (w, d, h * 0.9), body, bevel=0.9)            # rounded skirt
    S.box("keytop", (x, y + 0.3, z0 + h * 0.93), (w - 1.8, d - 2.2, h * 0.16), top, bevel=0.5)


def build(rng, lk):
    base = _noise_mat("kb_base", "#1b1e24", "#262a31", scale=40.0, rough=0.55, bump=0.05)
    plane("kb_base", -400, -60, 400, 400, 0.0, base)
    desk = _noise_mat("kb_desk", "#8a5a34", "#a8743f", scale=6.0, rough=0.6, bump=0.1)
    plane("kb_desk", -2000, -2000, 2000, 2000, -6.0, desk)
    body, top = mat("kb_key", "#c3cad6", 0.35), mat("kb_keytop", "#eef1f6", 0.3)
    dark, red = mat("kb_key_dark", "#7d8798", 0.4), mat("kb_key_red", "#ef4444", 0.4)
    B = Batch("keys")
    D = 12.0                                                             # key depth (y)
    yF = -4.0 - D / 2                                                    # front row: front faces at y = -4
    for (lab, x, w) in FRONT:
        _key(B, x, yF, 0.0, w, D, 5.5, red if lab == "DELETE" else (dark if len(lab) > 1 else body), top)
        K.text(lab, (x, yF + D / 2 + 0.06, 2.8), 2.6 if len(lab) < 6 else 2.0, "#1f2937")
    y2, y3 = yF - D - 2.0, yF - 2 * (D + 2.0)
    for i, lab in enumerate(ROW2):
        x = -75 + i * 14
        _key(B, x, y2, 2.5, 11, D, 5.5, body, top)
        K.text(lab, (x, y2 + D / 2 + 0.06, 5.3), 2.6, "#1f2937")
    for i, lab in enumerate(ROW3):
        x = -68 + i * 14
        _key(B, x, y3, 5.0, 11, D, 5.5, body, top)
        K.text(lab, (x, y3 + D / 2 + 0.06, 7.8), 2.6, "#1f2937")
    # keyboard case: frame around the keys, the street runs along x in front of the first row
    case = mat("kb_case", "#2b2f37", 0.5)
    B.box((0, y3 - D / 2 - 3, 6.0), (210, 4, 12), case)
    for sx in (-1, 1):
        B.box((sx * 104, -20, 3.0), (4, 46, 9), case)
    B.build()
    # the giant's world, far away: desk edge, wall, monitor, mug
    W = Batch("giant_room")
    wall = mat("kb_wall", "#d9cbb8", 0.8)
    W.box((0, -420, 1400), (4000, 10, 3000), wall)
    for sx in (-1, 1):
        W.box((sx * 1600, 0, 1400), (10, 3000, 3000), wall)
    W.box((0, -260, 40), (420, 30, 18), mat("kb_mon_stand", "#1f2937", 0.4))
    W.box((0, -250, 160), (360, 14, 220), mat("kb_mon", "#111827", 0.4))
    W.build()
    glow = emit_mat("kb_screen", "#3b82f6", 0.9)
    plane_scr = S.box("kb_screen", (0, -242.8, 160), (340, 0.5, 200), glow, bevel=0)
    plane_scr.visible_shadow = False
    M = Batch("mug")
    M.cone((170, -110, -6.0), 32, 32, 70, mat("kb_mug", "#f8fafc", 0.3), sides=28)
    M.cone((170, -110, 60.0), 28, 28, 4, mat("kb_coffee", "#4a2c17", 0.2), sides=28)
    M.build()
    K.text("TYLER", (170, -77.5, 30), 14, "#2563eb")
