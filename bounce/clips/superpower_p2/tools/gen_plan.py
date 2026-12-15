"""Builds bounce/clips/superpower_p2/plan.json (Everyone Gets One Superpower, part 2)."""
import json
import os
import re

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
P = os.path.join(HERE, "plan.json")
SCRIPT = open(os.path.join(HERE, "script.txt")).read()
sents = [s.strip() for s in re.split(r"(?:(?<=[.!?])|(?<=[.!?]'))\s+(?=[A-Z'])", SCRIPT.strip()) if s.strip()]
fixed = []
for s in sents:
    if s.startswith("'") and fixed and fixed[-1].count("'") % 2 == 1 and not s[1:2].isalpha():
        fixed[-1] += "'"
        s = s[1:].strip()
    if s:
        fixed.append(s)
sents = fixed

GROUPS = [
    "In this world", "But using it", "The man in the black", "The symbol was", "He said", "Use it one",
    "Then he snapped", "The car missed", "And the man", "The next morning", "At school", "Kids were still",
    "Max still", "Then our new", "It was the man", "He looked straight", "At lunch", "He threw",
    "Everyone cheered", "But then he", "Fire spread", "Kids screamed", "But Max was", "Nobody could",
    "Not the flyers", "I looked at", "One more time", "I didn't care", "I stopped time", "The flames froze",
    "The whole cafeteria", "I walked right", "Then I let", "The fire missed", "Max stared", "'You have",
    "This time", "Everyone was looking", "Even the principal", "But the symbol", "And this time", "It was glowing red",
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

CAR_Y = -9.5
CAR_STOP = -7.8


def rain_fall(dur, x=0, y=-6, show=None, hide=None):
    r = {"prop": "rain", "name": "streaks", "pos": [x, y, 0], "path": [[0, x, y, 0, 0], [dur, x, y, 0, -25 * dur]]}
    if show:
        r["show"] = show
    if hide:
        r["hide"] = hide
    return r


def car(x0, x1=None, t1=None, t0=0):
    c = {"prop": "car", "name": "car", "pos": [x0, CAR_Y, 0], "yaw": -90}
    if x1 is not None:
        c["path"] = [[t0, x0, CAR_Y, -90, 0], [t1, x1, CAR_Y, -90, 0]]
    return c


FROZEN = {"prop": "rain_frozen", "name": "drops", "pos": [0, -6, 0]}
LEO_F = [0, CAR_Y, 25]
PAIR = {"leo": [-1.9, CAR_Y, -60], "man": [1.9, CAR_Y, 60]}
NIGHT = dict(set="school_front", look="street_night", life=[0, 0])
FREEZE = dict(set="school_front", look="freeze", life=[0, 0])
MARK = {"who": "leo", "do": "hold", "item": "time_mark"}

# cafeteria: Max gets trapped in the left corner behind a wall of fire that runs front to back
FIRE_A = {"prop": "fire_wall", "name": "flames", "pos": [-6.5, 0.3, 0], "yaw": 90}
FIRE_B = {"prop": "fire_wall", "name": "fire", "pos": [12, 0.3, 0], "yaw": 90}
JAX_T = [-10.5, 0.5, -35]
CAF_KIDS = {"mia": [3, 2.5, 20], "kai": [5.5, -1.5, 10], "zoe": [1, -2, -10], "ben": [7, 2.8, 30]}
ROW = {"ben": [-9, 2.6, 20], "jax": [-4.5, 2.6, -10], "mia": [0, 2.6, 10], "kai": [4.5, 2.6, 0],
       "zoe": [9, 2.6, -10]}
CAF = dict(set="cafeteria", life=[0, 0])
CAF_Z = dict(set="cafeteria", look="freeze_in", life=[0, 0])

B = []
# 0 hook: the car speeds at Leo and he stops time
B.append(dict(NIGHT, place={"leo": LEO_F},
              props=[rain_fall(2.2, hide="w10"), dict(FROZEN, show="w10"),
                     car(-70, CAR_STOP, "w10")],
              do=[{"who": "leo", "do": "face", "face": "terror", "at": 0},
                  {"who": "leo", "do": "pose", "pose": "cover", "face": "terror", "at": "w4", "keep": True},
                  {"who": "leo", "do": "flash", "color": "#a5f3fc", "peak": 0.75, "at": "w10"},
                  {"who": "leo", "do": "pose", "pose": "both_arms_up", "face": "shock", "at": "w10", "keep": True}],
              sfx=[["whoosh", 0, 0.6], ["rise", "w10", 0.7]],
              shots=[{"at": 0, "on": "prop:car", "size": "wide", "height": "ground", "az": 0},
                     {"at": "w4", "on": "leo", "size": "medium", "height": "chest", "az": -35},
                     {"at": "w10", "on": "leo", "size": "medium", "height": "chest", "az": -20}]))
# 1 might destroy everything
B.append(dict(FREEZE, place={"leo": [0, CAR_Y, -25]}, props=[FROZEN, car(CAR_STOP)],
              do=[{"who": "leo", "do": "face", "face": "worried", "at": 0},
                  {"who": "leo", "do": "pose", "pose": "hands_on_head", "face": "terror", "at": "w4", "keep": True}],
              shots=[{"at": 0, "on": "leo", "size": "close", "height": "chest", "az": 0},
                     {"at": "w4", "on": "leo", "size": "wide", "height": "high", "az": 0}]))
# 2 the man grabbed my hand
B.append(dict(FREEZE, place=PAIR, props=[FROZEN, car(-11)],
              do=[{"who": "man", "do": "point", "xy": [-1.9, CAR_Y], "face": "sus", "at": "w6"},
                  dict(MARK, at="w7"),
                  {"who": "leo", "do": "face", "face": "shock", "at": "w6"}],
              shots=[{"at": 0, "on": ["man", "leo"], "size": "wide", "height": "chest", "az": 0, "world_az": True},
                     {"at": "w6", "on": "leo", "size": "close", "height": "chest", "az": 30}]))
# 3 the symbol glowing brighter
B.append(dict(FREEZE, place=PAIR, props=[FROZEN, car(-11)],
              do=[dict(MARK, at=0), {"who": "leo", "do": "flash", "color": "#a5f3fc", "peak": 0.5, "at": "w3"},
                  {"who": "leo", "do": "face", "face": "shock", "at": "w3"}],
              sfx=[["sparkle", "w3", 0.6]],
              shots=[{"at": 0, "on": "leo", "size": "close", "height": "chest", "az": 30}]))
# 4 he said, every time you stop time the mark grows
B.append(dict(FREEZE, place=PAIR, props=[FROZEN, car(-11)],
              do=[dict(MARK, at=0), {"who": "man", "do": "face", "face": "talk", "at": "w2"},
                  {"who": "leo", "do": "face", "face": "worried", "at": "w8"}],
              shots=[{"at": 0, "on": "man", "size": "close", "height": "chest", "az": -30},
                     {"at": "w7", "on": "leo", "size": "medium", "height": "chest", "az": 30}]))
# 5 use it one more time and it controls you
B.append(dict(FREEZE, place=PAIR, props=[FROZEN, car(-11)],
              do=[dict(MARK, at=0), {"who": "man", "do": "point", "xy": [-1.9, CAR_Y], "face": "evil", "at": "w1"},
                  {"who": "leo", "do": "face", "face": "terror", "at": "w6"}],
              signs=[{"text": "1 MORE", "over": "leo", "show": "w2", "color": "#ef4444"}],
              shots=[{"at": 0, "on": "man", "size": "close", "height": "chest", "az": -25},
                     {"at": "w4", "on": "leo", "size": "medium", "height": "chest", "az": 25}]))
# 6 snapped his fingers, time started again
B.append(dict(NIGHT, place=PAIR, props=[dict(FROZEN, hide="w3"), rain_fall(2.4, show="w3"), car(-11)],
              do=[{"who": "man", "do": "pose", "pose": "point", "face": "smug", "at": "w2"},
                  {"who": "man", "do": "flash", "color": "#ffffff", "peak": 0.7, "at": "w3"},
                  {"who": "leo", "do": "face", "face": "shock", "at": "w6"}],
              sfx=[["thud", "w3", 0.5]],
              shots=[{"at": 0, "on": "man", "size": "medium", "height": "chest", "az": -25},
                     {"at": "w6", "on": "leo", "size": "medium", "height": "chest", "az": 25}]))
# 7 the car missed me by inches
B.append(dict(NIGHT, place={"leo": [0, -4.6, -20]}, props=[rain_fall(1.8), car(-11, 40, 0.9)],
              do=[{"who": "leo", "do": "pose", "pose": "cover", "face": "terror", "at": 0, "keep": True},
                  {"who": "leo", "do": "face", "face": "shock", "at": "w4"}],
              sfx=[["whoosh", 0.1, 0.7]],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "ground", "az": -10}]))
# 8 the man was gone
B.append(dict(NIGHT, place={"leo": [-2, -4.6, -40], "man": [2.5, -4.6, 50]}, props=[rain_fall(1.6)],
              do=[{"who": "man", "do": "vanish", "at": "w3"},
                  {"who": "leo", "do": "face", "face": "shock", "at": "w4"}],
              shots=[{"at": 0, "on": ["man", "leo"], "size": "medium", "height": "chest", "az": 0, "world_az": True}]))
# 9 next morning, hid my hand in my pocket
B.append(dict(set="bedroom", place={"leo": [0, -1, 0]},
              do=[{"who": "leo", "do": "face", "face": "worried", "at": 0},
                  {"who": "leo", "do": "pose", "pose": "hips", "face": "sus", "at": "w4", "keep": True}],
              not_shown={"pocket": "his hand goes in his pocket (hands to hips)"},
              shots=[{"at": 0, "on": "leo", "size": "wide", "height": "chest", "az": 0},
                     {"at": "w4", "on": "leo", "size": "medium", "height": "chest", "az": 20}], life=[0, 0]))
# 10 at school nobody knew
B.append(dict(set="school_front", place={"leo": [-10, 2, -90]},
              do=[{"who": "leo", "do": "walk", "to": [-1, 2], "at": 0},
                  {"who": "leo", "do": "face", "face": "sus", "at": 0}],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "chest", "az": -25, "follow": True}],
              life=[3, 1]))
# 11 kids still flying over my head
B.append(dict(set="school_front", place={"leo": [0, 2.5, 0], "kai": [-14, -1, -90], "mia": [14, -4.5, 90]},
              flying={"kai": 7, "mia": 8},
              do=[{"who": "kai", "do": "walk", "to": [14, -1], "at": 0},
                  {"who": "mia", "do": "walk", "to": [-14, -4.5], "at": "w1"},
                  {"who": "kai", "do": "face", "face": "smug", "at": 0},
                  {"who": "mia", "do": "face", "face": "grin", "at": 0},
                  {"who": "leo", "do": "look", "nod": -25, "at": "w1"}],
              shots=[{"at": 0, "on": "leo", "size": "wide", "height": "ground", "az": 0}], life=[2, 1]))
# 12 Max still called me useless
B.append(dict(set="school_hall", place={"leo": [-2.5, 0.5, -60], "jax": [2.5, 0.5, 60]},
              do=[{"who": "jax", "do": "point", "xy": [-2.5, 0.5], "face": "smug", "at": "w1"},
                  {"who": "leo", "do": "face", "face": "sad", "at": "w4"}],
              shots=[{"at": 0, "on": "jax", "size": "medium", "height": "chest", "az": -30},
                     {"at": "w4", "on": "leo", "size": "close", "height": "chest", "az": 30}], life=[2, 1]))
# 13 new principal walked in
B.append(dict(set="school_hall", place={"leo": [-3, 1, -40], "jax": [-6, -1, -50], "man": [9, 0, 90]},
              do=[{"who": "man", "do": "walk", "to": [3, 0], "at": 0},
                  {"who": "leo", "do": "face", "face": "sus", "at": "w3"},
                  {"who": "jax", "do": "face", "face": "shock", "at": "w3"}],
              shots=[{"at": 0, "on": "man", "size": "medium", "height": "chest", "az": -25, "follow": True},
                     {"at": "w4", "on": "leo", "size": "close", "height": "chest", "az": 25}],
              life=[2, 0]))
# 14 it was the man in the black suit
B.append(dict(set="school_hall", place={"leo": [-3, 1, -40], "man": [3, 0, 60]},
              do=[{"who": "man", "do": "face", "face": "sus", "at": 0},
                  {"who": "leo", "do": "face", "face": "terror", "at": "w4"},
                  {"who": "leo", "do": "shock", "at": "w4"}],
              shots=[{"at": 0, "on": "man", "size": "medium", "height": "chest", "az": -20},
                     {"at": "w4", "on": "leo", "size": "close", "height": "chest", "az": 25}], life=[2, 0]))
# 15 looked straight at me and smiled
B.append(dict(set="school_hall", place={"leo": [-3, 1, -40], "man": [3, 0, 60]},
              do=[{"who": "man", "do": "face", "face": "smug", "at": "w5"},
                  {"who": "leo", "do": "face", "face": "worried", "at": "w5"}],
              shots=[{"at": 0, "on": "man", "size": "close", "height": "chest", "az": -30},
                     {"at": "w6", "on": "leo", "size": "close", "height": "chest", "az": 30}], life=[2, 0]))
# 16 lunch: Dex shows off his fire power
B.append(dict(CAF, place=dict(CAF_KIDS, dex=[0, 0.5, 0], leo=[-5, 2.5, -30]),
              do=[{"who": "dex", "do": "hold", "item": "fireball", "at": "w6"},
                  {"who": "dex", "do": "face", "face": "grin", "at": "w6"},
                  {"who": "mia", "do": "face", "face": "joy", "at": "w9"},
                  {"who": "kai", "do": "face", "face": "shock", "at": "w9"}],
              sfx=[["sparkle", "w9", 0.5]],
              shots=[{"at": 0, "on": ["leo", "dex", "mia"], "size": "wide", "height": "chest", "az": 0, "world_az": True},
                     {"at": "w6", "on": "dex", "size": "medium", "height": "chest", "az": 10}]))
# 17 threw a fireball across the cafeteria
B.append(dict(CAF, place={"dex": [3, 0, 60], "mia": [-6, 2.6, -20], "kai": [-10, 0.5, -10]},
              props=[{"prop": "fireball", "name": "fireball", "pos": [1.8, -1, 3], "show": "w2",
                      "path": [[0, 1.8, -1, 0, 3], ["w2", 1.8, -1, 0, 3], ["w2+0.8", -16, -2.5, 0, 5]]}],
              do=[{"who": "dex", "do": "pose", "pose": "point", "face": "grin", "at": "w2", "keep": True}],
              sfx=[["whoosh", "w2", 0.7]],
              shots=[{"at": 0, "on": "dex", "size": "medium", "height": "chest", "az": 0},
                     {"at": "w2+0.2", "on": "prop:fireball", "size": "wide", "height": "chest", "az": 0, "world_az": True}]))
# 18 everyone cheered
B.append(dict(CAF, place=dict(ROW, dex=[3, -2.5, 60]),
              do=[{"who": w, "do": "face", "face": "joy", "at": 0} for w in ("mia", "kai", "zoe", "ben", "jax")]
                 + [{"who": w, "do": "hop", "at": i * 0.12} for i, w in enumerate(("mia", "kai", "zoe", "ben", "jax"))],
              sfx=[["sparkle", 0, 0.4]],
              shots=[{"at": 0, "on": ["jax", "mia", "kai"], "size": "wide", "height": "chest", "az": 0, "world_az": True}]))
# 19 he couldn't stop
B.append(dict(CAF, place={"dex": [0, 0.5, 0], "leo": [-5, 2.5, -30], "mia": [4, 2.5, 20]},
              do=[{"who": "dex", "do": "hold", "item": "fireball", "at": 0},
                  {"who": "dex", "do": "face", "face": "terror", "at": "w2"},
                  {"who": "dex", "do": "flash", "color": "#fb923c", "peak": 0.6, "at": "w3"},
                  {"who": "dex", "do": "shock", "at": "w3"}],
              sfx=[["thud", "w3", 0.5]],
              shots=[{"at": 0, "on": "dex", "size": "close", "height": "chest", "az": 0}]))
# 20 fire spread everywhere
B.append(dict(CAF, place={"dex": [1, -1, 0], "leo": [-3, 2.5, -20], "mia": [4, 2.5, 20]},
              props=[dict(FIRE_A, show="w1"), dict(FIRE_B, show="w2")],
              do=[{"who": "dex", "do": "face", "face": "terror", "at": 0},
                  {"who": "leo", "do": "face", "face": "shock", "at": "w1"},
                  {"who": "mia", "do": "face", "face": "scream", "at": "w2"}],
              sfx=[["whoosh", "w1", 0.7], ["whoosh", "w2", 0.7]],
              shots=[{"at": 0, "on": ["prop:flames", "prop:fire"], "size": "wide", "height": "high", "az": 0, "world_az": True}]))
# 21 kids screamed and ran for the doors
B.append(dict(CAF, place={"zoe": [-5, 1.5, 0], "mia": [-0.5, 1.0, 0], "kai": [3.8, 1.5, 0], "ben": [8, 1.0, 0]},
              props=[FIRE_A, FIRE_B],
              do=[{"who": w, "do": "face", "face": "scream", "at": 0} for w in ("mia", "kai", "zoe", "ben")]
                 + [{"who": "mia", "do": "run", "to": [-0.5, 14], "at": "w2"},
                    {"who": "kai", "do": "run", "to": [3.8, 14], "at": "w2+0.1"},
                    {"who": "zoe", "do": "run", "to": [-5, 14], "at": "w2+0.2"},
                    {"who": "ben", "do": "run", "to": [8, 14], "at": "w2+0.3"}],
              not_shown={"doors": "they run off toward the exit, past the camera"},
              shots=[{"at": 0, "on": ["mia", "kai", "zoe"], "size": "wide", "height": "chest", "az": 0, "world_az": True}]))
# 22 Max trapped behind the flames
B.append(dict(CAF, place={"jax": JAX_T, "leo": [-2, 2, -20]}, props=[FIRE_A, FIRE_B],
              do=[{"who": "jax", "do": "pose", "pose": "hands_on_face", "face": "terror", "at": 0, "keep": True},
                  {"who": "leo", "do": "face", "face": "terror", "at": "w3"}],
              shots=[{"at": 0, "on": ["jax", "prop:flames"], "size": "wide", "height": "chest", "az": 0, "world_az": True},
                     {"at": "w3", "on": "jax", "size": "medium", "height": "chest", "az": 30}]))
# 23 nobody could reach him
B.append(dict(CAF, place={"jax": JAX_T, "leo": [-2, 2, 60], "zoe": [1, -1.5, 70]}, props=[FIRE_A, FIRE_B],
              do=[{"who": "jax", "do": "face", "face": "cry", "at": 0},
                  {"who": "zoe", "do": "face", "face": "worried", "at": 0},
                  {"who": "leo", "do": "face", "face": "worried", "at": 0}],
              shots=[{"at": 0, "on": ["jax", "prop:flames"], "size": "medium", "height": "chest", "az": 10, "world_az": True}]))
# 24 not the flyers, not the strong kids, not even the teachers
B.append(dict(CAF, place={"mia": [-2.5, 1, 45], "dex": [2.5, 0.5, 45], "teacher": [6.5, 2.8, 40]},
              props=[FIRE_A, FIRE_B], flying={"mia": 4},
              do=[{"who": "mia", "do": "backwards", "dist": 2, "dur": 0.6, "at": "w1"},
                  {"who": "mia", "do": "face", "face": "scream", "at": "w1"},
                  {"who": "dex", "do": "pose", "pose": "flex_r", "face": "pain", "at": "w4", "keep": True},
                  {"who": "teacher", "do": "pose", "pose": "hands_on_head", "face": "terror", "at": "w8", "keep": True}],
              shots=[{"at": 0, "on": "mia", "size": "medium", "height": "chest", "az": -20},
                     {"at": "w3", "on": "dex", "size": "medium", "height": "chest", "az": -20},
                     {"at": "w7", "on": "teacher", "size": "medium", "height": "chest", "az": -20}]))
# 25 I looked at my hand
B.append(dict(CAF, place={"leo": [-1, 2, 0]}, props=[FIRE_A, FIRE_B],
              do=[dict(MARK, at=0), {"who": "leo", "do": "face", "face": "worried", "at": "w1"}],
              shots=[{"at": 0, "on": "leo", "size": "close", "height": "chest", "az": 20}]))
# 26 one more time and the mark would control me
B.append(dict(CAF, place={"leo": [-1, 2, 0]}, props=[FIRE_A, FIRE_B],
              do=[dict(MARK, at=0), {"who": "leo", "do": "face", "face": "terror", "at": "w4"}],
              signs=[{"text": "1 MORE", "over": "leo", "show": "w1", "color": "#ef4444"}],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "chest", "az": -15}]))
# 27 I didn't care
B.append(dict(CAF, place={"leo": [-1, 2, 0]}, props=[FIRE_A, FIRE_B],
              do=[{"who": "leo", "do": "face", "face": "angry", "at": 0},
                  {"who": "leo", "do": "nod", "at": "w1"}],
              shots=[{"at": 0, "on": "leo", "size": "close", "height": "chest", "az": 0}]))
# 28 I stopped time
B.append(dict(CAF, place={"leo": [-1, 2, 0]}, props=[FIRE_A, FIRE_B],
              do=[{"who": "leo", "do": "pose", "pose": "both_arms_up", "face": "furious", "at": "w1", "keep": True},
                  {"who": "leo", "do": "flash", "color": "#a5f3fc", "peak": 0.85, "at": "w1"}],
              sfx=[["rise", "w1", 0.8]],
              shots=[{"at": 0, "on": "leo", "size": "wide", "height": "ground", "az": 0}]))
# 29 the flames froze in the air
B.append(dict(CAF_Z, place={"leo": [-1, 2, 60], "jax": JAX_T}, props=[FIRE_A, FIRE_B],
              do=[{"who": "jax", "do": "pose", "pose": "hands_on_face", "face": "terror", "at": 0, "keep": True}],
              shots=[{"at": 0, "on": ["prop:flames", "leo"], "size": "wide", "height": "chest", "az": 20, "world_az": True}]))
# 30 the whole cafeteria went silent
B.append(dict(CAF_Z, place={"leo": [-1, 2, 0], "dex": [3, -1, 0], "zoe": [7, 0.5, 0], "mia": [3.5, 3, -20]},
              props=[FIRE_A, FIRE_B],
              do=[{"who": "dex", "do": "pose", "pose": "hands_on_head", "face": "terror", "at": 0, "keep": True},
                  {"who": "zoe", "do": "pose", "pose": "hands_on_face", "face": "scream", "at": 0, "keep": True},
                  {"who": "mia", "do": "face", "face": "scream", "at": 0}],
              shots=[{"at": 0, "on": ["leo", "dex", "zoe"], "size": "wide", "height": "high", "az": 0, "world_az": True}]))
# 31 walked right through the fire and pulled Max out
B.append(dict(CAF_Z, place={"leo": [-2, -2.5, 68], "jax": [-11.8, -1.2, -35]}, props=[dict(FIRE_A, name="fire")],
              do=[{"who": "jax", "do": "pose", "pose": "hands_on_face", "face": "terror", "at": 0, "keep": True},
                  {"who": "leo", "do": "walk", "to": [-8.0, 2.2], "at": 0},
                  {"who": "leo", "do": "face", "face": "angry", "at": 0},
                  {"who": "jax", "do": "carry", "to": [-4.5, 2.6], "at": "w7"},
                  {"who": "leo", "do": "walk", "to": [-0.5, 2.8], "at": "w7"}],
              shots=[{"at": 0, "on": ["leo", "prop:fire"], "size": "wide", "height": "high", "az": 0, "world_az": True},
                     {"at": "w7", "on": ["leo", "jax"], "size": "medium", "height": "high", "az": -40, "world_az": True}]))
# 32 then I let time go
B.append(dict(CAF, place={"leo": [-0.5, 2.8, 0], "jax": [-4.5, 2.6, 20]}, props=[FIRE_A, FIRE_B],
              do=[{"who": "leo", "do": "flash", "color": "#a5f3fc", "peak": 0.6, "at": "w3"},
                  {"who": "leo", "do": "pose", "pose": "both_arms_up", "face": "furious", "at": 0},
                  {"who": "leo", "do": "pose", "pose": "neutral", "face": "happy", "at": "w4"}],
              sfx=[["rise", "w3", 0.5]],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "chest", "az": 15}]))
# 33 the fire missed us by inches
B.append(dict(CAF, place={"leo": [-0.5, 2.6, 20], "jax": [-4.5, 2.6, 20]}, props=[dict(FIRE_A, name="fire")],
              do=[{"who": "jax", "do": "face", "face": "shock", "at": 0},
                  {"who": "leo", "do": "face", "face": "shock", "at": 0},
                  {"who": "leo", "do": "look", "turn": 40, "at": "w2"}],
              sfx=[["whoosh", "w1", 0.6]],
              shots=[{"at": 0, "on": ["leo", "jax", "prop:fire"], "size": "wide", "height": "chest", "az": -25, "world_az": True}]))
# 34 Max stared with his mouth open
B.append(dict(CAF, place={"jax": [-4.8, 2.4, -60], "leo": [-1.2, 2.4, 60]}, props=[FIRE_A, FIRE_B],
              do=[{"who": "jax", "do": "face", "face": "shock", "at": 0}],
              shots=[{"at": 0, "on": "jax", "size": "close", "height": "chest", "az": 30}]))
# 35 you have a power? he whispered
B.append(dict(CAF, place={"jax": [-4.8, 2.4, -60], "leo": [-1.2, 2.4, 60]}, props=[FIRE_A, FIRE_B],
              do=[{"who": "jax", "do": "face", "face": "talk", "at": 0},
                  {"who": "jax", "do": "point", "xy": [-1.2, 2.4], "at": "w1"},
                  {"who": "jax", "do": "face", "face": "shock", "at": "w4"}],
              shots=[{"at": 0, "on": "jax", "size": "medium", "height": "chest", "az": 30}]))
# 36 this time I told him to stay out of the way
B.append(dict(CAF, place={"jax": [-4.8, 2.4, -60], "leo": [-1.2, 2.4, 60]}, props=[FIRE_A, FIRE_B],
              do=[{"who": "leo", "do": "point", "xy": [-4.8, 2.4], "face": "smug", "at": "w3"},
                  {"who": "jax", "do": "face", "face": "blushing", "at": "w6"}],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "chest", "az": -30},
                     {"at": "w6", "on": ["leo", "jax"], "size": "medium", "height": "chest", "az": 0, "world_az": True}]))
# 37 everyone was looking at me now
B.append(dict(CAF, place={"mia": [-4, -1.5, 0], "kai": [0, -2.5, 0], "zoe": [4, -1.5, 0],
                          "dex": [-7, -0.5, -20], "ben": [7, -0.5, 20]},
              do=[{"who": w, "do": "face", "face": "shock", "at": 0} for w in ("mia", "kai", "zoe", "dex", "ben")],
              shots=[{"at": 0, "on": ["mia", "kai", "zoe"], "size": "wide", "height": "chest", "az": 0, "world_az": True}]))
# 38 even the principal
B.append(dict(CAF, place={"man": [0, -1, 0]},
              do=[{"who": "man", "do": "pose", "pose": "arms_crossed", "face": "smug", "at": 0, "keep": True}],
              shots=[{"at": 0, "on": "man", "size": "medium", "height": "chest", "az": 0}]))
# 39 the symbol had grown bigger
B.append(dict(CAF, place={"leo": [-1, 2, 0]},
              do=[{"who": "leo", "do": "hold", "item": "time_mark", "at": 0},
                  {"who": "leo", "do": "face", "face": "worried", "at": "w5"}],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "chest", "az": -20}]))
# 40 it wasn't glowing blue
B.append(dict(CAF, place={"leo": [-1, 2, 0]},
              do=[dict(MARK, at=0), {"who": "leo", "do": "face", "face": "shock", "at": "w4"}],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "chest", "az": -20}]))
# 41 it was glowing red
B.append(dict(CAF, place={"leo": [-1, 2, 0]},
              do=[{"who": "leo", "do": "hold", "item": "time_mark_red", "at": 0},
                  {"who": "leo", "do": "flash", "color": "#ef4444", "peak": 0.7, "at": "w3"},
                  {"who": "leo", "do": "face", "face": "terror", "at": "w3"}],
              sfx=[["thud", "w3", 0.7]],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "chest", "az": -20}]))

assert len(B) == len(texts), (len(B), len(texts))
order = ["text", "set", "look", "place", "flying", "props", "do", "signs", "sfx", "shots", "life", "not_shown"]
for b, t in zip(B, texts):
    b["text"] = t
p = json.load(open(P))
p["beats"] = [{k: b[k] for k in order if k in b} for b in B]
p["cast"] = {"leo": "red", "jax": "jax", "man": "principal", "dex": "theo", "mia": "mia", "kai": "kai",
             "zoe": "zoe", "ben": "ben", "teacher": "teacher"}
json.dump(p, open(P, "w"), indent=1)
print(len(B), "beats")
