import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kb_common import *
clip = sys.argv[1]
p = json.load(open(clip + "/plan.json", encoding="utf8"))
T = [b["text"] for b in p["beats"]]
def fing(z0, z1, at1, key="DELETE", name="finger"):
    x = KEYX[key]
    return {"prop": "finger", "name": name, "pos": [x, KY, z0], "path": [[0, x, KY, 0, z0], [at1, x, KY, 0, z1]]}
def hold(key, name="finger"):
    x = KEYX[key]
    return {"prop": "finger", "name": name, "pos": [x, KY, KTOP]}
BALL = lambda x=57.0: {"prop": "soccer_ball", "name": "ball", "pos": [x, 1.5, 0.0]}
N = "night"
K3 = {"lily": [46.0, 1.5, 15], "tess": [51.0, 1.5, -10], "kai": [41.0, 1.5, 20]}
def k3(**kw):
    d = json.loads(json.dumps(K3)); d.update(kw); return d
B = [
 # 0 hook: finger dropping toward Tess, Lily sprints in
 dict(look=N, place={"tess": [55.0, 1.5, 0], "lily": [36.0, 2.0, -90]}, props=[fing(16.0, 12.0, "w14"), BALL()],
      do=[f("tess", "terror"), {"who": "tess", "do": "look", "nod": -25, "at": 0},
          {"who": "lily", "do": "run", "to": [44.0, 2.0], "at": 0}, f("lily", "angry", 0)],
      sfx=[["whoosh", 0, 0.6]],
      shots=[sh(0, "lily", "medium", -10, follow=True), sh("w7", ["tess", "prop:finger"], "wide", 0)]),
 dict(look=N, place={"lily": [44.0, 2.0, 0]}, do=[f("lily", "angry")], shots=[sh(0, "lily", "close", 0)]),
 dict(look=N, place={"lily": [44.0, 2.0, -90]}, do=[{"who": "lily", "do": "run", "to": [48.0, 2.0], "at": 0}],
      shots=[sh(0, "lily", "medium", -10, follow=True)]),
 dict(look=N, place={"kai": [38.0, 2.0, -20], "lily": [48.0, 2.0, -90]},
      do=[f("kai", "scream"), {"who": "kai", "do": "point", "xy": [50.0, 2.0], "at": "w1"},
          {"who": "lily", "do": "run", "to": [51.5, 2.0], "at": "w5"}],
      shots=[sh(0, "kai", "medium", 0), sh("w5", "lily", "medium", -10, follow=True)]),
 dict(look=N, place={"tess": [55.0, 1.5, 0]}, props=[fing(12.0, 10.5, "w9"), BALL()],
      do=[f("tess", "terror")], shots=[sh(0, "tess", "medium", 0, height="ground"), sh("w3", "prop:finger", "wide", 0)]),
 dict(look=N, place={"tess": [55.0, 1.5, 0]}, props=[fing(10.5, 9.0, "w1"), BALL()],
      do=[f("tess", "scream")], shots=[sh(0, "tess", "close", 0, punch=0)]),
 dict(look=N, place={"tess": [55.0, 1.5, 0], "lily": [51.5, 2.0, -60]}, props=[fing(9.0, 7.5, "w1"), BALL()],
      do=[f("lily", "terror")], shots=[sh(0, ["lily", "tess"], "medium", 0, punch=0)]),
 dict(look=N, place={"tess": [55.0, 1.5, 0], "lily": [51.5, 2.0, -60]}, props=[hold("DELETE") | {"pos": [56.0, KY, 7.5]}, BALL()],
      do=[{"who": "lily", "do": "turn", "yaw": 90, "at": "w1"}, {"who": "tess", "do": "turn", "yaw": 90, "at": "w1"},
          f("tess", "terror", "w1"), {"who": "lily", "do": "fall", "face": "terror", "at": "w4"},
          {"who": "tess", "do": "fall", "face": "terror", "at": "w4"}],
      sfx=[["whoosh", "w3", 0.6]], shots=[sh(0, ["lily", "tess"], "medium", 0)]),
 dict(look=N, place={"lily": [48.0, 2.0, 0], "tess": [51.5, 1.5, 0]},
      props=[{"prop": "finger", "name": "finger", "pos": [56.0, KY, 7.5],
              "path": [[0, 56.0, KY, 0, 7.5], [0.12, 56.0, KY, 0, KTOP], [0.25, 56.0, KY, 0, KTOP - 0.4]]}],
      do=[{"who": "lily", "do": "lie", "x": 47.0, "y": 2.0, "z": 0.0, "yaw": 90, "at": 0},
          {"who": "tess", "do": "lie", "x": 50.5, "y": 1.5, "z": 0.0, "yaw": 90, "at": 0}],
      sfx=[["thud", 0.12, 1.0], ["ui_pop", 0.2, 0.6]], shots=[sh(0, {"x": 52, "y": 1}, "wide", 0, kick=0.12)]),
 dict(look=N, place={"lily": [48.0, 2.0, 0], "tess": [51.5, 1.5, 0]},
      props=[{"prop": "finger", "name": "finger", "pos": [56.0, KY, KTOP], "path": [[0, 56.0, KY, 0, KTOP], ["w5", 56.0, KY, 0, KTOP], ["w8", 56.0, KY, 0, 60.0]]}],
      do=[{"who": "lily", "do": "lie", "x": 47.0, "y": 2.0, "z": 0.0, "yaw": 90, "at": 0},
          {"who": "tess", "do": "lie", "x": 50.5, "y": 1.5, "z": 0.0, "yaw": 90, "at": 0}],
      shots=[sh(0, {"x": 53, "y": 1}, "wide", 0, height="ground")]),
 dict(look=N, place={"lily": [47.0, 2.0, 0], "tess": [51.0, 1.5, 0]},
      do=[{"who": "lily", "do": "lie", "x": 47.0, "y": 2.0, "z": 0.0, "yaw": 90, "at": 0},
          {"who": "tess", "do": "lie", "x": 50.5, "y": 1.5, "z": 0.0, "yaw": 90, "at": 0},
          {"who": "lily", "do": "get_up", "at": "w1"}, {"who": "tess", "do": "get_up", "at": "w2"},
          f("lily", "happy", "w5"), f("tess", "happy", "w6")],
      shots=[sh(0, ["lily", "tess"], "medium", 0)]),
 dict(look=N, place={"lily": [47.0, 2.0, 10], "tess": [51.0, 1.5, -10]},
      do=[{"who": "tess", "do": "look", "turn": 40, "at": "w1"}, f("tess", "sad", "w3")],
      shots=[sh(0, "tess", "medium", 0), sh("w3", {"x": 56, "y": 1.5}, "medium", 0)]),
 dict(look=N, place={"tess": [51.0, 1.5, -10]}, do=[f("tess", "teary")], shots=[sh(0, "tess", "close", 0)]),
 dict(look=N, place={"lily": [47.0, 2.0, 10], "tess": [51.0, 1.5, -10]},
      do=[f("tess", "cry", "w1"), f("lily", "cry", "w5")], shots=[sh(0, "tess", "close", 0), sh("w4", "lily", "close", 0)]),
 dict(look=N, place=k3(), do=[{"who": "lily", "do": "look", "nod": -20, "at": "w2"}],
      shots=[sh(0, ["kai", "lily", "tess"], "wide", 0, height="high")]),
 dict(look=N, place=k3(), do=[{"who": "kai", "do": "look", "nod": -20, "at": 0}, {"who": "lily", "do": "look", "nod": -20, "at": 0}],
      shots=[sh(0, ["kai", "lily"], "medium", 0, height="ground")]),
 dict(look=N, place=k3(), do=[f("kai", "talk"), f("kai", "worried", "w5"), {"who": "kai", "do": "point", "xy": [41.0, -60.0], "at": "w3"}],
      shots=[sh(0, "kai", "medium", 0), sh("w5", ["kai", "lily"], "medium", 0)]),
 dict(look=N, place=k3(), do=[f("lily", "shock", "w2"), f("kai", "shock", "w2"), f("tess", "shock", "w2")],
      shots=[sh(0, ["kai", "lily", "tess"], "medium", 0)]),
 dict(look=N, place=k3(), props=[press("CTRL", ["w4"]), press("Z", ["w4"], name="finger2")],
      sfx=thuds("w4"), shots=[sh(0, {"x": -78, "y": 1}, "wide", 0, kick="w4")]),
 dict(look=N, place=k3(), props=[hold("CTRL"), hold("Z", "finger2")], sfx=[["ding", 0, 0.6]],
      shots=[sh(0, {"x": -71, "y": 0}, "medium", 0)]),
 dict(look=N, place=k3(), props=[hold("CTRL"), hold("Z", "finger2")], sfx=[["ding", "w1", 0.6]],
      shots=[sh(0, {"x": -86, "y": 0}, "medium", 0)]),
 dict(look=N, place=k3(), do=[f("lily", "shock"), f("tess", "shock"), f("kai", "shock")],
      sfx=[["sparkle", 0, 0.8], ["rise", 0, 0.6]], shots=[sh(0, ["kai", "lily", "tess"], "wide", 0, height="high", punch=0)]),
 dict(place=k3(), do=[{"who": "lily", "do": "look", "nod": 25, "at": 0}, f("lily", "shock"), f("tess", "joy", "w3")],
      sfx=[["sparkle", 0, 0.7], ["rise", "w2", 0.5]], life=[0, 0], shots=[sh(0, ["lily", "tess"], "medium", 0, height="ground")]),
 dict(place=k3(), props=[{"prop": "soccer_ball", "name": "ball", "pos": [56.0, 2.0, 18.0],
                          "path": [[0, 56.0, 2.0, 0, 18.0], ["w6", 52.0, 3.0, 0, 3.2]]}],
      do=[f("tess", "shock"), f("tess", "joy", "w6")], sfx=[["boing", "w6", 0.6]], life=[0, 0],
      not_shown={"flying": "the ball flies back as a moving prop"},
      shots=[sh(0, ["tess", "prop:ball"], "wide", 0)]),
 dict(place=k3(), props=[{"prop": "soccer_ball", "name": "ball", "pos": [52.0, 3.0, 3.2]}],
      do=[f("tess", "joy"), {"who": "tess", "do": "hop", "at": "w2"}], life=[0, 0], shots=[sh(0, "tess", "medium", 0)]),
 dict(place=k3(), props=[{"prop": "soccer_ball", "name": "ball", "pos": [52.0, 3.0, 3.2]}],
      do=[{"who": "lily", "do": "look", "nod": -25, "at": "w2"}, f("lily", "shock", "w2")], life=[0, 0],
      shots=[sh(0, "lily", "close", 0)]),
 dict(place=k3(fogg=[49.0, 4.0, 0]), flying={"fogg": 34.0}, props=[BALL(52.0)],
      do=[{"who": "fogg", "do": "fly", "h": 22, "dur": 2.0, "at": 0}, f("fogg", "shock")], life=[0, 0],
      not_shown={"falling": "he floats down here and drops two lines later"},
      shots=[sh(0, "fogg", "wide", 0)]),
 dict(place=k3(fogg=[49.0, 4.0, 0]), flying={"fogg": 22.0}, props=[BALL(52.0)],
      do=[{"who": "fogg", "do": "fly", "h": 14, "dur": 1.5, "at": 0}, f("fogg", "happy")], life=[0, 0],
      shots=[sh(0, "fogg", "medium", 0, follow=True)]),
 dict(place=k3(fogg=[49.0, 4.0, 0]), flying={"fogg": 14.0}, props=[BALL(52.0)],
      do=[{"who": "fogg", "do": "hold", "item": "mailbag", "at": 0, "arm": "down"}], life=[0, 0],
      shots=[sh(0, "fogg", "medium", 0, follow=True)]),
 dict(place=k3(fogg=[49.0, 4.0, 0]), props=[BALL(52.0)],
      do=[{"who": "fogg", "do": "hold", "item": "mailbag", "at": 0, "arm": "down"},
          {"who": "fogg", "do": "drop", "height": 12, "time": 0.6, "at": "w2", "face": "dizzy"}],
      life=[0, 0], shots=[sh(0, ["lily", "fogg"], "wide", 0, kick="w2")]),
 dict(place=k3(fogg=[49.0, 4.0, 0]), props=[BALL(52.0)],
      do=[{"who": "fogg", "do": "hold", "item": "mailbag", "at": 0, "arm": "down"},
          {"who": "fogg", "do": "loop", "kind": "scrub", "at": 0, "until": "w3"},
          {"who": "fogg", "do": "look", "turn": 30, "at": "w5"}, {"who": "fogg", "do": "look", "turn": -30, "at": "w6"}],
      not_shown={"brushed": "he brushes his clothes off, no toothbrush"}, life=[0, 0],
      shots=[sh(0, "fogg", "medium", 0)]),
 dict(place=k3(fogg=[49.0, 4.0, 0]), props=[BALL(52.0)],
      do=[{"who": "fogg", "do": "hold", "item": "mailbag", "at": 0, "arm": "down"}, f("fogg", "talk"), f("fogg", "happy", "w4")],
      life=[0, 0], shots=[sh(0, "fogg", "close", 0)]),
 dict(place=k3(fogg=[49.0, 4.0, 0]), props=[BALL(52.0)], do=[f("kai", "dizzy"), {"who": "kai", "do": "fall_back", "at": "w1"}],
      life=[0, 0], shots=[sh(0, "kai", "medium", 0, kick="w1+0.2")]),
 dict(place=k3(fogg=[49.0, 4.0, 0]), props=[BALL(52.0)], do=[{"who": "tess", "do": "hug", "to": "fogg", "at": "w1", "face": "joy"}],
      life=[0, 0], shots=[sh(0, "tess", "medium", 40)]),
 dict(place=k3(fogg=[49.0, 4.0, 0]), props=[BALL(52.0)], do=[f("lily", "smug")], life=[0, 0], shots=[sh(0, "lily", "close", 0)]),
 dict(place=k3(fogg=[49.0, 4.0, 0]), props=[BALL(52.0)], do=[f("lily", "happy")], life=[1, 1],
      shots=[sh(0, "lily", "medium", 0), sh("w5", ["lily", "fogg", "tess"], "wide", 0, height="high")]),
 dict(place=k3(fogg=[49.0, 4.0, 0]), props=[BALL(52.0)], do=[f("lily", "happy"), f("fogg", "happy"), f("tess", "joy")], life=[1, 1],
      shots=[sh(0, ["lily", "fogg", "tess"], "medium", 0)]),
 dict(place=k3(fogg=[49.0, 4.0, 0]), props=[BALL(52.0)],
      do=[{"who": "lily", "do": "wave", "at": "w3", "face": "joy"}, {"who": "tess", "do": "wave", "at": "w5", "face": "joy"},
          {"who": "fogg", "do": "wave", "at": "w6", "face": "happy"}], life=[1, 1],
      shots=[sh(0, "lily", "medium", 0), sh("w5", ["lily", "fogg", "tess"], "medium", 0)]),
]
assert len(B) == len(T), (len(B), len(T))
out = []
for t, b in zip(T, B):
    b.setdefault("set", "keyboard"); b.setdefault("life", [0, 0])
    out.append(dict(text=t, **b))
p["beats"] = out
p["cast"] = {"lily": "lily", "kai": "kai", "tess": "tess", "fogg": "fogg"}
json.dump(p, open(clip + "/plan.json", "w", encoding="utf8"), indent=1)
print("ok", len(out))
