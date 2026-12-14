import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kb_common import sh, f
clip = sys.argv[1]
p = json.load(open(clip + "/plan.json", encoding="utf8"))
T = [b["text"] for b in p["beats"]]
def sg(text, who, show=0, color="#facc15", size=0.8, hide=None, z=None):
    d = {"text": text, "over": who, "show": show, "color": color, "size": size}
    if hide is not None: d["hide"] = hide
    if z is not None: d["z"] = z
    return d
RED, GOLD, GREY, GREEN = "#ef4444", "#facc15", "#9ca3af", "#22c55e"
LOCK = lambda show=0, hide=None, color=GREY: sg("LOCKED", "leo", show, color, 0.8, hide)
N = "night"
BED = {"who": "leo", "do": "sit", "on": "bed", "at": 0}
B = [
 # 0 hook: Max sprints in, timers over everyone
 dict(set="school_front", place={"max": [-12.0, 1.0, -90], "milo": [5.0, 0.0, -10]},
      do=[{"who": "max", "do": "run", "to": [-3.0, 1.0], "at": 0}, {"who": "max", "do": "turn", "yaw": 0, "at": "w6"},
          {"who": "max", "do": "wave", "at": "w9", "face": "happy"}, {"who": "milo", "do": "wave", "at": "w14", "face": "happy"}],
      signs=[sg("60 YEARS", "max", "w9", GOLD), sg("40 YEARS", "milo", "w14", GOLD)], life=[3, 1],
      shots=[sh(0, "max", "wide", 30, follow=True), sh("w8", "max", "medium", 0), sh("w13", "milo", "medium", 0)]),
 dict(set="cafeteria", place={"milo": [-2.0, 1.0, -30], "lunchlady": [2.5, 1.0, 30]},
      do=[{"who": "lunchlady", "do": "give", "to": "milo", "item": "burger", "at": 0}, f("milo", "shock", "w3")],
      signs=[sg("-1 HOUR", "milo", "w3", RED)], sfx=[["ui_error", "w3", 0.5]], life=[1, 1],
      shots=[sh(0, ["milo", "lunchlady"], "medium", 0)]),
 dict(set="school_front", bus="w1", place={"mia": [0.0, 1.0, 0]}, do=[f("mia", "shock", "w4")],
      signs=[sg("-10 MIN", "mia", "w4", RED)], sfx=[["ui_error", "w4", 0.5]], life=[0, 0],
      shots=[sh(0, "mia", "wide", 0), sh("w4", "mia", "medium", 0)]),
 dict(set="school_hall", place={"jax": [-3.0, 1.0, -40], "teacher": [3.0, 1.0, 40]},
      do=[f("jax", "smug"), {"who": "jax", "do": "point", "xy": [3.0, 1.0], "at": "w1"}, f("teacher", "angry", "w3"),
          f("jax", "shock", "w6")],
      signs=[sg("-1 DAY", "jax", "w6", RED)], sfx=[["ui_error", "w6", 0.6]], life=[1, 1],
      shots=[sh(0, ["jax", "teacher"], "medium", 0), sh("w6", "jax", "medium", 0)]),
 dict(set="school_front", place={"leo": [0.0, 1.0, 0]},
      do=[f("leo", "happy"), {"who": "leo", "do": "wave", "at": "w1"}, f("leo", "sad", "w8")],
      signs=[LOCK("w8")], sfx=[["ui_toggle", "w8", 0.6]], life=[2, 1],
      shots=[sh(0, "leo", "medium", 15), sh("w8", "leo", "medium", 0)]),
 dict(set="doctor_office", place={"doctor": [-3.0, 1.0, -40], "leo": [3.0, 1.0, 30]},
      do=[f("doctor", "talk"), {"who": "doctor", "do": "point", "xy": [3.0, 1.0], "at": "w2"}, f("leo", "worried"),
          f("leo", "happy", "w7")],
      signs=[LOCK(0)], life=[0, 0], shots=[sh(0, ["doctor", "leo"], "medium", 0), sh("w6", "leo", "medium", 0)]),
 dict(set="candy_store", place={"leo": [0.0, 1.0, 0]},
      do=[f("leo", "sad"), {"who": "leo", "do": "look", "turn": 40, "at": "w2"}, {"who": "leo", "do": "look", "turn": -40, "at": "w6"}],
      signs=[LOCK(0)], life=[1, 1], shots=[sh(0, "leo", "wide", 0), sh("w5", "leo", "medium", -15)]),
 dict(set="dining_room", place={"mom": [-2.5, 1.0, -30], "leo": [2.5, 1.0, 30]},
      do=[{"who": "mom", "do": "give", "to": "leo", "item": "burger", "at": 0}, f("leo", "happy", "w3")],
      signs=[sg("-1 HOUR", "mom", "w2", RED)], life=[0, 0], shots=[sh(0, ["mom", "leo"], "medium", 0)]),
 dict(set="driveway", place={"max": [-3.5, 1.0, -30], "leo": [3.5, 1.0, 20]},
      props=[{"prop": "bike", "name": "bike", "pos": [0.5, -2.5, 0.0], "yaw": 90}],
      do=[f("max", "smug"), {"who": "max", "do": "point", "xy": [0.5, -2.5], "at": "w2"},
          {"who": "max", "do": "point", "xy": [3.5, 1.0], "at": "w8"}, f("leo", "sad", "w8")],
      signs=[sg("-2 DAYS", "max", "w4", RED)], life=[0, 0],
      shots=[sh(0, ["max", "leo", "prop:bike"], "wide", 0), sh("w8", "max", "medium", 0)]),
 dict(set="driveway", place={"max": [-3.5, 1.0, 0]}, do=[f("max", "smug"), {"who": "max", "do": "pose", "pose": "flex_r", "at": "w2"}],
      signs=[sg("60 YEARS", "max", "w3", GOLD)], sfx=[["ding", "w3", 0.5]], life=[0, 0],
      shots=[sh(0, "max", "medium", 0)]),
 dict(set="bedroom", place={"max": [2.0, 1.0, 20], "leo": [-5.0, 1.5, 30]},
      props=[{"prop": "gaming_chair", "name": "chair", "pos": [6.5, -1.0, 0.0], "yaw": -20}],
      do=[f("max", "smug"), {"who": "max", "do": "point", "xy": [6.5, -1.0], "at": "w1"}, f("leo", "shock", "w9")],
      signs=[sg("-1 WEEK", "max", "w5", RED)], life=[0, 0],
      shots=[sh(0, ["max", "prop:chair"], "medium", 0), sh("w8", "leo", "medium", 0)]),
 dict(set="bedroom", look=N, place={"leo": [-5.9, -3.0, -90]}, do=[{"who": "leo", "do": "sleep", "on": "bed", "at": 0}],
      signs=[{"text": "12:00 AM", "pos": [-3.0, -3.0, 7.0], "show": "w3", "color": "#60a5fa", "size": 1.0}],
      sfx=[["ding", "w3", 0.5]], life=[0, 0], shots=[sh(0, "leo", "wide", 0)]),
 dict(set="bedroom", look=N, place={"leo": [-5.9, -3.0, -90]}, do=[BED, f("leo", "shock", 0.1)],
      signs=[LOCK(0, color="#fde047")], sfx=[["sparkle", 0.05, 0.8], ["rise", 0.05, 0.6]], life=[0, 0],
      shots=[sh(0, "leo", "medium", 30, punch=0.1)]),
 dict(set="bedroom", look=N, place={"leo": [-5.9, -3.0, -90], "mom": [12.0, 2.0, 90], "dad": [14.5, 4.0, 90], "max": [16.0, 0.5, 90]},
      do=[BED, f("leo", "shock"), {"who": "mom", "do": "hold", "item": "cake", "at": 0},
          {"who": "mom", "do": "run", "to": [1.0, 2.0], "at": 0}, {"who": "dad", "do": "run", "to": [4.0, 4.0], "at": 0},
          {"who": "max", "do": "run", "to": [6.5, 0.5], "at": 0}],
      signs=[LOCK(0, color="#fde047")], life=[0, 0], shots=[sh(0, ["mom", "dad", "max"], "wide", 0, follow=True)]),
 dict(set="bedroom", look=N, place={"leo": [-5.9, -3.0, -90]}, do=[BED, f("leo", "shock")],
      signs=[LOCK(0, "w3", "#fde047"), sg("UNLOCKED", "leo", "w3", GREEN)], sfx=[["ui_confirm", "w3", 0.8]], life=[0, 0],
      shots=[sh(0, "leo", "medium", 30)]),
 dict(set="bedroom", look=N, place={"leo": [-5.9, -3.0, -90]}, do=[BED, f("leo", "joy", "w3")],
      signs=[sg("INFINITY", "leo", "w3", GOLD, 1.0)], sfx=[["sparkle", "w3", 0.9], ["ding", "w3", 0.6]], life=[0, 0],
      shots=[sh(0, "leo", "medium", 30, punch="w3")]),
 dict(set="bedroom", look=N, place={"max": [6.5, 0.5, 30]}, do=[{"who": "max", "do": "fall_back", "at": 0.05}],
      life=[0, 0], shots=[sh(0, "max", "medium", 0, kick=0.25)]),
 dict(set="bedroom", look=N, place={"mom": [1.0, 2.0, 30]},
      props=[{"prop": "cake", "name": "cake", "pos": [1.0, 4.0, 0.0], "path": [[0, 1.0, 3.6, 0, 3.0], ["w1+0.3", 1.0, 4.0, 0, 0.0]]}],
      do=[f("mom", "shock"), {"who": "mom", "do": "shock", "at": "w1"}], sfx=[["plate", "w1+0.3", 0.8]], life=[0, 0],
      shots=[sh(0, ["mom", "prop:cake"], "medium", 0)]),
 dict(set="candy_store", place={"leo": [0.0, 1.0, 0]},
      do=[f("leo", "joy"), {"who": "leo", "do": "jump", "height": 5, "at": "w2"}, {"who": "leo", "do": "jump", "height": 5, "at": "w6"}],
      signs=[sg("INFINITY", "leo", 0, GOLD, 0.9), {"text": "SOLD!", "pos": [11.5, -4.5, 6.5], "show": "w8", "color": RED, "size": 1.0}],
      sfx=[["ding", "w8", 0.8]], life=[0, 0], shots=[sh(0, "leo", "wide", 0), sh("w5", "leo", "medium", 0)]),
 dict(set="bedroom", look=N, place={"leo": [-3.0, 1.0, 30], "mom": [1.0, 2.0, 20], "dad": [4.0, 3.0, 10]},
      do=[{"who": "leo", "do": "look", "turn": -60, "at": "w2"}, {"who": "mom", "do": "look", "turn": -60, "at": "w2"},
          {"who": "dad", "do": "look", "turn": -60, "at": "w2"}, f("leo", "worried", "w2")],
      sfx=[["wood_knock", "w2", 1.0], ["wood_knock", "w3", 1.0]], life=[0, 0],
      shots=[sh(0, ["leo", "mom", "dad"], "medium", 0)]),
 dict(set="driveway", place={"suit": [-2.5, 1.0, -30], "leo": [2.5, 1.0, 30]},
      do=[f("suit", "neutral"), {"who": "suit", "do": "look", "nod": -25, "at": "w4"}, f("leo", "worried", "w4"),
          {"who": "suit", "do": "look", "nod": 0, "at": "w10"}, f("suit", "evil", "w12"),
          {"who": "suit", "do": "point", "xy": [2.5, 1.0], "at": "w12"}],
      signs=[sg("INFINITY", "leo", 0, GOLD, 0.8)], life=[0, 0],
      shots=[sh(0, ["suit", "leo"], "medium", 0), sh("w4", "suit", "medium", 0), sh("w10", "leo", "close", 0),
             sh("w12", "suit", "close", 0)]),
 dict(set="driveway", place={"suit": [-2.5, 1.0, -30], "leo": [2.5, 1.0, 30]}, do=[f("suit", "evil"), f("leo", "terror")],
      sfx=[["rise", 0, 0.6]], life=[0, 0], shots=[sh(0, "suit", "close", 0, punch=0)]),
]
assert len(B) == len(T), (len(B), len(T))
p["beats"] = [dict(text=t, **b) for t, b in zip(T, B)]
p["cast"] = {"leo": "red", "max": "remy", "milo": "milo", "lunchlady": "lunchlady", "mia": "mia", "jax": "jax",
             "teacher": "teacher", "doctor": "doctor", "mom": "mom", "dad": "dad", "suit": "principal"}
json.dump(p, open(clip + "/plan.json", "w", encoding="utf8"), indent=1)
print("ok", len(B))
