KEYX = {"Z": -86, "CTRL": -71, "W": -54, "F": -40, "J": -26, "SPACE": 0, "BACKSPACE": 31, "DELETE": 56}
KY, KTOP = -10.0, 5.5


def sh(at, on, size="medium", az=0, height="chest", **k):
    return dict(at=at, on=on, size=size, height=height, az=az, **k)


def f(who, face, at=0):
    return {"who": who, "do": "face", "face": face, "at": at}


def press(key, hits, name="finger", start_z=80.0, up_z=80.0, t0=None):
    """A finger prop that slams down on `key` at each hit time ("wN" or seconds) and lifts back up."""
    x = KEYX[key]
    path = []
    first = hits[0]
    path.append([t0 if t0 is not None else _off(first, -0.3), x, KY, 0, start_z])
    for h in hits:
        path += [[_off(h, -0.18), x, KY, 0, 26.0], [h, x, KY, 0, KTOP], [_off(h, 0.1), x, KY, 0, KTOP - 0.4],
                 [_off(h, 0.4), x, KY, 0, up_z]]
    # de-duplicate / sort by time is done by the engine interpolation in order given
    return {"prop": "finger", "name": name, "pos": [x, KY, up_z], "path": path}


def _off(t, d):
    if isinstance(t, (int, float)):
        return max(0.0, t + d)
    if "+" in t or "-" in t[1:]:
        import re
        m = re.match(r"(w\d+)([+-][\d.]+)", t)
        return "%s%+.2f" % (m.group(1), float(m.group(2)) + d)
    return "%s%+.2f" % (t, d)


def thuds(*ats, g=0.9):
    return [["thud", a, g] for a in ats]
