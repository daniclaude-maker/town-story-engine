"""Builds bounce/clips/lie_door_p3/plan.json (Every Lie Makes You Shorter, Part 3: the sister)."""
import json
import os
import re

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
P = os.path.join(HERE, "plan.json")
SCRIPT = open(os.path.join(HERE, "script.txt")).read()
sents = [s.strip() for s in re.split(r"(?:(?<=[.!?])|(?<=[.!?]['\"]))\s+(?=[A-Z'\"])", SCRIPT.strip()) if s.strip()]
texts = []
for s in sents:
    if s == "Leo asked.":
        texts[-1] += " " + s
    else:
        texts.append(s)

NIGHT_ROOM = dict(set="bedroom", look="hall_night", life=[0, 0])
DAY_ROOM = dict(set="bedroom", life=[0, 0])
DINE = dict(set="dining_room", look="dusk", life=[0, 0])
DINE_DAY = dict(set="dining_room", life=[0, 0])
SCHOOL = dict(set="school_front")

DX, DY = -3.9, -9.85              # the tiny red door in Leo's bedroom wall
LEO_D = [1.2, -7.4, 20]
MIA_D = [-2.6, -7.2, -10]
BRO_D = [5.6, -5.0, -10]
MOM_D = [0.8, -8.8, 55]
SMALL, LIE1, T1, T2 = 2.8, 3.1, 2.3, 1.6     # Mia's sink depths: small, after the lie, truth 1, truth 2


def bdoor(open_at=None, eyes=False, opened=False):
    """The bedroom's tiny red door (frame + leaf); the leaf swings open from open_at (or is open)."""
    hx = DX - 0.4
    out = [{"prop": "red_door_frame", "name": "doorway", "pos": [DX, DY, 0], "scale": 1},
           {"prop": "red_door", "name": "door", "pos": [hx, DY + 0.08, 0], "scale": 1}]
    if opened:
        out[1]["yaw"] = 100
    elif open_at is not None:
        out[1]["path"] = [[0, hx, DY + 0.08, 0, 0, 0, 1], [open_at, hx, DY + 0.08, 0, 0, 0, 1],
                          [open_at + "+0.6", hx, DY + 0.08, 100, 0, 0, 1]]
    if eyes:
        out.append({"prop": "red_eyes", "name": "eyes", "pos": [DX, DY - 0.05, 0.62], "scale": 0.17,
                    **({"show": eyes} if isinstance(eyes, str) else {})})
    return out


def rise(who, to, at, dur=0.4):
    return {"who": who, "do": "sink", "to": to, "dur": dur, "at": at}


def f(who, face, at=0):
    return {"who": who, "do": "face", "face": face, "at": at}


def shot(on, size="medium", height="chest", az=0, at=0, world=False, **kw):
    s = {"at": at, "on": on, "size": size, "height": height, "az": az}
    if world:
        s["world_az"] = True
    s.update(kw)
    return s


B = []
# 0 hook: the tiny door bursts open, Leo jumps back
B.append(dict(NIGHT_ROOM, place={"leo": LEO_D},
              props=bdoor(open_at="0.05") + [{"prop": "red_eyes", "name": "glow", "pos": [DX, DY + 0.3, 0.62], "scale": 0.17, "hide": "0.9",
                                                "path": [[0, DX, DY + 0.3, 0, 0.62, 0, 0.17],
                                                         [0.6, DX + 1.0, DY + 1.5, 0, 2.2, 0, 2.2]]}],
              do=[{"who": "leo", "do": "hold", "item": "flashlight", "at": 0},
                  {"who": "leo", "do": "flash", "color": "#ef4444", "peak": 0.6, "at": 0.05},
                  {"who": "leo", "do": "backwards", "dist": 3.2, "dur": 0.7, "at": 0.05},
                  f("leo", "terror", 0.05)],
              signs=[{"text": "MOM... IT'S ME", "pos": [DX + 0.6, DY + 1.0, 2.2], "show": 0, "color": "#e2e8f0", "size": 0.5}],
              sfx=[["door_open", 0.05, 0.8], ["thud", 0.1, 0.6]],
              shots=[shot(["leo", "prop:doorway"], "wide", az=15, world=True)]))
# 1 Mom heard it from the kitchen, and she froze
B.append(dict(DINE, place={"mom": [-3.0, 0.5, 30]},
              do=[{"who": "mom", "do": "hold", "item": "plate", "at": 0},
                  f("mom", "happy"), f("mom", "shock", "w7"),
                  {"who": "mom", "do": "look", "turn": -30, "at": "w7"}],
              sfx=[["ui_glitch", "w7", 0.4]],
              shots=[shot("mom", "medium", az=0)]))
# 2 She knew that voice
B.append(dict(DINE, place={"mom": [-3.0, 0.5, 30]},
              do=[{"who": "mom", "do": "pose", "pose": "hands_on_face", "face": "teary", "at": "w1", "keep": True}],
              shots=[shot("mom", "close", az=10)],
              not_shown={"voice": "she reacts to the voice she heard"}))
# 3 Leo opened the tiny red door, and a girl crawled out
B.append(dict(NIGHT_ROOM, place={"leo": LEO_D, "mia": [DX + 0.3, DY + 0.6, 0, 3.6]},
              props=bdoor(open_at="w1"),
              do=[{"who": "leo", "do": "hold", "item": "flashlight", "at": 0},
                  rise("mia", SMALL, "w6", 0.5), f("mia", "worried", "w6"), f("leo", "shock", "w7")],
              sfx=[["door_open", "w1", 0.7]],
              shots=[shot(["leo", "prop:doorway"], az=-30, world=True),
                     shot(["mia", "prop:doorway"], "close", "ground", -20, at="w6", world=True)],
              not_shown={"crawled": "she comes up out of the tiny doorway"}))
# 4 so small, up to his knees
B.append(dict(NIGHT_ROOM, place={"leo": [1.6, -6.6, -20], "mia": MIA_D + [SMALL]}, props=bdoor(opened=True),
              do=[{"who": "leo", "do": "look", "nod": -30, "at": "w2"}, f("leo", "shock", "w2"), f("mia", "happy")],
              shots=[shot(["leo", "mia"], "wide", "chest", 0, world=True)],
              not_shown={"knees": "her head is at his knees"}))
# 5 "Who are you?" Leo asked.
B.append(dict(NIGHT_ROOM, place={"leo": [1.6, -6.6, -20], "mia": MIA_D + [SMALL]}, props=bdoor(opened=True),
              do=[{"who": "leo", "do": "look", "nod": -30, "at": 0}, f("leo", "sus")],
              shots=[shot("leo", "close", az=0)]))
# 6 "I'm your sister"
B.append(dict(NIGHT_ROOM, place={"leo": [1.6, -6.6, -20], "mia": MIA_D + [SMALL]}, props=bdoor(opened=True),
              do=[f("mia", "teary"), {"who": "mia", "do": "nod", "at": "w2"}],
              signs=[{"text": "SISTER?", "pos": [-2.4, -7.6, 3.6], "show": "w2", "color": "#facc15", "size": 0.6}],
              shots=[shot("mia", "medium", "ground", 0)]))
# 7 But Leo didn't have a sister
B.append(dict(NIGHT_ROOM, place={"leo": [1.6, -6.6, -20], "mia": MIA_D + [SMALL]}, props=bdoor(opened=True),
              do=[{"who": "leo", "do": "pose", "pose": "shrug", "face": "sus", "at": "w2"}],
              shots=[shot("leo", "medium", az=-10)]))
# 8 Mom ran into the room and started crying
B.append(dict(NIGHT_ROOM, place={"mom": [9.5, -3.0, 90], "mia": MIA_D + [SMALL]},
              props=bdoor(opened=True),
              do=[{"who": "mom", "do": "run", "to": [4.2, -3.6], "at": 0},
                  {"who": "mom", "do": "turn", "yaw": 150, "at": "w5"},
                  f("mom", "shock"), f("mom", "teary", "w7")],
              shots=[shot(["mom", "mia"], "wide", az=50, world=True),
                     shot("mom", "close", az=0, at="w7")]))
# 9 "Mia?"
B.append(dict(NIGHT_ROOM, place={"mom": [4.2, -3.6, 150], "mia": MIA_D + [SMALL]}, props=bdoor(opened=True),
              do=[{"who": "mom", "do": "pose", "pose": "hands_on_face", "face": "teary", "at": 0, "keep": True}],
              shots=[shot("mom", "close", az=0)]))
# 10 flashback: Mia disappeared eight years ago, when Leo was four
B.append(dict(DAY_ROOM, place={"mia": [-1.5, -2, 10], "leo": [2.5, -1.5, -20, 1.4]},
              do=[f("mia", "sad"), {"who": "mia", "do": "vanish", "at": "w2"}, f("leo", "shock", "w3")],
              signs=[{"text": "8 YEARS AGO", "pos": [0, -3, 7.2], "show": 0, "color": "#facc15"}],
              sfx=[["ui_pop", "w2", 0.6]],
              shots=[shot(["mia", "leo"], "medium", az=0, world=True)],
              not_shown={"four": "little Leo (smaller) beside her"}))
# 11 when you disappear, everyone forgets you
B.append(dict(SCHOOL, place={"theo": [-1.0, 1.0, 0], "zoe": [-5.0, 0.5, 20], "kai": [3.5, 0.5, -20]},
              do=[{"who": "theo", "do": "vanish", "at": "w3"},
                  f("zoe", "happy"), f("kai", "happy"),
                  {"who": "zoe", "do": "pose", "pose": "shrug", "face": "sus", "at": "w7"},
                  {"who": "kai", "do": "pose", "pose": "shrug", "face": "sus", "at": "w7"}],
              sfx=[["ui_pop", "w3", 0.6]],
              shots=[shot(["zoe", "theo", "kai"], "wide", az=0, world=True)],
              not_shown={"forgets": "the others shrug: who?", "town": "the town's school"},
              life=[0, 0]))
# 12 everyone except your mom
B.append(dict(DINE, place={"mom": [-3.0, 0.5, 30]},
              props=[{"prop": "shelf_photo", "name": "photo", "pos": [-3.6, -3.0, 3.05], "yaw": 0}],
              do=[{"who": "mom", "do": "hold", "item": "plate", "at": 0}, f("mom", "teary")],
              shots=[shot("mom", "medium", az=0)]))
# 13 "Why did you disappear?" Leo asked.
B.append(dict(NIGHT_ROOM, place={"leo": [1.6, -6.6, -20], "mia": MIA_D + [SMALL]}, props=bdoor(opened=True),
              do=[{"who": "leo", "do": "look", "nod": -25, "at": 0}, f("leo", "worried")],
              shots=[shot("leo", "close", az=10)]))
# 14 Mia looked at the floor
B.append(dict(NIGHT_ROOM, place={"mia": MIA_D + [SMALL]}, props=bdoor(opened=True),
              do=[f("mia", "sad"), {"who": "mia", "do": "look", "nod": 30, "at": "w1"}],
              shots=[shot("mia", "close", "ground", 0)]))
# 15 flashback: every day, Mom asked me if I was okay
B.append(dict(DINE_DAY, place={"mom": [-2.6, 0.5, -60], "mia": [2.4, 0.5, 60]},
              do=[f("mom", "worried"), {"who": "mom", "do": "pose", "pose": "hips", "face": "worried", "at": "w3"},
                  f("mia", "happy")],
              signs=[{"text": "OK?", "over": "mom", "show": "w6", "color": "#e2e8f0", "size": 0.6}],
              shots=[shot(["mom", "mia"], "medium", az=0, world=True)]))
# 16 and every day, I said yes (and she shrank)
B.append(dict(DINE_DAY, place={"mom": [-2.6, 0.5, -60], "mia": [2.4, 0.5, 60]},
              do=[{"who": "mia", "do": "pose", "pose": "both_arms_up", "face": "grin", "at": "w3"},
                  {"who": "mia", "do": "sink", "to": 0.8, "dur": 0.4, "at": "w5"}],
              sfx=[["ui_drop", "w5", 0.6]],
              shots=[shot("mia", "medium", az=0)]))
# 17 Leo looked at his brother
B.append(dict(NIGHT_ROOM, place={"leo": [1.6, -6.6, -20], "bro": BRO_D}, props=bdoor(opened=True),
              do=[{"who": "leo", "do": "turn", "yaw": -60, "at": "w1"}, f("leo", "sus", "w1")],
              shots=[shot(["leo", "bro"], "medium", az=-35, world=True)]))
# 18 "That doesn't sound like a big lie."
B.append(dict(NIGHT_ROOM, place={"leo": [1.6, -6.6, -40], "bro": BRO_D}, props=bdoor(opened=True),
              do=[{"who": "leo", "do": "pose", "pose": "shrug", "face": "sus", "at": "w2"}],
              shots=[shot("leo", "close", az=45)]))
# 19 "It's the worst kind," his brother said.
B.append(dict(NIGHT_ROOM, place={"bro": BRO_D}, props=bdoor(opened=True),
              do=[f("bro", "worried"), {"who": "bro", "do": "nod", "at": "w2"}],
              shots=[shot("bro", "close", az=0)]))
# 20 "The kind you tell every single day."
B.append(dict(NIGHT_ROOM, place={"bro": BRO_D}, props=bdoor(opened=True),
              do=[{"who": "bro", "do": "pose", "pose": "point", "face": "worried", "at": "w2"}],
              signs=[{"text": "EVERY DAY", "pos": [4.2, -6.6, 7.0], "show": "w4", "color": "#ef4444", "size": 0.7}],
              shots=[shot("bro", "medium", az=10)]))
# 21 Mia sank a little lower
B.append(dict(NIGHT_ROOM, place={"mia": MIA_D + [SMALL]}, props=bdoor(opened=True),
              do=[f("mia", "sad"), {"who": "mia", "do": "sink", "to": LIE1, "dur": 0.4, "at": "w1"}],
              sfx=[["ui_drop", "w1", 0.6]],
              shots=[shot("mia", "medium", "ground", 0)]))
# 22 "If I tell the truth now, Mom will be sad."
B.append(dict(NIGHT_ROOM, place={"mia": MIA_D + [LIE1], "mom": MOM_D}, props=bdoor(opened=True),
              do=[f("mia", "teary")],
              shots=[shot("mia", "close", "ground", 0), shot(["mia", "mom"], "wide", "chest", 0, at="w6", world=True)]))
# 23 Leo knelt down next to her
B.append(dict(NIGHT_ROOM, place={"leo": [1.2, -7.0, -30], "mia": MIA_D + [LIE1]}, props=bdoor(opened=True),
              do=[{"who": "leo", "do": "sink", "to": 1.3, "dur": 0.5, "at": "w1"}, f("leo", "worried")],
              shots=[shot(["leo", "mia"], "medium", "ground", 0, world=True)],
              not_shown={"knelt": "he gets down low beside her"}))
# 24 "Mom's already sad."
B.append(dict(NIGHT_ROOM, place={"leo": [1.2, -7.0, -30, 1.3], "mia": MIA_D + [LIE1]}, props=bdoor(opened=True),
              do=[f("leo", "sad")],
              shots=[shot("leo", "close", "ground", 0)]))
# 25 "She's been sad for eight years."
B.append(dict(NIGHT_ROOM, place={"mom": MOM_D}, props=bdoor(opened=True),
              do=[f("mom", "teary")],
              shots=[shot("mom", "close", az=0)]))
# 26 Mia took a deep breath
B.append(dict(NIGHT_ROOM, place={"mia": MIA_D + [LIE1]}, props=bdoor(opened=True),
              do=[f("mia", "worried"), {"who": "mia", "do": "look", "nod": -15, "at": "w2"},
                  {"who": "mia", "do": "nod", "at": "w4"}],
              shots=[shot("mia", "close", "ground", 0)],
              not_shown={"breath": "she lifts her head and steadies herself"}))
# 27 "Mom, I wasn't okay."
B.append(dict(NIGHT_ROOM, place={"mia": MIA_D + [LIE1], "mom": MOM_D}, props=bdoor(opened=True),
              do=[f("mia", "teary")],
              shots=[shot(["mia", "mom"], "wide", "chest", 0, world=True)]))
# 28 "I was scared and lonely, and I didn't want you to worry."
B.append(dict(NIGHT_ROOM, place={"mia": MIA_D + [LIE1], "mom": MOM_D}, props=bdoor(opened=True),
              do=[f("mia", "teary"), f("mom", "teary", "w8")],
              shots=[shot("mia", "close", "ground", 0), shot("mom", "close", az=0, at="w8")]))
# 29 she grew a little
B.append(dict(NIGHT_ROOM, place={"mia": MIA_D + [LIE1]}, props=bdoor(opened=True),
              do=[rise("mia", T1, "w1"), f("mia", "joy", "w1")],
              sfx=[["boing", "w1", 0.5]],
              shots=[shot("mia", "medium", "ground", 10)]))
# 30 "I missed you every single day."
B.append(dict(NIGHT_ROOM, place={"mia": MIA_D + [T1], "mom": MOM_D}, props=bdoor(opened=True),
              do=[f("mia", "teary")],
              shots=[shot("mia", "close", "ground", 0)]))
# 31 she grew a little more
B.append(dict(NIGHT_ROOM, place={"mia": MIA_D + [T1]}, props=bdoor(opened=True),
              do=[rise("mia", T2, "w1"), f("mia", "joy", "w1")],
              sfx=[["boing", "w1", 0.5]],
              shots=[shot("mia", "medium", "ground", -10)]))
# 32 Mom hugged her, and Mia shot up to full size
B.append(dict(NIGHT_ROOM, place={"mom": [-0.2, -7.2, 60], "mia": [-2.6, -7.2, -60, T2]}, props=bdoor(opened=True),
              do=[{"who": "mia", "do": "pop", "at": "w2"}, f("mia", "joy", "w2"),
                  {"who": "mom", "do": "hug", "to": "mia", "at": "w3", "face": "teary"}],
              sfx=[["whoosh", "w2", 0.6]],
              shots=[shot(["mom", "mia"], "medium", az=0, world=True)]))
# 33 the whole house shook
B.append(dict(NIGHT_ROOM, place={"leo": [4.6, -5.6, -20], "bro": [8.4, -4.8, -30], "mom": [0.2, -6.6, 10],
                                 "mia": [-3.0, -6.8, 10]}, props=bdoor(opened=True),
              do=[f(w, "shock", "w1") for w in ("leo", "bro", "mom", "mia")]
                 + [{"who": "leo", "do": "hop", "at": "w2"}, {"who": "bro", "do": "hop", "at": "w2+0.1"}],
              sfx=[["thud", "w1", 0.9], ["thud", "w3", 0.8]],
              shots=[shot(["leo", "bro", "mom", "mia"], "wide", "chest", 15, world=True)],
              not_shown={"shook": "booming thuds, everyone jolts"}))
# 34 photos of Mia appeared on every shelf
PHOTOS = [{"prop": "shelf_photo", "name": "photos", "pos": [-6.4, -8.9, 4.4], "show": "w4", "scale": 2.0},
          {"prop": "shelf_photo", "name": "photo2", "pos": [3.2, -9.2, 4.4], "show": "w4+0.2", "scale": 1.3},
          {"prop": "shelf_photo", "name": "photo3", "pos": [-6.4, -8.9, 2.2], "show": "w4+0.4", "scale": 2.0}]
B.append(dict(NIGHT_ROOM, place={"mia": [-1.0, -5.0, 20]}, props=bdoor(opened=True) + PHOTOS,
              do=[{"who": "mia", "do": "point", "xy": [-6.4, -8.9], "face": "joy", "at": "w4"}],
              sfx=[["sparkle", "w4", 0.6]],
              shots=[shot(["prop:photos", "prop:photo3", "mia"], "medium", "chest", 0, world=True)]))
# 35 her old bike leaned against the wall
B.append(dict(NIGHT_ROOM, place={"mia": [-4.2, -5.4, -30]},
              props=bdoor(opened=True) + [dict(p, show=0) for p in PHOTOS]
                    + [{"prop": "bike", "name": "bike", "pos": [0.6, -8.8, 0], "yaw": 90, "show": "w2"}],
              do=[f("mia", "joy")],
              sfx=[["sparkle", "w2", 0.5]],
              shots=[shot(["prop:bike", "mia"], "medium", "chest", 0, world=True)],
              not_shown={"wall": "the bedroom wall behind the bike"}))
# 36 And Leo remembered everything
B.append(dict(NIGHT_ROOM, place={"leo": [3.6, -5.4, -20]}, props=bdoor(opened=True),
              do=[f("leo", "shock"), {"who": "leo", "do": "flash", "color": "#ffffff", "peak": 0.5, "at": "w3"},
                  f("leo", "teary", "w3")],
              sfx=[["whoosh", "w3", 0.6]],
              shots=[shot("leo", "close", az=0)]))
# 37 birthday cakes
B.append(dict(DINE_DAY, place={"mia": [-2.8, 0.5, 10], "leo": [2.8, 0.5, -10, 1.4]},
              props=[{"prop": "cake", "name": "cake", "on": "dining_table", "x": 0}],
              do=[{"who": "mia", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": 0},
                  {"who": "leo", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": 0.1}],
              sfx=[["sparkle", 0.1, 0.5]],
              shots=[shot(["mia", "prop:cake", "leo"], "medium", az=0, world=True)]))
# 38 bike rides
B.append(dict(dict(set="park"), place={"mia": [-8, 1, -90]},
              do=[{"who": "mia", "do": "ride", "to": [6, 1], "until": "w1+0.5", "at": 0}, f("mia", "joy")],
              shots=[shot("mia", "wide", "chest", -30, follow=True)],
              life=[1, 1]))
# 39 big sister holding his hand on the first day of school
B.append(dict(SCHOOL, place={"mia": [-2.2, 1.0, 20], "leo": [1.8, 1.2, -20, 1.4]},
              do=[{"who": "mia", "do": "pose", "pose": "hold_forward", "face": "happy", "at": "w1", "keep": True},
                  f("leo", "worried"), f("leo", "happy", "w6")],
              signs=[{"text": "FIRST DAY", "pos": [0, -3, 7.2], "show": "w7", "color": "#facc15"}],
              shots=[shot(["mia", "leo"], "medium", az=0, world=True)],
              not_shown={"hand": "she reaches out to hold little Leo's hand"}))
# 40 that night, Mom set four plates on the table
PLATES = [{"prop": "plate", "name": "plates" if i == 0 else "plate%d" % i, "on": "dining_table", "x": x,
           "show": "w%d+%.1f" % (4, 0.25 * i)} for i, x in enumerate((-6.0, -2.0, 2.0, 6.0))]
B.append(dict(DINE, place={"mom": [0, 0.5, 0]}, props=PLATES,
              do=[{"who": "mom", "do": "hold", "item": "plate", "until": "w4", "at": 0}, f("mom", "joy")],
              sfx=[["ui_pop", "w4", 0.4], ["ui_pop", "w4+0.5", 0.4]],
              shots=[shot(["mom", "prop:plates", "prop:plate3"], "wide", "high", 0, world=True),
                     shot(["prop:plates", "prop:plate1"], "medium", "high", 0, at="w5", world=True)]))
# 41 nobody's plate was empty: all four eat together
FOOD = [{"prop": "burger", "name": "food" if i == 0 else "food%d" % i, "on": "dining_table", "x": x}
        for i, x in enumerate((-6.0, -2.0, 2.0, 6.0))]
B.append(dict(DINE, place={"mom": [-6.0, -1.6, 0], "leo": [-2.0, -1.6, 0], "mia": [2.0, -1.6, 0], "bro": [6.0, -1.6, 0]},
              props=[dict(p, show=0) for p in PLATES] + FOOD,
              do=[f(w, "joy") for w in ("mom", "leo", "mia", "bro")]
                 + [{"who": "mia", "do": "wave", "at": "w2"}],
              shots=[shot(["mom", "bro", "prop:plates"], "wide", "chest", 0, world=True),
                     shot(["prop:food1", "prop:food2", "mia", "leo"], "medium", "high", 0, at="w2", world=True)],
              not_shown={"empty": "every plate has food on it"}))
# 42 but when Leo looked up, Mom was getting shorter
B.append(dict(DINE, place={"leo": [3.2, 0.5, -60], "mom": [-2.6, 0.5, 40]},
              do=[{"who": "leo", "do": "look", "nod": -20, "turn": 0, "at": "w3"}, f("leo", "shock", "w4"),
                  {"who": "mom", "do": "sink", "to": 1.4, "dur": 1.6, "at": "w5"}, f("mom", "worried", "w5")],
              sfx=[["ui_drop", "w6", 0.6]],
              shots=[shot("leo", "close", az=0), shot("mom", "medium", "ground", 0, at="w5")]))
# 43 her head was below the door handle
B.append(dict(DINE, place={"mom": [-2.6, 0.5, 40, 1.4]},
              props=[{"prop": "door_leaf", "name": "door", "pos": [-9.2, 2.2, 0], "yaw": 0}],
              do=[{"who": "mom", "do": "sink", "to": 2.6, "dur": 1.0, "at": "w1"}, f("mom", "terror", "w1")],
              sfx=[["ui_drop", "w1", 0.6]],
              shots=[shot(["mom", "prop:door"], "medium", "chest", 0, world=True)],
              not_shown={"handle": "her head sinks below the middle of the door"}))
# 44 "Mom," Leo whispered.
B.append(dict(DINE, place={"leo": [3.2, 0.5, -40]},
              do=[f("leo", "terror")],
              shots=[shot("leo", "close", az=0)],
              not_shown={"whispered": "a quiet close-up"}))
# 45 "What did you lie about?"
B.append(dict(DINE, place={"leo": [3.2, 0.5, -40], "mom": [-2.6, 0.5, 40, 2.6]},
              do=[{"who": "leo", "do": "look", "nod": -20, "at": 0}, f("leo", "worried")],
              shots=[shot(["leo", "mom"], "medium", "chest", 0, world=True)]))
# 46 Mom looked at the tiny red door and said, "Everything."
B.append(dict(NIGHT_ROOM, place={"mom": [-1.7, -8.2, 20, 2.6]}, props=bdoor(opened=True, eyes="w6"),
              do=[f("mom", "sad"), {"who": "mom", "do": "look", "turn": 50, "at": "w1"},
                  {"who": "mom", "do": "look", "turn": 0, "at": "w8"},
                  f("mom", "teary", "w6")],
              signs=[{"text": "EVERYTHING", "pos": [-1.6, -7.4, 4.2], "show": "w9", "color": "#ef4444", "size": 0.6}],
              sfx=[["ui_glitch", "w9", 0.5]],
              not_shown={"looked": "she glances back at the door behind her"},
              shots=[shot(["mom", "prop:doorway"], "medium", "chest", -20, world=True),
                     shot(["mom", "prop:door"], "close", "ground", -20, at="w4", world=True)]))
# 47 subscribe for part 4
B.append(dict(NIGHT_ROOM, place={"mom": [-2.2, -5.4, 20, 2.6], "leo": [1.8, -7.6, 20]}, props=bdoor(opened=True, eyes=True),
              do=[{"who": "leo", "do": "pose", "pose": "cover", "face": "terror", "at": 0, "keep": True}],
              sfx=[["thud", 0.3, 0.6]],
              shots=[shot(["leo", "mom", "prop:doorway"], "medium", "chest", 10, world=True)]))

for pr in B[46]["props"]:                 # beat 46 names the door: point at the frame (the open leaf is edge-on)
    pr["name"] = {"door": "leaf", "doorway": "door"}.get(pr["name"], pr["name"])
for sh in B[46]["shots"]:
    if isinstance(sh["on"], list):
        sh["on"] = ["prop:door" if o in ("prop:doorway", "prop:door") else o for o in sh["on"]]
assert len(B) == len(texts), (len(B), len(texts))
order = ["text", "set", "look", "place", "flying", "props", "do", "signs", "sfx", "shots", "life", "not_shown"]
for b, t in zip(B, texts):
    b["text"] = t
p = json.load(open(P))
p["beats"] = [{k: b[k] for k in order if k in b} for b in B]
p["belly"] = False
p["cast"] = {"leo": "red", "bro": "remy", "mia": "lily", "mom": "mom", "theo": "theo", "zoe": "zoe", "kai": "kai"}
json.dump(p, open(P, "w"), indent=1)
print(len(B), "beats")
