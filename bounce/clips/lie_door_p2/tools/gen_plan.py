"""Builds bounce/clips/lie_door_p2/plan.json (Every Lie Makes You Shorter, Part 2: the lie monster)."""
import json
import os
import re

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
P = os.path.join(HERE, "plan.json")
SCRIPT = open(os.path.join(HERE, "script.txt")).read()
sents = [s.strip() for s in re.split(r"(?:(?<=[.!?])|(?<=[.!?]['\"]))\s+(?=[A-Z'\"])", SCRIPT.strip()) if s.strip()]

GROUPS = [
    "Something came out", "Two red eyes", "His brother grabbed", "\"Run!", "They ran", "Kids screamed",
    "\"What is that", "\"It's every lie", "\"That's where", "The monster crawled", "It was taller", "Leo had one",
    "If lies made", "So he stopped", "\"I'm not", "He grew a little.", "\"I can't fly", "He grew a little more",
    "\"And I'm only", "He shot up", "The monster froze", "Its red eyes", "Then Leo told", "\"Three years",
    "Not my brother", "His brother started", "The ground shook", "Leo grew all", "And the monster started",
    "Smaller.", "Until it was", "All around them", "His brother hugged", "That night", "Mom dropped", "It smashed",
    "Her missing son", "She hugged", "For the first time", "But behind the wall", "And a tiny voice", "Subscribe",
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

CITY = dict(set="school_front", look="city_night")
NIGHT_ROOM = dict(set="bedroom", look="hall_night", life=[0, 0])
DAY_ROOM = dict(set="bedroom", life=[0, 0])
DINE = dict(set="dining_room", look="dusk", life=[0, 0])

GATE = [-7, 3.5]                  # the red doorway in the tiny city (as at the end of part 1)
DOORWAY = {"prop": "red_door_frame", "name": "door", "pos": [GATE[0], GATE[1], 0], "scale": 3.6}
MX, MY = -12.0, -1.5              # where the monster stands in the city
DX, DY = -3.9, -9.85              # the tiny red door in Leo's bedroom wall


def monster(s, s1=None, t1=None, x=MX, y=MY, yaw=60, **kw):
    """The lie monster (base on the ground) at scale s, optionally growing/shrinking to s1 by t1."""
    m = {"prop": "lie_monster", "name": "monster", "pos": [x, y, 0], "yaw": yaw, "scale": s}
    if s1 is not None:
        m["path"] = [[0, x, y, yaw, 0, 0, s], [t1, x, y, yaw, 0, 0, s1]]
    m.update(kw)
    return m


def bdoor(open_at=None, eyes=False):
    """The bedroom's tiny red door (frame + leaf); the leaf swings open from open_at."""
    hx = DX - 0.4
    out = [{"prop": "red_door_frame", "name": "doorway", "pos": [DX, DY, 0], "scale": 1},
           {"prop": "red_door", "name": "door", "pos": [hx, DY + 0.08, 0], "scale": 1}]
    if open_at is not None:
        out[1]["path"] = [[0, hx, DY + 0.08, 0, 0, 0, 1], [open_at, hx, DY + 0.08, 0, 0, 0, 1],
                          [open_at + "+0.9", hx, DY + 0.08, 100, 0, 0, 1]]
    if eyes:
        out.append({"prop": "red_eyes", "name": "eyes", "pos": [DX, DY - 0.05, 0.62], "scale": 0.17,
                    **({"show": eyes} if isinstance(eyes, str) else {})})
    return out


def rise(who, to, at, dur=0.4):
    return {"who": who, "do": "sink", "to": to, "dur": dur, "at": at}


B = []
# 0 hook: the door bursts with red light, Leo stumbles back from it
B.append(dict(CITY, place={"leo": [-3.5, 1.5, 30], "bro": [2.5, 1.0, -20]},
              props=[DOORWAY, {"prop": "red_eyes", "name": "eyes", "pos": [GATE[0], GATE[1] + 0.4, 2.4], "scale": 0.9}],
              do=[{"who": "leo", "do": "flash", "color": "#ef4444", "peak": 0.6, "at": 0.1},
                  {"who": "leo", "do": "backwards", "dist": 2.5, "dur": 0.8, "at": 0.1},
                  {"who": "leo", "do": "face", "face": "terror", "at": 0.1},
                  {"who": "bro", "do": "face", "face": "scream", "at": "w4"}],
              sfx=[["thud", 0.1, 0.8]],
              shots=[{"at": 0, "on": ["leo", "prop:door"], "size": "wide", "height": "chest", "az": 20, "world_az": True},
                     {"at": "w6", "on": "leo", "size": "medium", "height": "chest", "az": -45}],
              life=[2, 0]))
# 1 two red eyes rose up behind Leo
B.append(dict(CITY, place={"leo": [0, 1.5, 0]},
              props=[{"prop": "red_eyes", "name": "eyes", "pos": [0, -6, 2.0], "scale": 1.8,
                      "path": [[0, 0, -6, 0, 2.0, 0, 1.8], ["w4", 0, -6, 0, 9.3, 0, 1.8]]}],
              do=[{"who": "leo", "do": "face", "face": "worried", "at": 0},
                  {"who": "leo", "do": "face", "face": "terror", "at": "w6"}],
              sfx=[["whoosh", "w2", 0.6]],
              shots=[{"at": 0, "on": ["leo", "prop:eyes"], "size": "wide", "height": "chest", "az": 0, "world_az": True}],
              life=[0, 0]))
# 2 his brother grabbed his hand
B.append(dict(CITY, place={"bro": [-4.0, 1.2, -30], "leo": [0, 1.5, 20]},
              do=[
                  {"who": "bro", "do": "pose", "pose": "hold_forward", "face": "scream", "at": "w3", "keep": True},
                  {"who": "leo", "do": "face", "face": "shock", "at": "w3"}],
              shots=[{"at": 0, "on": ["bro", "leo"], "size": "medium", "height": "chest", "az": 0, "world_az": True}],
              not_shown={"hand": "he reaches out and takes Leo's hand (hold_forward)"},
              life=[1, 0]))
# 3 "Run! It eats liars!"
B.append(dict(CITY, place={"bro": [-2.6, 1.2, -30], "leo": [2.0, 1.5, 20]},
              props=[monster(1.6, x=-9, y=-2.5, yaw=50)],
              do=[{"who": "bro", "do": "point", "xy": [-9, -2.5], "face": "scream", "at": 0},
                  {"who": "leo", "do": "face", "face": "terror", "at": "w1"},
                  {"who": "leo", "do": "run", "to": [9, 1.5], "at": "w1"}],
              shots=[{"at": 0, "on": "bro", "size": "close", "height": "chest", "az": 10},
                     {"at": "w1", "on": ["bro", "prop:monster"], "size": "wide", "height": "chest", "az": 0, "world_az": True}],
              life=[1, 0]))
# 4 they ran through the tiny streets as the city shook
B.append(dict(CITY, place={"leo": [-12, 2.8, -90], "bro": [-14.5, -0.8, -90]},
              do=[{"who": "leo", "do": "run", "to": [8, 2.8], "at": 0},
                  {"who": "bro", "do": "run", "to": [6, -0.8], "at": 0.1},
                  {"who": "leo", "do": "face", "face": "terror", "at": 0},
                  {"who": "bro", "do": "face", "face": "scream", "at": 0}],
              sfx=[["thud", "w7", 0.8], ["thud", "w9", 0.8]],
              shots=[{"at": 0, "on": "leo", "size": "wide", "height": "ground", "az": -30, "follow": True}],
              not_shown={"shook": "rumbling thuds under the running"},
              life=[3, 0]))
# 5 kids screamed and hid inside their houses
B.append(dict(CITY, place={"zoe": [-4.5, -2.0, 20], "kai": [0, -2.5, 0], "nora": [4.5, -2.0, -20]},
              do=[{"who": w, "do": "face", "face": "scream", "at": 0} for w in ("zoe", "kai", "nora")]
                 + [{"who": "zoe", "do": "run", "to": [-4.5, 3.5], "at": "w1"},
                    {"who": "kai", "do": "run", "to": [0, 4.0], "at": "w1+0.1"},
                    {"who": "nora", "do": "run", "to": [4.5, 3.5], "at": "w1+0.2"},
                    {"who": "zoe", "do": "hide", "at": "w5"}, {"who": "kai", "do": "hide", "at": "w5+0.1"},
                    {"who": "nora", "do": "hide", "at": "w5+0.2"}],
              sfx=[["door_close", "w5", 0.7]],
              shots=[{"at": 0, "on": ["zoe", "kai", "nora"], "size": "wide", "height": "high", "az": 0, "world_az": True}],
              not_shown={"houses": "they run into the buildings of the tiny city"},
              life=[0, 0]))
# 6 "What is that thing?" Leo shouted.
B.append(dict(CITY, place={"leo": [0, 1.5, -20], "bro": [-4.6, 1.0, 30]},
              do=[{"who": "leo", "do": "pose", "pose": "both_arms_up", "face": "scream", "at": 0}],
              shots=[{"at": 0, "on": "leo", "size": "close", "height": "chest", "az": 0}],
              life=[0, 0]))
# 7 "It's every lie this town ever told," his brother said.
B.append(dict(CITY, place={"bro": [-4.6, 1.0, 30], "leo": [0, 1.5, -20]},
              do=[{"who": "bro", "do": "face", "face": "worried", "at": 0},
                  {"who": "bro", "do": "nod", "at": "w3"}],
              shots=[{"at": 0, "on": "bro", "size": "close", "height": "chest", "az": 0}],
              life=[0, 0]))
# 8 that's where the missing kids went: it ate them
B.append(dict(CITY, place={"theo": [-3.5, 1.0, -40], "jax": [3.5, 1.5, 0]},
              props=[monster(1.8, x=-9.5, y=-2.0, yaw=50)],
              signs=[{"text": "MISSING", "pos": [2, -1, 6.5], "show": "w3", "color": "#ef4444"}],
              do=[{"who": "theo", "do": "face", "face": "terror", "at": "w4"},
                  {"who": "theo", "do": "vanish", "at": "w8"},
                  {"who": "jax", "do": "face", "face": "terror", "at": "w9"}],
              shots=[{"at": 0, "on": ["theo", "jax"], "size": "wide", "height": "chest", "az": 0, "world_az": True},
                     {"at": "w6", "on": ["theo", "prop:monster"], "size": "wide", "height": "chest", "az": 0, "world_az": True}],
              not_shown={"ate": "a kid vanishes right next to the monster"},
              life=[0, 0]))
# 9 the monster crawled out of the door
B.append(dict(CITY, place={},
              props=[DOORWAY, monster(0.7, x=GATE[0], y=GATE[1] - 1.5, yaw=0,
                                      path=[[0, GATE[0], GATE[1] - 1.5, 0, 0, 0, 0.7],
                                            ["w4", GATE[0], GATE[1] + 0.8, 0, 0, 0, 0.9],
                                            ["w6+0.6", GATE[0] + 1.0, GATE[1] + 2.0, -20, 0, 0, 1.6]])],
              sfx=[["whoosh", "w3", 0.6], ["thud", "w5", 0.7]],
              shots=[{"at": 0, "on": "prop:door", "size": "wide", "height": "ground", "az": 0, "world_az": True}],
              life=[0, 0]))
# 10 taller than the school
B.append(dict(CITY, place={"leo": [1.5, 2.5, 40]},
              props=[monster(1.8, 5.5, "w3", x=-7, y=-3.0, yaw=20)],
              do=[{"who": "leo", "do": "look", "nod": -25, "at": "w2"},
                  {"who": "leo", "do": "face", "face": "terror", "at": "w2"}],
              sfx=[["metal_heavy", "w3", 0.5]],
              shots=[{"at": 0, "on": ["leo", "prop:monster"], "size": "wide", "height": "ground", "az": 0, "world_az": True}],
              life=[0, 0]))
# 11 Leo had one idea
B.append(dict(CITY, place={"leo": [0, 1.5, 0]},
              do=[{"who": "leo", "do": "pose", "pose": "think", "face": "worried", "at": 0},
                  {"who": "leo", "do": "face", "face": "joy", "at": "w2"}],
              sfx=[["ui_confirm", "w2", 0.5]],
              shots=[{"at": 0, "on": "leo", "size": "close", "height": "chest", "az": 10}],
              life=[0, 0]))
# 12 lies = smaller, truth = bigger
B.append(dict(CITY, place={"leo": [0, 1.5, 0]},
              do=[{"who": "leo", "do": "sink", "to": 1.2, "dur": 0.4, "at": "w3"},
                  {"who": "leo", "do": "face", "face": "sad", "at": "w3"},
                  {"who": "leo", "do": "pop", "at": "w11"},
                  {"who": "leo", "do": "face", "face": "joy", "at": "w11"}],
              signs=[{"text": "LIE = SMALLER", "over": "leo", "show": "w1", "hide": "w6", "color": "#ef4444", "size": 0.7},
                     {"text": "TRUTH = BIGGER", "over": "leo", "show": "w7", "color": "#22c55e", "size": 0.7}],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "chest", "az": 0}],
              life=[0, 0]))
# 13 he stopped running and turned around
B.append(dict(CITY, place={"leo": [-2, 1.5, -90]}, props=[monster(3.0, x=-14, y=-1.5, yaw=-70)],
              do=[{"who": "leo", "do": "run", "to": [5, 1.5], "at": 0},
                  {"who": "leo", "do": "turn", "yaw": 90, "at": "w4"},
                  {"who": "leo", "do": "face", "face": "angry", "at": "w5"}],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "chest", "az": -40, "follow": True},
                     {"at": "w4", "on": "leo", "size": "medium", "height": "chest", "az": 110, "world_az": True}],
              life=[0, 0]))
# 14-19 the truths: Leo rises out of the ground, one truth at a time
LEO_T = [3, 1.5, 70]
MON_T = monster(3.0, x=-8, y=-2.5, yaw=-60)
B.append(dict(CITY, place={"leo": LEO_T + [2.2]}, props=[MON_T],
              do=[{"who": "leo", "do": "face", "face": "angry", "at": 0},
                  {"who": "leo", "do": "nod", "at": "w2"}],
              signs=[{"text": "TRUTH", "pos": [3, 1.5, 4.6], "show": "w1", "color": "#22c55e", "size": 0.6}],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "chest", "az": 0}],
              life=[0, 0]))
B.append(dict(CITY, place={"leo": LEO_T + [2.2]}, props=[MON_T],
              do=[rise("leo", 1.6, "w1"), {"who": "leo", "do": "face", "face": "joy", "at": "w1"}],
              signs=[{"text": "+1", "pos": [3, 1.5, 5.0], "show": "w1", "color": "#22c55e", "size": 0.8}],
              sfx=[["boing", "w1", 0.5]],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "ground", "az": 10}],
              life=[0, 0]))
B.append(dict(CITY, place={"leo": LEO_T + [1.6]}, props=[MON_T],
              do=[{"who": "leo", "do": "face", "face": "angry", "at": 0},
                  {"who": "leo", "do": "nod", "at": "w1"}],
              signs=[{"text": "TRUTH", "pos": [3, 1.5, 4.6], "show": "w1", "color": "#22c55e", "size": 0.6}],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "chest", "az": -10}],
              not_shown={"fly": "the truth: he can't fly"},
              life=[0, 0]))
B.append(dict(CITY, place={"leo": LEO_T + [1.6]}, props=[MON_T],
              do=[rise("leo", 0.9, "w1"), {"who": "leo", "do": "face", "face": "joy", "at": "w1"}],
              signs=[{"text": "+2", "pos": [3, 1.5, 5.6], "show": "w1", "color": "#22c55e", "size": 0.8}],
              sfx=[["boing", "w1", 0.5]],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "ground", "az": 15}],
              life=[0, 0]))
B.append(dict(CITY, place={"leo": LEO_T + [0.9]}, props=[MON_T],
              do=[{"who": "leo", "do": "face", "face": "angry", "at": 0},
                  {"who": "leo", "do": "nod", "at": "w4"}],
              signs=[{"text": "12 YEARS OLD", "pos": [3, 1.5, 5.8], "show": "w3", "color": "#facc15", "size": 0.6}],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "chest", "az": 0}],
              life=[0, 0]))
B.append(dict(CITY, place={"leo": LEO_T + [0.9]}, props=[MON_T],
              do=[{"who": "leo", "do": "pop", "at": "w1"},
                  {"who": "leo", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w2", "keep": True}],
              sfx=[["whoosh", "w1", 0.6]],
              shots=[{"at": 0, "on": "leo", "size": "medium", "height": "ground", "az": 10}],
              not_shown={"houses": "the tiny city's buildings behind him"},
              life=[0, 0]))
# 20 the monster froze
B.append(dict(CITY, place={"leo": [3, 1.5, 70]}, props=[MON_T],
              do=[{"who": "leo", "do": "face", "face": "angry", "at": 0},
                  {"who": "leo", "do": "flash", "color": "#93c5fd", "peak": 0.3, "at": "w2"}],
              sfx=[["ui_glitch", "w2", 0.5]],
              shots=[{"at": 0, "on": "prop:monster", "size": "medium", "height": "ground", "az": 0}],
              life=[0, 0]))
# 21 its red eyes blinked
LIDS = {"prop": "eyelids", "name": "lids", "pos": [-8, -2.5, 0], "yaw": -60, "scale": 3.0}
B.append(dict(CITY, place={}, props=[MON_T, dict(LIDS, show="w3", hide="w3+0.18"),
                                     dict(LIDS, name="lids2", show="w3+0.45", hide="w3+0.6")],
              sfx=[["ui_toggle", "w3", 0.5]],
              shots=[{"at": 0, "on": "prop:monster", "size": "close", "height": "high", "az": 0}],
              not_shown={"eyes": "the monster's glowing eyes (they blink)"},
              life=[0, 0]))
# 22 the hardest truth of all
B.append(dict(CITY, place={"leo": [3, 1.5, 70]}, props=[MON_T],
              do=[{"who": "leo", "do": "face", "face": "teary", "at": 0},
                  {"who": "leo", "do": "nod", "at": "w4"}],
              shots=[{"at": 0, "on": "leo", "size": "close", "height": "chest", "az": 10}],
              life=[0, 0]))
# 23 flashback: three years ago, Leo broke the lamp
B.append(dict(DAY_ROOM, place={"leo": [0.5, -2, 0]},
              props=[{"prop": "lamp", "name": "lamp", "pos": [-2.6, -2.5, 0], "hide": "w5"},
                     {"prop": "lamp_broken", "name": "lamp_broken", "pos": [-2.6, -2.5, 0], "show": "w5"}],
              do=[{"who": "leo", "do": "pose", "pose": "hold_forward", "face": "grin", "at": "w2"},
                  {"who": "leo", "do": "pose", "pose": "hands_on_face", "face": "shock", "at": "w5", "keep": True}],
              signs=[{"text": "3 YEARS AGO", "pos": [0, -3, 7.2], "show": 0, "color": "#facc15"}],
              sfx=[["plate", "w5", 0.8]],
              shots=[{"at": 0, "on": ["leo", "prop:lamp"], "size": "medium", "height": "chest", "az": 0, "world_az": True}]))
# 24 not my brother: he lied to protect me
B.append(dict(DAY_ROOM, place={"bro": [0, -0.5, 0], "leo": [-3.8, -3.5, 20], "mom": [4.5, 0.5, -30]},
              props=[{"prop": "lamp_broken", "name": "lamp", "pos": [-2.0, 1.5, 0]}],
              do=[{"who": "bro", "do": "pose", "pose": "shrug", "face": "grin", "at": "w3"},
                  {"who": "mom", "do": "face", "face": "sus", "at": "w4"},
                  {"who": "leo", "do": "face", "face": "teary", "at": "w5"}],
              shots=[{"at": 0, "on": ["bro", "mom"], "size": "medium", "height": "chest", "az": 0, "world_az": True},
                     {"at": "w5", "on": ["bro", "leo"], "size": "medium", "height": "chest", "az": 0, "world_az": True}],
              not_shown={"protect": "his brother stands up and takes the blame"}))
# 25 his brother started crying
B.append(dict(CITY, place={"bro": [0, 1.5, -10]},
              do=[{"who": "bro", "do": "face", "face": "teary", "at": 0},
                  {"who": "bro", "do": "pose", "pose": "hands_on_face", "face": "teary", "at": "w2", "keep": True}],
              shots=[{"at": 0, "on": "bro", "size": "close", "height": "chest", "az": 0}],
              life=[0, 0]))
# 26 the ground shook, cracks ran up every street
B.append(dict(CITY, place={"leo": [-2.3, 1.5, 15], "bro": [2.3, 1.0, -15]},
              do=[{"who": "leo", "do": "sink", "to": 0, "slam": True, "at": "w1"},
                  {"who": "bro", "do": "sink", "to": 0, "slam": True, "at": "w4"},
                  {"who": "leo", "do": "face", "face": "shock", "at": "w1"},
                  {"who": "bro", "do": "face", "face": "shock", "at": "w4"}],
              shots=[{"at": 0, "on": ["leo", "bro"], "size": "wide", "height": "high", "az": 0, "world_az": True}],
              not_shown={"cracks": "impact rings crack across the ground", "ran": "the cracks spread as impact rings"},
              life=[0, 0]))
# 27 Leo grew all the way back to normal; his brother did too
B.append(dict(CITY, place={"leo": [-2.3, 1.5, 15, 1.4], "bro": [2.3, 1.0, -15, 1.4]},
              do=[{"who": "leo", "do": "pop", "at": "w1"}, {"who": "leo", "do": "face", "face": "joy", "at": "w1"},
                  {"who": "bro", "do": "pop", "at": "w8"}, {"who": "bro", "do": "face", "face": "joy", "at": "w8"}],
              shots=[{"at": 0, "on": ["leo", "bro"], "size": "medium", "height": "chest", "az": 0, "world_az": True}],
              life=[0, 0]))
# 28-30 the monster shrinks into a puff of black smoke
B.append(dict(CITY, place={"leo": [3, 1.5, 70]}, props=[monster(3.0, 2.2, "w5", x=-8, y=-2.5, yaw=-60)],
              sfx=[["ui_scratch", "w3", 0.5]],
              shots=[{"at": 0, "on": "prop:monster", "size": "medium", "height": "ground", "az": 0}],
              life=[0, 0]))
B.append(dict(CITY, place={},
              props=[monster(2.2, x=-8, y=-2.5, yaw=-60,
                             path=[[0, -8, -2.5, -60, 0, 0, 2.2], ["w0+0.3", -8, -2.5, -60, 0, 0, 1.4],
                                   ["w2+0.3", -8, -2.5, -60, 0, 0, 0.7]])],
              sfx=[["ui_drop", "w0", 0.5], ["ui_drop", "w2", 0.5]],
              shots=[{"at": 0, "on": "prop:monster", "size": "medium", "height": "ground", "az": 0}],
              life=[0, 0]))
SMOKE = {"prop": "smoke_black", "name": "smoke", "pos": [-8, -2.5, 0], "scale": 1.2}
B.append(dict(CITY, place={"leo": [-3, 1.5, 30]},
              props=[monster(0.7, 0.35, "w6", x=-8, y=-2.5, yaw=-60, hide="w8"),
                     dict(SMOKE, show="w8", path=[[0, -8, -2.5, 0, 0, 0, 0.5], ["w8+0.5", -8, -2.5, 0, 0, 0, 1.4]])],
              do=[{"who": "leo", "do": "face", "face": "shock", "at": "w8"}],
              sfx=[["ui_pop", "w8", 0.7]],
              shots=[{"at": 0, "on": ["leo", "prop:monster"], "size": "medium", "height": "chest", "az": 0, "world_az": True}],
              life=[0, 0]))
# 31 the missing kids grow back
KIDS = {"zoe": [-9, -1, 20], "theo": [-4.5, -2, 10], "mia": [0, -2.5, 0], "nora": [4.5, -2, -10], "jax": [9, -1, -20]}
B.append(dict(CITY, place={k: v + [3.0] for k, v in KIDS.items()} | {"leo": [-2.3, 2.5, 0], "bro": [2.3, 2.5, 0]},
              do=[{"who": k, "do": "pop", "at": "w%d+%.2f" % (3, 0.2 * i)} for i, k in enumerate(KIDS)]
                 + [{"who": k, "do": "face", "face": "joy", "at": "w3"} for k in KIDS]
                 + [{"who": "leo", "do": "face", "face": "joy", "at": "w4"}],
              shots=[{"at": 0, "on": ["zoe", "jax", "mia"], "size": "wide", "height": "high", "az": 0, "world_az": True}],
              life=[0, 0]))
# 32 the big hug
B.append(dict(CITY, place={"bro": [-1.4, 1.5, -60], "leo": [1.4, 1.5, 60]},
              do=[{"who": "bro", "do": "hug", "to": "leo", "at": "w2", "face": "teary"},
                  {"who": "leo", "do": "face", "face": "pain", "at": "w6"}],
              shots=[{"at": 0, "on": ["bro", "leo"], "size": "medium", "height": "chest", "az": 0, "world_az": True}],
              life=[0, 0]))
# 33 that night, they climbed out from under the bed
B.append(dict(NIGHT_ROOM, place={"leo": [-3.6, 0.8, -60, 3.0], "bro": [-3.6, -3.8, -60, 3.0]},
              props=bdoor(),
              do=[{"who": "leo", "do": "pop", "at": "w3"}, {"who": "bro", "do": "pop", "at": "w5"},
                  {"who": "leo", "do": "face", "face": "joy", "at": "w3"},
                  {"who": "bro", "do": "face", "face": "joy", "at": "w5"}],
              shots=[{"at": 0, "on": ["leo", "bro"], "size": "wide", "height": "high", "az": -70, "world_az": True}],
              not_shown={"climbed": "they pop up out from beside the bed"}))
# 34 Mom dropped the plate she was holding
B.append(dict(DINE, place={"mom": [-3.0, 0.5, 30]},
              do=[{"who": "mom", "do": "hold", "item": "plate", "until": "w2", "at": 0},
                  {"who": "mom", "do": "face", "face": "shock", "at": "w1"},
                  {"who": "mom", "do": "pose", "pose": "hands_on_face", "face": "shock", "at": "w2", "keep": True}],
              props=[{"prop": "plates_broken", "name": "smashed", "pos": [0.8, 2.6, 0], "show": "w2+0.2"}],
              sfx=[["plate", "w2+0.2", 0.9]],
              shots=[{"at": 0, "on": "mom", "size": "medium", "height": "chest", "az": 0}]))
# 35 it smashed on the floor, she didn't look down
B.append(dict(DINE, place={"mom": [-3.0, 0.5, 30]},
              props=[{"prop": "plates_broken", "name": "plate", "pos": [0.8, 2.6, 0]}],
              do=[{"who": "mom", "do": "pose", "pose": "hands_on_face", "face": "shock", "at": 0, "keep": True}],
              shots=[{"at": 0, "on": "prop:plate", "size": "medium", "height": "ground", "az": 0, "world_az": True},
                     {"at": "w5", "on": "mom", "size": "close", "height": "chest", "az": 0}]))
# 36 her missing son was home
B.append(dict(DINE, place={"mom": [-3.0, 0.5, 30], "bro": [5, 1.0, 90], "leo": [8, -2.5, 90]},
              do=[{"who": "bro", "do": "walk", "to": [1.6, 1.0], "at": 0},
                  {"who": "leo", "do": "walk", "to": [4.0, -2.8], "at": 0.2},
                  {"who": "bro", "do": "face", "face": "teary", "at": 0},
                  {"who": "mom", "do": "face", "face": "teary", "at": "w3"}],
              shots=[{"at": 0, "on": ["mom", "bro"], "size": "wide", "height": "chest", "az": 40, "world_az": True}]))
# 37 she hugged them both
B.append(dict(DINE, place={"mom": [-1.0, 0.5, -60], "bro": [1.6, 1.0, 60], "leo": [5.8, -0.5, -40]},
              do=[{"who": "mom", "do": "hug", "to": "bro", "at": "w1", "until": "w7", "face": "teary"},
                  {"who": "leo", "do": "pose", "pose": "hands_on_face", "face": "teary", "at": "w2", "keep": True}],
              shots=[{"at": 0, "on": ["mom", "bro", "leo"], "size": "medium", "height": "chest", "az": 0, "world_az": True}],
              not_shown={"both": "she hugs her son while Leo joins in"}))
# 38 nobody set an empty plate
B.append(dict(DINE, place={"mom": [-4.2, 0, 30], "bro": [0, 0.8, 0], "leo": [4.2, 0, -30]},
              props=[{"prop": "plate_stack", "name": "plate", "on": "dining_table", "x": 0}],
              do=[{"who": w, "do": "face", "face": "happy", "at": 0} for w in ("mom", "bro", "leo")]
                 + [{"who": "bro", "do": "wave", "at": "w8"}],
              signs=[{"text": "3 YEARS", "pos": [0, -3, 7.0], "show": "w4", "color": "#facc15"}],
              shots=[{"at": 0, "on": ["mom", "bro", "leo"], "size": "wide", "height": "chest", "az": 0, "world_az": True},
                     {"at": "w8", "on": "prop:plate", "size": "medium", "height": "chest", "az": 30, "world_az": True}]))
# 39 behind the wall, the tiny red door creaked open again
LEO_D = [-2.6, -8.2, 30]
B.append(dict(NIGHT_ROOM, place={"leo": LEO_D}, props=bdoor(open_at="w6"),
              do=[{"who": "leo", "do": "hold", "item": "flashlight", "at": 0},
                  {"who": "leo", "do": "face", "face": "shock", "at": "w6"}],
              sfx=[["door_open", "w6", 0.7]],
              shots=[{"at": 0, "on": ["leo", "prop:door"], "size": "medium", "height": "ground", "az": -10, "world_az": True}],
              not_shown={"wall": "the bedroom wall: the door is set into it"}))
# 40 "Mom... it's me."
B.append(dict(NIGHT_ROOM, place={"leo": LEO_D}, props=bdoor(open_at="w0-5", eyes="w4"),
              do=[{"who": "leo", "do": "hold", "item": "flashlight", "at": 0},
                  {"who": "leo", "do": "face", "face": "terror", "at": "w4"}],
              signs=[{"text": "MOM... IT'S ME", "pos": [DX + 0.6, DY + 1.0, 2.2], "show": "w4", "color": "#e2e8f0", "size": 0.5}],
              shots=[{"at": 0, "on": ["leo", "prop:doorway"], "size": "medium", "height": "ground", "az": -10, "world_az": True}],
              not_shown={"voice": "the whisper is shown as words by the door"}))
# 41 subscribe for part 3
B.append(dict(NIGHT_ROOM, place={"leo": LEO_D}, props=bdoor(open_at="w0-5", eyes=True),
              do=[{"who": "leo", "do": "pose", "pose": "cover", "face": "terror", "at": 0, "keep": True}],
              sfx=[["thud", 0.3, 0.6]],
              shots=[{"at": 0, "on": ["leo", "prop:doorway"], "size": "medium", "height": "ground", "az": 10, "world_az": True}]))

assert len(B) == len(texts), (len(B), len(texts))
order = ["text", "set", "look", "place", "flying", "props", "do", "signs", "sfx", "shots", "life", "not_shown"]
for b, t in zip(B, texts):
    b["text"] = t
p = json.load(open(P))
p["beats"] = [{k: b[k] for k in order if k in b} for b in B]
p["belly"] = False
p["cast"] = {"leo": "red", "bro": "remy", "jax": "jax", "theo": "theo", "zoe": "zoe", "nora": "nora",
             "mia": "mia", "mom": "mom", "kai": "kai"}
json.dump(p, open(P, "w"), indent=1)
print(len(B), "beats")
