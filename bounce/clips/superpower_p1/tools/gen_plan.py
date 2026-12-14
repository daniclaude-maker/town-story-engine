"""Builds bounce/clips/superpower_p1/plan.json (Everyone Gets One Superpower, part 1)."""
import json
import os
import re

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

P = os.path.join(HERE, "plan.json")
SCRIPT = open(os.path.join(HERE, "script.txt")).read()
sents = [s.strip() for s in re.split(r"(?:(?<=[.!?])|(?<=[.!?]'))\s+(?=[A-Z'])", SCRIPT.strip()) if s.strip()]
# glue the closing quote to the sentence it closes
fixed = []
for s in sents:
    if s.startswith("'") and fixed and fixed[-1].count("'") % 2 == 1 and not s[1:2].isalpha():
        fixed[-1] += "'"
        s = s[1:].strip()
    if s:
        fixed.append(s)
sents = fixed

GROUPS = [  # first words of each beat -> one beat may hold several sentences
    "In this world", "Some can fly", "Some kids can even", "My name is Leo", "I stood in front",
    "My entire family", "Mom counted", "But nothing happened", "I was the only", "At school",
    "Kids flew", "Even my best", "He told me", "I started believing", "But that night", "I was walking home",
    "A car came", "Its lights", "I closed my eyes", "When I opened", "The rain was frozen", "The cars weren't",
    "One was frozen", "I had somehow", "I touched", "But then I noticed", "Someone else", "A man in a black",
    "His footsteps", "He looked at me", "The last person", "Then a strange",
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


def rain_fall(dur, x=0, y=-6, hide=None):
    r = {"prop": "rain", "name": "streaks", "pos": [x, y, 0], "path": [[0, x, y, 0, 0], [dur, x, y, 0, -25 * dur]]}
    if hide:
        r["hide"] = hide
    return r


def car(x0, x1=None, t1=None):
    out = []
    for prop, nm in (("car", "car"), ("headlight_beams", "beams")):
        c = {"prop": prop, "name": nm, "pos": [x0, CAR_Y, 0], "yaw": -90}
        if x1 is not None:
            c["path"] = [[0, x0, CAR_Y, -90, 0], [t1, x1, CAR_Y, -90, 0]]
        out.append(c)
    return out


FROZEN = {"prop": "rain_frozen", "name": "drops", "pos": [0, -6, 0]}
CAR2 = {"prop": "car2", "name": "cars", "pos": [16, -17.5, 0], "yaw": 90}
CAR_STOP = -7.8                  # front bumper ~1.6 studs from Leo
LEO_F = [0, CAR_Y, 45]
LEO_Z = [0, CAR_Y, -25]
FAM = {"leo": [0, 1, 0], "mom": [-4.2, 0, 30], "dad": [4.2, 0, -30], "grandma": [7.5, -1.5, -30]}
CAKE = {"prop": "cake", "name": "cake", "on": "dining_table", "x": 0}
PAIR = {"leo": [-1.9, CAR_Y, -60], "man": [1.9, CAR_Y, 60]}
NIGHT = dict(set="school_front", look="street_night", life=[0, 0])
FREEZE = dict(set="school_front", look="freeze", life=[0, 0])

B = []
# 0 hook: kids blast off into the sky on their birthday
B.append(dict(set="school_front", place={"kai": [-4, 0.5, 10], "mia": [3.5, -1, -10], "milo": [9, -2, -25],
                                         "leo": [-9.5, 2.5, 30]},
              do=[{"who": "kai", "do": "fly", "h": 6, "dur": 0.5, "at": 0},
                  {"who": "kai", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": 0, "keep": True},
                  {"who": "mia", "do": "fly", "h": 7, "dur": 0.6, "at": 0.25},
                  {"who": "mia", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": 0.25, "keep": True},
                  {"who": "milo", "do": "fly", "h": 8, "dur": 0.6, "at": 0.5},
                  {"who": "leo", "do": "face", "face": "shock", "at": "w2"}],
              sfx=[["rise", 0, 0.6], ["sparkle", "w6", 0.4]], life=[3, 1],
              shots=[{"at": 0, "on": "kai", "size": "wide", "height": "ground", "az": 15, "pose_at": 0.45},
                     {"at": "w4", "on": "leo", "size": "medium", "height": "chest", "az": 20}]))
# 1 fly, invisible, fire
B.append(dict(set="park", place={"mia": [-5, 1, 20], "zoe": [0, 0.5, 0], "ben": [5, 1, -20]},
              do=[{"who": "mia", "do": "fly", "h": 6, "dur": 0.5, "at": "w0"},
                  {"who": "mia", "do": "face", "face": "joy", "at": "w0"},
                  {"who": "zoe", "do": "wave", "at": "w3"},
                  {"who": "zoe", "do": "vanish", "at": "w6"},
                  {"who": "ben", "do": "hold", "item": "fireball", "at": "w8"},
                  {"who": "ben", "do": "face", "face": "grin", "at": "w9"}],
              sfx=[["sparkle", "w6", 0.5]], life=[2, 1],
              shots=[{"at": 0, "on": "mia", "size": "medium", "height": "chest", "az": 20},
                     {"at": "w4", "on": "zoe", "size": "medium", "height": "chest", "az": 0},
                     {"at": "w8", "on": "ben", "size": "close", "height": "chest", "az": -20}]))
# 2 lift a car like paper
B.append(dict(set="school_front", place={"dex": [0, -0.5, 0], "leo": [-8, 2, 35]},
              props=[{"prop": "car2", "name": "car", "pos": [0, -0.5, 5.6], "yaw": 90,
                      "path": [[0, 0, -0.5, 90, 5.6], ["w4", 0, -0.5, 90, 6.0], ["w4+0.3", 0, -0.5, 90, 10.0],
                               ["w6", 0, -0.5, 80, 9.2], ["w9", 0, -0.5, 100, 10.2], ["w11+0.4", 0, -0.5, 90, 9.6]]}],
              do=[{"who": "dex", "do": "pose", "pose": "both_arms_up", "face": "grin", "at": 0, "keep": True},
                  {"who": "leo", "do": "face", "face": "shock", "at": "w6"}],
              sfx=[["boing", "w4", 0.4]], life=[3, 1],
              shots=[{"at": 0, "on": ["dex", "prop:car"], "size": "medium", "height": "ground", "az": 10},
                     {"at": "w7", "on": "leo", "size": "medium", "height": "chest", "az": 25}]))
# 3 my name is Leo, thirteen
B.append(dict(set="bedroom", place={"leo": [0, -1, 0]},
              do=[{"who": "leo", "do": "face", "face": "happy", "at": 0},
                  {"who": "leo", "do": "wave", "at": "w2"},
                  {"who": "leo", "do": "hold", "item": "cake", "at": "w5"}],
              signs=[{"text": "13", "over": "leo", "show": "w7", "color": "#facc15"}], life=[0, 0]))
# 4 in front of the mirror all morning, waiting
B.append(dict(set="bedroom", place={"leo": [0, -4.8, 0]},
              do=[{"who": "leo", "do": "pose", "pose": "flex_r", "face": "furious", "at": "w1", "keep": True},
                  {"who": "leo", "do": "pose", "pose": "think", "face": "worried", "at": "w9", "keep": True}],
              shots=[{"at": 0, "on": "leo", "size": "wide", "height": "chest", "az": 0},
                     {"at": "w7", "on": "leo", "size": "medium", "height": "chest", "az": 25}],
              life=[0, 0]))
# 5 family gathered
B.append(dict(set="dining_room", place=FAM, props=[CAKE],
              do=[{"who": "mom", "do": "face", "face": "joy", "at": 0},
                  {"who": "dad", "do": "face", "face": "happy", "at": 0},
                  {"who": "grandma", "do": "face", "face": "happy", "at": 0},
                  {"who": "leo", "do": "pose", "pose": "flex_r", "face": "furious", "at": "w6", "keep": True}],
              shots=[{"at": 0, "on": ["mom", "leo", "dad"], "size": "wide", "height": "chest", "az": 0, "world_az": True},
                     {"at": "w6", "on": "leo", "size": "medium", "height": "chest", "az": 0}],
              life=[0, 0]))
# 6 countdown 3 2 1
B.append(dict(set="dining_room", place=FAM, props=[CAKE],
              do=[{"who": "mom", "do": "point", "xy": [0, 1], "face": "joy", "at": "w1"},
                  {"who": "leo", "do": "pose", "pose": "both_arms_up", "face": "furious", "at": "w7", "keep": True}],
              signs=[{"text": "3", "over": "leo", "show": "w5", "hide": "w6", "color": "#facc15"},
                     {"text": "2", "over": "leo", "show": "w6", "hide": "w7", "color": "#facc15"},
                     {"text": "1", "over": "leo", "show": "w7", "color": "#facc15"}],
              shots=[{"at": 0, "on": "mom", "size": "medium", "height": "chest", "az": 10},
                     {"at": "w5", "on": "leo", "size": "medium", "height": "chest", "az": 0}],
              life=[0, 0]))
# 7 nothing happened, no sparks, no wings, no glow
B.append(dict(set="dining_room", place=FAM, props=[CAKE],
              do=[{"who": "leo", "do": "pose", "pose": "shrug", "face": "blank", "at": "w1"},
                  {"who": "mom", "do": "face", "face": "worried", "at": "w1"},
                  {"who": "dad", "do": "face", "face": "worried", "at": "w3"},
                  {"who": "grandma", "do": "face", "face": "worried", "at": "w3"},
                  {"who": "leo", "do": "face", "face": "sad", "at": "w7"}],
              not_shown={"sparks": "the joke is that there are none", "wings": "there are none",
                         "glow": "there is none"},
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "chest", "az": 0},
                     {"at": "w3", "on": ["mom", "dad"], "size": "medium", "height": "chest", "az": 0},
                     {"at": "w7", "on": "leo", "size": "close", "height": "chest", "az": 10}],
              life=[0, 0]))
# 8 only person in town without a power
B.append(dict(set="school_front", place={"leo": [0, 0.5, 0], "mia": [-6, -2, 20], "kai": [6, -2, -20],
                                         "ben": [9, 1, -30]},
              flying={"mia": 6, "kai": 8},
              shots=[{"at": 0, "on": ["leo", "mia", "kai"], "size": "wide", "height": "chest", "az": 0, "world_az": True},
                     {"at": "w6", "on": "leo", "size": "medium", "height": "chest", "az": 0}],
              do=[{"who": "leo", "do": "face", "face": "sad", "at": 0},
                  {"who": "ben", "do": "hold", "item": "fireball", "at": 0},
                  {"who": "mia", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": 0, "keep": True}],
              life=[3, 1]))
# 9 everyone laughed
B.append(dict(set="school_hall", place={"leo": [0, 0.5, 0], "jax": [-4, -1.5, 40], "mia": [4, -1.5, -40],
                                        "kai": [-7, 1.5, 70], "zoe": [7, 1.5, -70]},
              do=[{"who": "leo", "do": "face", "face": "teary", "at": 0},
                  {"who": "jax", "do": "point", "xy": [0, 0.5], "face": "joy", "at": "w1"},
                  {"who": "mia", "do": "face", "face": "joy", "at": "w2"},
                  {"who": "kai", "do": "face", "face": "grin", "at": "w2"},
                  {"who": "zoe", "do": "point", "xy": [0, 0.5], "face": "joy", "at": "w3"}],
              shots=[{"at": 0, "on": ["jax", "leo", "mia"], "size": "wide", "height": "chest", "az": 0, "world_az": True},
                     {"at": "w3", "on": "jax", "size": "medium", "height": "chest", "az": -20}],
              life=[2, 0]))
# 10 kids flew over my head
B.append(dict(set="school_front", place={"leo": [0, 2.5, 0], "kai": [-14, -1, -90], "mia": [14, -4.5, 90]},
              flying={"kai": 7, "mia": 8},
              do=[{"who": "kai", "do": "walk", "to": [14, -1], "at": 0},
                  {"who": "mia", "do": "walk", "to": [-14, -4.5], "at": "w1"},
                  {"who": "kai", "do": "face", "face": "smug", "at": 0},
                  {"who": "mia", "do": "face", "face": "grin", "at": 0},
                  {"who": "leo", "do": "look", "nod": -25, "at": "w1"},
                  {"who": "leo", "do": "face", "face": "sad", "at": "w5"}],
              shots=[{"at": 0, "on": "leo", "size": "wide", "height": "ground", "az": 0}],
              life=[2, 1]))
# 11 Max said useless
B.append(dict(set="school_hall", place={"leo": [-2.5, 0.5, -60], "jax": [2.5, 0.5, 60]},
              do=[{"who": "jax", "do": "face", "face": "smug", "at": 0},
                  {"who": "jax", "do": "point", "xy": [-2.5, 0.5], "at": "w5"},
                  {"who": "leo", "do": "face", "face": "sad", "at": "w7"}],
              shots=[{"at": 0, "on": "jax", "size": "medium", "height": "chest", "az": -30},
                     {"at": "w6", "on": "leo", "size": "close", "height": "chest", "az": 30}], life=[2, 1]))
# 12 stay out of the way
B.append(dict(set="school_hall", place={"leo": [-2.5, 0.5, -60], "jax": [2.5, 0.5, 60]},
              do=[{"who": "jax", "do": "pose", "pose": "arms_crossed", "face": "smug", "at": 0, "keep": True},
                  {"who": "leo", "do": "face", "face": "teary", "at": "w4"},
                  {"who": "leo", "do": "look", "nod": 20, "at": "w9"}],
              shots=[{"at": 0, "on": "jax", "size": "medium", "height": "chest", "az": -30},
                     {"at": "w9", "on": "leo", "size": "close", "height": "chest", "az": 30}], life=[2, 1]))
# 13 started believing him
B.append(dict(set="school_hall", place={"leo": [0, -4.5, 0]},
              do=[{"who": "leo", "do": "face", "face": "cry", "at": 0},
                  {"who": "leo", "do": "look", "nod": 20, "at": "w1"}],
              shots=[{"at": 0, "on": "leo", "size": "close", "height": "chest", "az": 15}], life=[2, 0]))
# 14 that night, something terrible
B.append(dict(NIGHT, place={"leo": [-3, 1.5, 0]}, props=[rain_fall(1.9, -2, -2)],
              do=[{"who": "leo", "do": "face", "face": "worried", "at": 0},
                  {"who": "leo", "do": "look", "turn": -30, "at": "w2"},
                  {"who": "leo", "do": "flash", "color": "#e0f2fe", "peak": 0.55, "at": "w4"},
                  {"who": "leo", "do": "shock", "at": "w4"}],
              sfx=[["thud", "w4", 0.4]],
              shots=[{"at": 0, "on": "leo", "size": "wide", "height": "high", "az": 0},
                     {"at": "w4", "on": "leo", "size": "close", "height": "chest", "az": 15}]))
# 15 walking home alone in the rain
B.append(dict(NIGHT, place={"leo": [-12, 1, -90]}, props=[rain_fall(2.1, -4, -2)],
              not_shown={"home": "walking home = on the street on the way home"},
              do=[{"who": "leo", "do": "walk", "to": [-2, 1], "at": 0},
                  {"who": "leo", "do": "face", "face": "sad", "at": 0}],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "chest", "az": -20, "follow": True}]))
# 16 car speeding towards me
B.append(dict(NIGHT, place={"leo": LEO_F}, props=[rain_fall(1.7)] + car(-95, -45, 1.7),
              do=[{"who": "leo", "do": "shock", "at": "w3"},
                  {"who": "leo", "do": "face", "face": "terror", "at": "w3"}],
              shots=[{"at": 0, "on": "prop:car", "size": "wide", "height": "ground", "az": 0},
                     {"at": "w3", "on": "leo", "size": "medium", "height": "chest", "az": -55}]))
# 17 lights blinding, couldn't move
B.append(dict(NIGHT, place={"leo": LEO_F}, props=[rain_fall(2.2)] + car(-45, -24, 2.2),
              do=[{"who": "leo", "do": "flash", "color": "#fff7d6", "peak": 0.75, "half": 3.0, "at": "w2"},
                  {"who": "leo", "do": "pose", "pose": "cover", "face": "terror", "at": "w2", "keep": True}],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "chest", "az": -55},
                     {"at": "w4", "on": "leo", "size": "close", "height": "chest", "az": -55}]))
# 18 closed my eyes
B.append(dict(NIGHT, place={"leo": LEO_F}, props=[rain_fall(2.1)] + car(-24, -12, 2.1),
              do=[{"who": "leo", "do": "pose", "pose": "cover", "face": "sleep", "at": "w1", "keep": True}],
              shots=[{"at": 0, "on": "leo", "size": "close", "height": "chest", "az": -55},
                     {"at": "w4", "on": "leo", "size": "wide", "height": "ground", "az": -55}]))
# 19 opened: everything stopped
stop = [dict(c, path=[[0, -12, CAR_Y, -90, 0], ["w2", CAR_STOP, CAR_Y, -90, 0]]) for c in car(-12)]
B.append(dict(NIGHT, place={"leo": LEO_F},
              props=[rain_fall(0.8, hide="w2"), dict(FROZEN, show="w2")] + stop,
              do=[{"who": "leo", "do": "pose", "pose": "cover", "face": "sleep", "at": 0, "keep": True},
                  {"who": "leo", "do": "flash", "color": "#a5f3fc", "peak": 0.7, "at": "w2"},
                  {"who": "leo", "do": "pose", "pose": "neutral", "face": "shock", "at": "w2"}],
              sfx=[["rise", "w2", 0.6]],
              shots=[{"at": 0, "on": "leo", "size": "close", "height": "chest", "az": -55},
                     {"at": "w3", "on": ["leo", "prop:car"], "size": "wide", "height": "chest", "az": -20, "world_az": True}]))
# 20 the rain was frozen
B.append(dict(FREEZE, place={"leo": LEO_Z}, props=[FROZEN] + car(CAR_STOP),
              do=[{"who": "leo", "do": "look", "nod": -25, "at": 0},
                  {"who": "leo", "do": "face", "face": "shock", "at": "w1"}],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "ground", "az": 0}]))
# 21 the cars weren't moving
B.append(dict(FREEZE, place={"leo": [0, CAR_Y, -40]}, props=[FROZEN, CAR2] + car(CAR_STOP),
              do=[{"who": "leo", "do": "point", "xy": [16, -17.5], "face": "shock", "at": "w1"}],
              shots=[{"at": 0, "on": ["leo", "prop:car"], "size": "medium", "height": "chest", "az": -20, "world_az": True},
                     {"at": "w2", "on": "prop:cars", "size": "wide", "height": "chest", "az": 0, "world_az": True}]))
# 22 one frozen inches away
B.append(dict(FREEZE, place={"leo": [0, CAR_Y, -10]}, props=[FROZEN] + car(CAR_STOP),
              do=[{"who": "leo", "do": "face", "face": "terror", "at": "w2"},
                  {"who": "leo", "do": "look", "turn": -40, "at": "w2"}],
              shots=[{"at": 0, "on": ["leo", "prop:car"], "size": "medium", "height": "chest", "az": -20, "world_az": True},
                     {"at": "w4", "on": "leo", "size": "close", "height": "chest", "az": 10}]))
# 23 stopped time
B.append(dict(FREEZE, place={"leo": LEO_Z}, props=[FROZEN] + car(CAR_STOP),
              do=[{"who": "leo", "do": "pose", "pose": "hands_on_head", "face": "joy", "at": "w2", "keep": True}],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "chest", "az": 0}]))
# 24 touched a raindrop, it hung there
B.append(dict(FREEZE, place={"leo": LEO_Z}, props=[FROZEN] + car(CAR_STOP),
              do=[{"who": "leo", "do": "point", "xy": [0.8, -7.5], "face": "happy", "at": "w1"},
                  {"who": "leo", "do": "face", "face": "joy", "at": "w6"}],
              shots=[{"at": 0, "on": "leo", "size": "close", "height": "chest", "az": 0},
                     {"at": "w6", "on": "leo", "size": "medium", "height": "ground", "az": 0}]))
# 25 noticed something strange
B.append(dict(FREEZE, place={"leo": [0, CAR_Y, -10]}, props=[FROZEN] + car(CAR_STOP),
              do=[{"who": "leo", "do": "face", "face": "sus", "at": "w3"},
                  {"who": "leo", "do": "turn", "yaw": -50, "at": "w3"}],
              shots=[{"at": 0, "on": "leo", "size": "close", "height": "chest", "az": 0}]))
# 26 someone else was moving
B.append(dict(FREEZE, place={"leo": [0, CAR_Y, -45], "man": [36, CAR_Y, 90]}, props=[FROZEN] + car(CAR_STOP),
              do=[{"who": "man", "do": "walk", "to": [28, CAR_Y], "stop": False, "at": 0},
                  {"who": "leo", "do": "face", "face": "shock", "at": "w2"}],
              shots=[{"at": 0, "on": "man", "size": "wide", "height": "chest", "az": -10, "follow": True}]))
# 27 man in a black suit walking towards me
B.append(dict(FREEZE, place={"leo": [0, CAR_Y, -45], "man": [28, CAR_Y, 90]}, props=[FROZEN] + car(CAR_STOP),
              do=[{"who": "man", "do": "walk", "to": [12, CAR_Y], "stop": False, "at": 0},
                  {"who": "leo", "do": "face", "face": "terror", "at": "w7"}],
              shots=[{"at": 0, "on": "man", "size": "medium", "height": "chest", "az": -30, "follow": True},
                     {"at": "w7", "on": "leo", "size": "close", "height": "chest", "az": -10}]))
# 28 his footsteps the only sound
B.append(dict(FREEZE, place={"leo": [0, CAR_Y, -45], "man": [12, CAR_Y, 90]}, props=[FROZEN] + car(CAR_STOP),
              do=[{"who": "man", "do": "walk", "to": [3.8, CAR_Y], "at": 0}],
              shots=[{"at": 0, "on": "man", "size": "wide", "height": "ground", "az": -25, "follow": True},
                     {"at": "w5", "on": "leo", "size": "medium", "height": "chest", "az": -15}]))
# 29 whispered
B.append(dict(FREEZE, place=PAIR, props=[FROZEN] + car(-11),
              do=[{"who": "man", "do": "face", "face": "sus", "at": 0},
                  {"who": "man", "do": "face", "face": "talk", "at": "w5"},
                  {"who": "leo", "do": "face", "face": "terror", "at": "w6"}],
              shots=[{"at": 0, "on": "man", "size": "close", "height": "chest", "az": -30},
                     {"at": "w7", "on": "leo", "size": "close", "height": "chest", "az": 30}]))
# 30 the last person who controlled time destroyed the world
B.append(dict(FREEZE, place=PAIR, props=[FROZEN] + car(-11),
              do=[{"who": "man", "do": "point", "xy": [-1.9, CAR_Y], "face": "talk", "at": 0},
                  {"who": "man", "do": "face", "face": "evil", "at": "w6"},
                  {"who": "leo", "do": "face", "face": "terror", "at": "w6"}],
              shots=[{"at": 0, "on": "man", "size": "close", "height": "chest", "az": -25},
                     {"at": "w6", "on": ["man", "leo"], "size": "medium", "height": "chest", "az": 0, "world_az": True}]))
# 31 symbol glowing on my hand
B.append(dict(FREEZE, place=PAIR, props=[FROZEN] + car(-11),
              do=[{"who": "leo", "do": "hold", "item": "time_mark", "at": "w4"},
                  {"who": "leo", "do": "face", "face": "shock", "at": "w5"}],
              sfx=[["sparkle", "w4", 0.6]],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "chest", "az": 40},
                     {"at": "w4", "on": "leo", "size": "close", "height": "chest", "az": 40}]))

assert len(B) == len(texts), (len(B), len(texts))
order = ["text", "set", "look", "place", "flying", "props", "do", "signs", "sfx", "shots", "life", "not_shown"]
for b, t in zip(B, texts):
    b["text"] = t
p = json.load(open(P))
p["beats"] = [{k: b[k] for k in order if k in b} for b in B]
p["cast"] = {"leo": "red", "kai": "kai", "mia": "mia", "milo": "milo", "dex": "dex", "zoe": "zoe", "ben": "ben",
             "jax": "jax", "mom": "mom", "dad": "dad", "grandma": "grandma", "man": "principal"}
json.dump(p, open(P, "w"), indent=1)
print(len(B), "beats")
