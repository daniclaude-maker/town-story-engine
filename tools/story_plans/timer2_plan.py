import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kb_common import sh, f
clip = sys.argv[1]
p = json.load(open(clip + "/plan.json", encoding="utf8"))
T = [b["text"] for b in p["beats"]]
def sg(text, who, show=0, color="#facc15", size=0.8, hide=None):
    d = {"text": text, "over": who, "show": show, "color": color, "size": size}
    if hide is not None: d["hide"] = hide
    return d
RED, GOLD, GREY, GREEN = "#ef4444", "#facc15", "#9ca3af", "#22c55e"
D = "driveway"
LS = {"leo": [2.5, 1.0, 0], "suit": [-3.0, 1.0, 15]}
FAM = {"leo": [-5.0, 1.0, 10], "max": [0.0, 1.0, 0], "mom": [5.0, 1.0, -10], "dad": [10.0, 1.0, -15]}
def fam(*who): return {k: FAM[k] for k in who}
B = [
 dict(set=D, place={"leo": [2.5, 1.0, 0]}, do=[f("leo", "joy"), {"who": "leo", "do": "jump", "height": 7, "at": 0.1},
      {"who": "leo", "do": "jump", "height": 5, "at": "w8"}],
      signs=[sg("INFINITY", "leo", 0, GOLD, 0.9)], sfx=[["sparkle", 0.1, 0.7]], life=[0, 0],
      shots=[sh(0, "leo", "wide", 0), sh("w7", "leo", "medium", 0)]),
 dict(set=D, place=dict(LS), do=[f("suit", "angry"), f("leo", "happy")], life=[0, 0], shots=[sh(0, "suit", "close", 0)]),
 dict(set=D, place=dict(LS), do=[f("suit", "talk"), {"who": "suit", "do": "point", "xy": [2.5, 1.0], "at": "w2"}, f("leo", "worried", "w5")],
      life=[0, 0], shots=[sh(0, "suit", "medium", 0), sh("w5", "leo", "medium", 0)]),
 dict(set=D, place=dict(LS), do=[f("leo", "shock")], signs=[sg("BORROWED", "leo", 0.05, RED)], sfx=[["ui_error", 0.05, 0.6]],
      life=[0, 0], shots=[sh(0, "leo", "medium", 0)]),
 dict(set="school_front", place={"milo": [-4.0, 1.0, 10], "mia": [4.0, 1.0, -10]},
      do=[f("milo", "shock", "w4"), f("mia", "shock", "w8")],
      signs=[sg("-1 HOUR", "milo", "w4", RED), sg("-1 DAY", "mia", "w8", RED)],
      sfx=[["ui_error", "w4", 0.5], ["ui_error", "w8", 0.5]], life=[3, 1],
      shots=[sh(0, "milo", "medium", 0), sh("w7", "mia", "medium", 0)]),
 dict(set=D, place=dict(LS), do=[f("leo", "joy")], life=[0, 0], shots=[sh(0, "leo", "close", 0)]),
 dict(set=D, place=fam("leo", "max"), do=[{"who": "leo", "do": "look", "turn": -40, "at": 0}, f("max", "worried")],
      life=[0, 0], shots=[sh(0, ["leo", "max"], "medium", 0)]),
 dict(set=D, place=fam("max"), do=[f("max", "smug")], signs=[sg("60 YEARS", "max", "w3", GOLD)], life=[0, 0],
      shots=[sh(0, "max", "medium", 0)]),
 dict(set=D, place=fam("max"), do=[f("max", "shock", "w2"), {"who": "max", "do": "shock", "at": "w2"}],
      signs=[sg("59 YEARS", "max", "w2", RED)], sfx=[["ui_error", "w2", 0.7]], life=[0, 0], shots=[sh(0, "max", "medium", 0)]),
 dict(set="candy_store", place={"leo": [-3.0, 1.0, 10], "max": [3.0, 1.0, -10]},
      do=[f("leo", "worried"), f("max", "sad", "w5")], signs=[sg("-1 YEAR", "max", "w5", RED)], life=[0, 0],
      shots=[sh(0, ["leo", "max"], "medium", 0)]),
 dict(set=D, place=fam("mom"), do=[{"who": "mom", "do": "look", "nod": -30, "at": "w1"}], life=[0, 0], shots=[sh(0, "mom", "medium", 0)]),
 dict(set=D, place=fam("mom"), do=[f("mom", "shock", "w2")], signs=[sg("-1 WEEK", "mom", "w2", RED)], sfx=[["ui_error", "w2", 0.6]],
      life=[0, 0], shots=[sh(0, "mom", "medium", 0)]),
 dict(set=D, place=fam("dad"), do=[f("dad", "shock", "w1")], signs=[sg("-3 DAYS", "dad", "w1", RED)], sfx=[["ui_error", "w1", 0.6]],
      life=[0, 0], shots=[sh(0, "dad", "medium", 0)]),
 dict(set=D, place=fam("leo"), do=[f("leo", "dizzy")], life=[0, 0], shots=[sh(0, "leo", "close", 0, punch=0)]),
 dict(set=D, place=dict(LS), do=[f("suit", "neutral"), {"who": "suit", "do": "pose", "pose": "wave", "keep": True, "at": "w2"}],
      life=[0, 0], shots=[sh(0, "suit", "medium", 0)]),
 dict(set=D, place=dict(LS), do=[{"who": "suit", "do": "pose", "pose": "wave", "keep": True, "at": 0}, f("leo", "shock", "w6")],
      signs=[sg("LOCKED", "suit", "w3", GREY)], sfx=[["ui_toggle", "w3", 0.6]], life=[0, 0],
      shots=[sh(0, "suit", "medium", 0), sh("w6", "leo", "close", 0)]),
 dict(set=D, place=dict(LS), do=[f("suit", "sad"), f("suit", "talk", "w2")], signs=[sg("LOCKED", "suit", 0, GREY)], life=[0, 0],
      shots=[sh(0, "suit", "close", 0)]),
 dict(set=D, place=dict(LS), do=[f("suit", "teary"), {"who": "suit", "do": "look", "nod": -25, "at": "w4"}], life=[0, 0],
      shots=[sh(0, "suit", "medium", 0), sh("w6", "leo", "close", 0)]),
 dict(set="candy_store", place={"leo": [-9.0, 1.0, -90]},
      do=[{"who": "leo", "do": "run", "to": [6.0, 1.0], "at": 0}, {"who": "leo", "do": "turn", "yaw": 0, "at": "w8"}, f("leo", "happy", "w9")],
      signs=[{"text": "RETURNED", "pos": [11.5, -4.5, 6.5], "show": "w10", "color": GREEN, "size": 1.0}],
      sfx=[["ui_confirm", "w10", 0.8]], life=[0, 0],
      shots=[sh(0, "leo", "wide", 30, follow=True), sh("w8", {"x": 8.5, "y": -1.0}, "wide", 0)]),
 dict(set=D, place=fam("max"), do=[f("max", "joy", "w3"), {"who": "max", "do": "hop", "at": "w4"}],
      signs=[sg("60 YEARS", "max", "w3", GREEN)], sfx=[["ui_confirm", "w3", 0.7]], life=[0, 0], shots=[sh(0, "max", "medium", 0)]),
 dict(set=D, place=fam("mom"), do=[f("mom", "joy", "w3")], signs=[sg("+1 WEEK", "mom", "w3", GREEN)], sfx=[["ui_confirm", "w3", 0.6]],
      life=[0, 0], shots=[sh(0, "mom", "medium", 0)]),
 dict(set=D, place=fam("leo"), do=[{"who": "leo", "do": "look", "nod": -25, "at": 0}, f("leo", "worried")],
      signs=[sg("INFINITY", "leo", 0, GOLD, 0.9, "w5")], sfx=[["sparkle", "w5", 0.7]], life=[0, 0],
      shots=[sh(0, "leo", "medium", 0)]),
 dict(set=D, place=fam("leo"), do=[f("leo", "happy")], signs=[sg("12 HOURS", "leo", 0.05, GREEN)], sfx=[["ding", 0.05, 0.7]],
      life=[0, 0], shots=[sh(0, "leo", "medium", 0, punch=0.05)]),
 dict(set=D, place=fam("leo", "max", "mom", "dad"),
      props=[{"prop": "pizza_box_open", "name": "pizza", "pos": [2.5, 4.0, 0.0]}],
      do=[f("leo", "joy"), {"who": "max", "do": "eat", "item": "pizza_slice", "at": "w3", "until": "end"},
          {"who": "mom", "do": "eat", "item": "pizza_slice", "at": "w3", "until": "end"}, f("dad", "happy")],
      life=[0, 0], shots=[sh(0, ["leo", "max", "mom", "dad"], "wide", 0)]),
 dict(set=D, place=fam("leo"), do=[f("leo", "talk"), {"who": "leo", "do": "point", "xy": [-5.0, 30.0], "at": 0}],
      life=[0, 0], shots=[sh(0, "leo", "close", 0)]),
 dict(set=D, place=fam("leo"), do=[f("leo", "sus")], signs=[sg("INFINITY?", "leo", "w3", GOLD, 0.9)], life=[0, 0],
      shots=[sh(0, "leo", "medium", 0)]),
 dict(set=D, place=fam("leo", "max", "mom", "dad"),
      do=[{"who": "leo", "do": "wave", "at": 0, "face": "happy"}, {"who": "max", "do": "wave", "at": "w1", "face": "happy"},
          {"who": "mom", "do": "wave", "at": "w2", "face": "happy"}, f("dad", "happy")],
      life=[0, 0], shots=[sh(0, ["leo", "max", "mom", "dad"], "wide", 0)]),
]
assert len(B) == len(T), (len(B), len(T))
p["beats"] = [dict(text=t, **b) for t, b in zip(T, B)]
p["cast"] = {"leo": "red", "suit": "principal", "max": "remy", "mom": "mom", "dad": "dad", "milo": "milo", "mia": "mia"}
json.dump(p, open(clip + "/plan.json", "w", encoding="utf8"), indent=1)
print("ok", len(B))
