"""Builds bounce/clips/lie_door/plan.json (Every Lie Makes You Shorter: the tiny red door)."""
import json
import os
import re

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
P = os.path.join(HERE, "plan.json")
SCRIPT = open(os.path.join(HERE, "script.txt")).read()
sents = [s.strip() for s in re.split(r"(?:(?<=[.!?])|(?<=[.!?]['\"]))\s+(?=[A-Z'\"])", SCRIPT.strip()) if s.strip()]

GROUPS = [
    "In this town", "And once you", "One kid lied", "Another said", "At least", "Nobody knew",
    "Leo's older", "He told one", "Nobody had seen", "Mom still", "Until one night", "\"Leo...", "Leo froze",
    "He grabbed", "It was smaller", "Underneath it", "\"If you want", "Leo had never", "But he wanted",
    "So Leo started", "\"I'm a millionaire", "I can fly", "I'm a hundred", "With every lie", "His gaming chair",
    "His lamp", "Finally", "He pushed", "Behind it stood", "Tiny streets", "Thousands", "Then he saw",
    "\"LEO!", "CLOSE THE DOOR", "YOU LET IT OUT", "Behind Leo", "Subscribe",
]
texts, cur = [], None
for s in sents:
    if any(s.startswith(g) for g in GROUPS):
        if cur:
            texts.append(cur)
        cur = s
    else:
        cur = cur + " " + s
texts.append(cur)
assert len(texts) == len(GROUPS), (len(texts), texts)

NIGHT_ROOM = dict(set="bedroom", look="hall_night", life=[0, 0])
DAY_ROOM = dict(set="bedroom", life=[0, 0])
CITY = dict(set="school_front", look="city_night")

DX, DY = -3.9, -9.85             # the tiny red door, in the back wall left of the mirror


def door(s, open_at=None, name="door"):
    """Frame + leaf at scale s; the leaf swings into the room from open_at."""
    hx = DX - 0.4 * s
    fr = {"prop": "red_door_frame", "name": "doorway", "pos": [DX, DY, 0], "scale": s}
    lf = {"prop": "red_door", "name": name, "pos": [hx, DY + 0.08 * s, 0], "scale": s}
    if open_at:
        lf["path"] = [[0, hx, DY + 0.08 * s, 0, 0, 0, s], [open_at, hx, DY + 0.08 * s, 0, 0, 0, s],
                      [open_at + "+0.7", hx, DY + 0.08 * s, 100, 0, 0, s]]
    return [fr, lf]


def door_grow(s0, s1, t1):
    hx0, hx1 = DX - 0.4 * s0, DX - 0.4 * s1
    fr = {"prop": "red_door_frame", "name": "doorway", "pos": [DX, DY, 0], "scale": s0,
          "path": [[0, DX, DY, 0, 0, 0, s0], [t1, DX, DY, 0, 0, 0, s1]]}
    lf = {"prop": "red_door", "name": "door", "pos": [hx0, DY + 0.08 * s0, 0], "scale": s0,
          "path": [[0, hx0, DY + 0.08 * s0, 0, 0, 0, s0], [t1, hx1, DY + 0.08 * s1, 0, 0, 0, s1]]}
    return [fr, lf]


CHAIR = (8.0, -3.0, -30)
LAMP = (2.8, -8.2, 0)


def furn(c0, c1, l0, l1, t1="w2"):
    """gaming chair and lamp growing from scale c0/l0 to c1/l1 (they are 'the furniture')."""
    out = []
    for prop, (x, y, yaw), a, b in (("gaming_chair", CHAIR, c0, c1), ("lamp", LAMP, l0, l1)):
        out.append({"prop": prop, "name": "chair" if prop == "gaming_chair" else "lamp", "pos": [x, y, 0],
                    "yaw": yaw, "scale": a, "path": [[0, x, y, yaw, 0, 0, a], [t1, x, y, yaw, 0, 0, b]]})
    return out


LEO_R = [-0.5, -6.0, 0]
B = []
# 0 hook: a liar slams down into the ground
B.append(dict(set="school_front", place={"jax": [-2.5, 0.5, 15], "theo": [3.5, 0.5, -15]},
              do=[{"who": "jax", "do": "face", "face": "smug", "at": 0},
                  {"who": "jax", "do": "sink", "to": 2.6, "slam": True, "at": "w0+0.1"},
                  {"who": "jax", "do": "face", "face": "shock", "at": "w1"},
                  {"who": "theo", "do": "face", "face": "shock", "at": "w3"}],
              shots=[{"at": 0, "on": "jax", "size": "medium", "height": "ground", "az": 10},
                     {"at": "w5", "on": ["jax", "theo"], "size": "medium", "height": "chest", "az": 0, "world_az": True}],
              life=[2, 1]))
# 1 zero inches: gone forever
B.append(dict(set="school_front", place={"zoe": [0, 0.5, 0], "theo": [4, 0.5, -20]},
              do=[{"who": "zoe", "do": "sink", "to": 3.0, "at": "w1"},
                  {"who": "zoe", "do": "face", "face": "scream", "at": "w1"},
                  {"who": "zoe", "do": "vanish", "at": "w7"},
                  {"who": "theo", "do": "face", "face": "terror", "at": "w8"}],
              signs=[{"text": "0 INCHES", "pos": [0, 0.5, 4.5], "show": "w4", "color": "#ef4444"}],
              shots=[{"at": 0, "on": "zoe", "size": "medium", "height": "chest", "az": 0},
                     {"at": "w8", "on": "theo", "size": "close", "height": "chest", "az": -10}],
              life=[2, 1]))
# 2 one kid lied about his homework, sank to his knees
B.append(dict(set="school_hall", place={"nora": [-2.5, 0.5, 15], "teacher": [2.5, 0.5, -15]},
              do=[{"who": "nora", "do": "hold", "item": "homework", "at": 0},
                  {"who": "nora", "do": "face", "face": "smug", "at": "w2"},
                  {"who": "teacher", "do": "face", "face": "sus", "at": "w4"},
                  {"who": "nora", "do": "sink", "to": 1.3, "slam": True, "at": "w7"},
                  {"who": "nora", "do": "face", "face": "shock", "at": "w8"}],
              shots=[{"at": 0, "on": ["nora", "teacher"], "size": "medium", "height": "chest", "az": 0, "world_az": True},
                     {"at": "w7", "on": "nora", "size": "medium", "height": "ground", "az": 10}],
              life=[0, 1]))
# 3 another said she was sick, vanished in a puff
B.append(dict(DAY_ROOM, place={"mia": [-1.5, 0, 15], "mom": [3, 0.5, -20]},
              do=[{"who": "mia", "do": "pose", "pose": "hands_on_head", "face": "pain", "at": "w2", "keep": True},
                  {"who": "mom", "do": "face", "face": "sus", "at": "w3"},
                  {"who": "mia", "do": "vanish", "at": "w7"},
                  {"who": "mom", "do": "face", "face": "shock", "at": "w9"}],
              shots=[{"at": 0, "on": "mia", "size": "medium", "height": "chest", "az": 0},
                     {"at": "w9", "on": "mom", "size": "medium", "height": "chest", "az": -10}]))
# 4 that's what everyone believed
B.append(dict(set="school_front", place={"kai": [-4.5, 0.5, 15], "theo": [0, 1, 0], "nora": [4.5, 0.5, -15]},
              do=[{"who": w, "do": "nod", "at": i * 0.15} for i, w in enumerate(("kai", "theo", "nora"))]
                 + [{"who": w, "do": "face", "face": "worried", "at": 0} for w in ("kai", "theo", "nora")],
              shots=[{"at": 0, "on": ["kai", "theo", "nora"], "size": "wide", "height": "chest", "az": 0, "world_az": True}],
              life=[2, 1]))
# 5 nobody knew where the missing kids went
B.append(dict(set="school_hall", place={"leo": [0, 0.5, 0], "kai": [-4.5, -1, 20], "theo": [4.5, -1, -20]},
              do=[{"who": "kai", "do": "pose", "pose": "shrug", "face": "blank", "at": "w1"},
                  {"who": "theo", "do": "pose", "pose": "shrug", "face": "worried", "at": "w2"},
                  {"who": "leo", "do": "face", "face": "sad", "at": "w4"}],
              signs=[{"text": "MISSING", "pos": [0, -2, 7.5], "show": "w4", "color": "#ef4444"}],
              shots=[{"at": 0, "on": ["kai", "leo", "theo"], "size": "wide", "height": "chest", "az": 0, "world_az": True}],
              life=[2, 0]))
# 6 Leo's older brother disappeared three years ago
B.append(dict(set="driveway", look="dusk", place={"bro": [-2, 0.5, 15], "leo": [2, 1, -15]},
              do=[{"who": "bro", "do": "wave", "at": 0},
                  {"who": "bro", "do": "face", "face": "happy", "at": 0},
                  {"who": "leo", "do": "face", "face": "joy", "at": 0},
                  {"who": "bro", "do": "vanish", "at": "w3"},
                  {"who": "leo", "do": "face", "face": "shock", "at": "w4"}],
              signs=[{"text": "3 YEARS AGO", "pos": [0, 0, 7.2], "show": 0, "color": "#facc15"}],
              shots=[{"at": 0, "on": ["bro", "leo"], "size": "medium", "height": "chest", "az": 0, "world_az": True}],
              life=[0, 0]))
# 7 one tiny lie about a broken lamp, then gone
B.append(dict(DAY_ROOM, place={"bro": [0, -1, 0], "mom": [4, 0.5, -30]},
              props=[{"prop": "lamp_broken", "name": "lamp", "pos": [-2.8, 0.5, 0]}],
              do=[{"who": "bro", "do": "pose", "pose": "shrug", "face": "grin", "at": "w2"},
                  {"who": "mom", "do": "face", "face": "sus", "at": "w4"},
                  {"who": "bro", "do": "sink", "to": 2.5, "slam": True, "at": "w9"},
                  {"who": "bro", "do": "face", "face": "terror", "at": "w9"},
                  {"who": "bro", "do": "vanish", "at": "w13"}],
              shots=[{"at": 0, "on": ["bro", "prop:lamp"], "size": "medium", "height": "chest", "az": 0, "world_az": True},
                     {"at": "w9", "on": "bro", "size": "medium", "height": "ground", "az": 0}]))
# 8 nobody had seen him since
B.append(dict(DAY_ROOM, place={"leo": [-5.9, -3.0, -90]},
              do=[{"who": "leo", "do": "sit", "on": "bed", "at": 0},
                  {"who": "leo", "do": "face", "face": "teary", "at": 0}],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "chest", "az": -20}]))
# 9 mom still set a plate for him at dinner
B.append(dict(set="dining_room", place={"mom": [-4.2, 0, 30], "leo": [4.2, 0, -30]},
              props=[{"prop": "plate_stack", "name": "plate", "on": "dining_table", "x": 0}],
              do=[{"who": "mom", "do": "point", "xy": [0, -2], "face": "sad", "at": "w3"},
                  {"who": "leo", "do": "face", "face": "sad", "at": "w6"}],
              shots=[{"at": 0, "on": ["mom", "prop:plate"], "size": "medium", "height": "chest", "az": 0, "world_az": True},
                     {"at": "w7", "on": "leo", "size": "medium", "height": "chest", "az": 10}],
              life=[0, 0]))
# 10 one night, a tiny voice under his bed
B.append(dict(NIGHT_ROOM, place={"leo": [-8.6, -3.6, 0]}, props=door(1),
              do=[{"who": "leo", "do": "sleep", "on": "bed", "at": 0},
                  {"who": "leo", "do": "face", "face": "shock", "at": "w5"}],
              shots=[{"at": 0, "on": "leo", "size": "wide", "height": "high", "az": 0},
                     {"at": "w5", "on": "leo", "size": "medium", "height": "top", "az": 10}]))
# 11 "Leo... it's me."
B.append(dict(NIGHT_ROOM, place={"leo": [-8.6, -3.6, 0]}, props=door(1),
              do=[{"who": "leo", "do": "lie", "on": "bed", "face": "terror", "at": 0}],
              signs=[{"text": "LEO... IT'S ME", "pos": [-4.6, 0.5, 1.6], "show": 0, "color": "#e2e8f0", "size": 0.6}],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "top", "az": 20}]))
# 12 Leo froze. He knew that voice.
B.append(dict(NIGHT_ROOM, place={"leo": [-8.6, -3.6, 0]}, props=door(1),
              do=[{"who": "leo", "do": "lie", "on": "bed", "face": "terror", "at": 0},
                  {"who": "leo", "do": "face", "face": "teary", "at": "w2"}],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "top", "az": 0}]))
# 13 flashlight, a tiny red door behind the wall
B.append(dict(NIGHT_ROOM, place={"leo": [0.8, -6.6, -10]}, props=door(1),
              do=[{"who": "leo", "do": "hold", "item": "flashlight", "at": "w1"},
                  {"who": "leo", "do": "face", "face": "sus", "at": "w1"},
                  {"who": "leo", "do": "point", "xy": [DX, DY], "face": "shock", "at": "w5"}],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "chest", "az": -20},
                     {"at": "w6", "on": "prop:doorway", "size": "medium", "height": "ground", "az": 0, "world_az": True}],
              not_shown={"wall": "the bedroom wall: the door is set into it"}))
# 14 smaller than his hand
B.append(dict(NIGHT_ROOM, place={"leo": [-2.6, -8.2, 30]}, props=door(1),
              do=[{"who": "leo", "do": "hold", "item": "flashlight", "at": 0},
                  {"who": "leo", "do": "point", "xy": [DX, DY], "face": "shock", "at": "w1"}],
              shots=[{"at": 0, "on": ["leo", "prop:door"], "size": "medium", "height": "ground", "az": -10, "world_az": True}]))
# 15 a handwritten note
B.append(dict(NIGHT_ROOM, place={"leo": [0.8, -7.0, -10]},
              props=door(1) + [{"prop": "note", "name": "note", "pos": [DX + 0.3, -9.0, 0], "yaw": 15}],
              do=[{"who": "leo", "do": "hold", "item": "flashlight", "at": 0},
                  {"who": "leo", "do": "point", "xy": [DX + 0.3, -9.0], "face": "sus", "at": "w1"}],
              shots=[{"at": 0, "on": "prop:note", "size": "medium", "height": "top", "az": 0, "world_az": True},
                     {"at": "w4", "on": "leo", "size": "medium", "height": "chest", "az": -20}]))
# 16 "become smaller"
B.append(dict(NIGHT_ROOM, place={"leo": [0.8, -7.0, -10]}, props=door(1),
              do=[{"who": "leo", "do": "hold", "item": "note", "at": 0},
                  {"who": "leo", "do": "face", "face": "shock", "at": "w6"}],
              signs=[{"text": "BECOME SMALLER", "over": "leo", "show": "w11", "color": "#ef4444", "size": 0.8}],
              shots=[{"at": 0, "on": "leo", "size": "close", "height": "chest", "az": 0},
                     {"at": "w8", "on": "leo", "size": "medium", "height": "chest", "az": -20}]))
# 17 never told a lie
B.append(dict(NIGHT_ROOM, place={"leo": [0.8, -7.0, -10]}, props=door(1),
              do=[{"who": "leo", "do": "pose", "pose": "think", "face": "worried", "at": 0, "keep": True}],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "chest", "az": 20}]))
# 18 wanted his brother back
B.append(dict(NIGHT_ROOM, place={"leo": [0.8, -7.0, -10]}, props=door(1),
              do=[{"who": "leo", "do": "face", "face": "angry", "at": "w2"},
                  {"who": "leo", "do": "nod", "at": "w4"}],
              shots=[{"at": 0, "on": "leo", "size": "close", "height": "chest", "az": -10}]))
# 19 so Leo started lying
B.append(dict(NIGHT_ROOM, place={"leo": LEO_R}, props=door(1) + furn(1, 1, 1, 1),
              do=[{"who": "leo", "do": "face", "face": "smug", "at": "w2"}],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "chest", "az": 0}]))
# 20 "I'm a millionaire."
B.append(dict(NIGHT_ROOM, place={"leo": LEO_R}, props=door_grow(1, 1.6, "w2") + furn(1, 1.5, 1, 1.5),
              do=[{"who": "leo", "do": "pose", "pose": "both_arms_up", "face": "smug", "at": 0}],
              signs=[{"text": "$1,000,000", "over": "leo", "show": "w1", "color": "#22c55e"}],
              sfx=[["boing", "w2", 0.4]],
              shots=[{"at": 0, "on": "leo", "size": "wide", "height": "ground", "az": 0}]))
# 21 "I can fly."
B.append(dict(NIGHT_ROOM, place={"leo": LEO_R}, props=door_grow(1.6, 2.2, "w2") + furn(1.5, 2.0, 1.5, 2.2),
              do=[{"who": "leo", "do": "hop", "at": 0},
                  {"who": "leo", "do": "pose", "pose": "flex_r", "face": "grin", "at": 0}],
              sfx=[["boing", "w2", 0.4]],
              shots=[{"at": 0, "on": "leo", "size": "wide", "height": "ground", "az": 15}],
              not_shown={"fly": "it's one of his lies: he can't fly"}))
# 22 "I'm a hundred years old."
B.append(dict(NIGHT_ROOM, place={"leo": LEO_R}, props=door_grow(2.2, 2.8, "w4") + furn(2.0, 2.5, 2.2, 2.9, "w4"),
              do=[{"who": "leo", "do": "pose", "pose": "hips", "face": "smug", "at": 0}],
              signs=[{"text": "100 YEARS", "over": "leo", "show": "w2", "color": "#facc15"}],
              sfx=[["boing", "w4", 0.4]],
              shots=[{"at": 0, "on": "leo", "size": "wide", "height": "ground", "az": 20}]))
# 23 the furniture grew enormous around him
B.append(dict(NIGHT_ROOM, place={"leo": LEO_R}, props=door_grow(2.8, 3.6, "w7") + furn(2.5, 3.2, 2.9, 3.6, "w7"),
              do=[{"who": "leo", "do": "look", "nod": -25, "at": "w4"},
                  {"who": "leo", "do": "face", "face": "shock", "at": "w4"}],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "ground", "az": 0}]))
# 24 gaming chair turned into a mountain
B.append(dict(NIGHT_ROOM, place={"leo": [3.0, -2.0, -40]}, props=door(3.6) + furn(3.2, 3.8, 3.6, 3.6, "w4"),
              do=[{"who": "leo", "do": "look", "nod": -30, "at": 0},
                  {"who": "leo", "do": "face", "face": "shock", "at": 0}],
              shots=[{"at": 0, "on": "prop:chair", "size": "medium", "height": "ground", "az": -20, "world_az": True},
                     {"at": "w4", "on": "leo", "size": "medium", "height": "ground", "az": 60}]))
# 25 lamp became a giant tower
B.append(dict(NIGHT_ROOM, place={"leo": [-0.5, -5.0, 20]}, props=door(3.6) + furn(3.8, 3.8, 3.6, 4.3, "w4"),
              do=[{"who": "leo", "do": "look", "nod": -30, "at": 0},
                  {"who": "leo", "do": "face", "face": "shock", "at": 0}],
              shots=[{"at": 0, "on": "prop:lamp", "size": "medium", "height": "ground", "az": 0, "world_az": True},
                     {"at": "w3", "on": "leo", "size": "medium", "height": "ground", "az": -30}]))
# 26 finally small enough to open the door
B.append(dict(NIGHT_ROOM, place={"leo": [0.5, -5.0, 60]}, props=door(3.6) + furn(3.8, 3.8, 4.3, 4.3),
              do=[{"who": "leo", "do": "walk", "to": [-2.2, -6.6], "at": "w1"},
                  {"who": "leo", "do": "face", "face": "joy", "at": "w5"}],
              shots=[{"at": 0, "on": ["leo", "prop:door"], "size": "wide", "height": "chest", "az": 60, "world_az": True}]))
# 27 pushed it open with both hands
B.append(dict(NIGHT_ROOM, place={"leo": [-2.2, -6.6, 40]}, props=door(3.6, open_at="w2") + furn(3.8, 3.8, 4.3, 4.3),
              do=[{"who": "leo", "do": "pose", "pose": "hold_forward", "face": "furious", "at": "w1", "keep": True},
                  {"who": "leo", "do": "flash", "color": "#93c5fd", "peak": 0.5, "at": "w3"}],
              sfx=[["door_open", "w2", 0.7]],
              shots=[{"at": 0, "on": ["leo", "prop:door"], "size": "medium", "height": "chest", "az": -20, "world_az": True}],
              not_shown={"hands": "both arms pushing forward (hold_forward pose)"}))
# 28 behind it stood an entire miniature city
B.append(dict(CITY, place={"leo": [0, 2.5, 0]}, props=[{"prop": "red_door_frame", "name": "doorway", "pos": [-7, 3.5, 0],
                                                        "scale": 3.6}],
              do=[{"who": "leo", "do": "face", "face": "shock", "at": 0},
                  {"who": "leo", "do": "pose", "pose": "hands_on_face", "face": "joy", "at": "w4", "keep": True}],
              shots=[{"at": 0, "on": "leo", "size": "wide", "height": "high", "az": 0},
                     {"at": "w4", "on": "leo", "size": "medium", "height": "chest", "az": 15}],
              life=[1, 2]))
# 29 tiny streets, tiny lights
B.append(dict(CITY, place={"leo": [-6, 2.5, -60]},
              do=[{"who": "leo", "do": "walk", "to": [-1, 2.5], "at": 0},
                  {"who": "leo", "do": "face", "face": "joy", "at": 0}],
              shots=[{"at": 0, "on": "leo", "size": "wide", "height": "ground", "az": -20, "follow": True}],
              life=[4, 2]))
# 30 thousands of kids who told one lie too many
B.append(dict(CITY, place={"kai": [-6, 0, 20], "zoe": [-2, -1.5, 10], "mia": [2, -1.5, -10], "nora": [6, 0, -20],
                           "jax": [-4, 2.5, 15], "theo": [4, 2.5, -15]},
              do=[{"who": w, "do": "face", "face": "sad", "at": 0} for w in ("kai", "zoe", "mia", "nora", "jax", "theo")]
                 + [{"who": "zoe", "do": "wave", "at": "w3"}],
              shots=[{"at": 0, "on": ["kai", "nora", "jax", "theo"], "size": "wide", "height": "high", "az": 0, "world_az": True}],
              life=[5, 2]))
# 31 his brother running toward him, screaming
B.append(dict(CITY, place={"bro": [-14, -1, -90], "leo": [5, 3.5, 70]},
              do=[{"who": "bro", "do": "run", "to": [-1, -1], "at": 0},
                  {"who": "bro", "do": "face", "face": "scream", "at": 0},
                  {"who": "leo", "do": "face", "face": "shock", "at": "w4"}],
              shots=[{"at": 0, "on": "bro", "size": "medium", "height": "chest", "az": 0, "follow": True},
                     {"at": "w6", "on": "leo", "size": "medium", "height": "chest", "az": -10}],
              life=[3, 1]))
# 32 "LEO!"
B.append(dict(CITY, place={"bro": [-1, -1, -60], "leo": [3, 1.5, 60]},
              do=[{"who": "bro", "do": "pose", "pose": "both_arms_up", "face": "scream", "at": 0}],
              shots=[{"at": 0, "on": "bro", "size": "close", "height": "chest", "az": 30}], life=[3, 1]))
# 33 "CLOSE THE DOOR!"
B.append(dict(CITY, place={"bro": [-1, -1, -60]},
              props=[{"prop": "red_door_frame", "name": "door", "pos": [-7, 3.5, 0], "scale": 3.6}],
              do=[{"who": "bro", "do": "point", "xy": [-7, 3.5], "face": "scream", "at": 0}],
              shots=[{"at": 0, "on": ["bro", "prop:door"], "size": "wide", "height": "chest", "az": 0, "world_az": True}], life=[3, 1]))
# 34 "YOU LET IT OUT!"
B.append(dict(CITY, place={"bro": [-1, -1, -60], "leo": [3, 1.5, 60]},
              do=[{"who": "bro", "do": "point", "xy": [3, 1.5], "face": "scream", "at": 0},
                  {"who": "leo", "do": "face", "face": "terror", "at": "w2"}],
              shots=[{"at": 0, "on": "bro", "size": "close", "height": "chest", "az": 30},
                     {"at": "w2", "on": "leo", "size": "close", "height": "chest", "az": -30}], life=[3, 1]))
# 35 behind Leo, two red eyes opened in the dark
EYES = {"prop": "red_eyes", "name": "eyes", "pos": [0, -6, 7.8], "scale": 1.8}
B.append(dict(CITY, place={"leo": [0, 1.5, 0]},
              props=[dict(EYES, show="w3")],
              do=[{"who": "leo", "do": "face", "face": "worried", "at": 0},
                  {"who": "leo", "do": "flash", "color": "#ef4444", "peak": 0.5, "at": "w3"},
                  {"who": "leo", "do": "face", "face": "terror", "at": "w4"}],
              sfx=[["thud", "w3", 0.7]],
              shots=[{"at": 0, "on": ["leo", "prop:eyes"], "size": "wide", "height": "chest", "az": 0, "world_az": True}],
              life=[0, 0]))
# 36 subscribe for part 2
B.append(dict(CITY, place={"leo": [0, 1.5, 0]},
              props=[dict(EYES, path=[[0, 0, -6, 0, 7.8, 0, 1.8], [1.6, 0, -3.5, 0, 7.4, 0, 2.2]])],
              do=[{"who": "leo", "do": "pose", "pose": "cover", "face": "terror", "at": 0, "keep": True}],
              shots=[{"at": 0, "on": ["leo", "prop:eyes"], "size": "medium", "height": "chest", "az": 0, "world_az": True}],
              life=[0, 0]))

assert len(B) == len(texts), (len(B), len(texts))
order = ["text", "set", "look", "place", "flying", "props", "do", "signs", "sfx", "shots", "life", "not_shown"]
for b, t in zip(B, texts):
    b["text"] = t
p = json.load(open(P))
p["beats"] = [{k: b[k] for k in order if k in b} for b in B]
p["cast"] = {"leo": "red", "bro": "remy", "jax": "jax", "theo": "theo", "zoe": "zoe", "nora": "nora",
             "teacher": "teacher", "mia": "mia", "mom": "mom", "kai": "kai"}
json.dump(p, open(P, "w"), indent=1)
print(len(B), "beats")
