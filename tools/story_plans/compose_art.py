import math, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
TH, OUT, FONTS = sys.argv[1], sys.argv[2], sys.argv[3]

def red_bg(w, h, cx, cy, rays=24):
    # radial gradient: bright red centre -> deep red edges
    g = Image.radial_gradient("L").resize((w, h))          # 0 centre .. 255 edge (centred)
    g = ImageChops.offset(g, int(cx - w / 2), int(cy - h / 2))
    inner, outer = (240, 40, 40), (120, 0, 10)
    bg = Image.new("RGB", (w, h))
    bg = Image.composite(Image.new("RGB", (w, h), outer), Image.new("RGB", (w, h), inner), g)
    # sunburst rays from the centre
    r = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(r)
    R = math.hypot(w, h)
    for k in range(rays):
        a0 = 2 * math.pi * k / rays
        a1 = a0 + math.pi / rays
        d.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=38)
    r = r.filter(ImageFilter.GaussianBlur(2))
    bg = Image.composite(Image.new("RGB", (w, h), (255, 120, 110)), bg, r)
    return bg

def outlined(im, stroke, color=(255, 255, 255)):
    a = im.split()[3]
    big = a.filter(ImageFilter.MaxFilter(3))
    for _ in range(max(1, stroke // 2) - 1):
        big = big.filter(ImageFilter.MaxFilter(3))
    big = big.filter(ImageFilter.GaussianBlur(1))
    base = Image.new("RGBA", im.size, color + (0,))
    base.putalpha(big)
    shadow = Image.new("RGBA", im.size, (40, 0, 0, 0))
    shadow.putalpha(big.filter(ImageFilter.GaussianBlur(stroke * 2)).point(lambda v: int(v * 0.6)))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(shadow, (0, stroke))
    out.alpha_composite(base)
    out.alpha_composite(im)
    return out

def load(name, h=None, pad=0.12):
    im = Image.open(os.path.join(TH, name)).convert("RGBA")
    im = im.crop(im.getbbox())
    p = int(max(im.size) * pad)
    c = Image.new("RGBA", (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0)); c.paste(im, (p, p))
    if h:
        c = c.resize((int(c.width * h / c.height), h), Image.LANCZOS)
    return c

def text(draw, xy, s, size, font, stroke, anchor="mm", fill=(255, 255, 255)):
    f = ImageFont.truetype(font, size)
    try: f.set_variation_by_name("Bold")
    except Exception: pass
    draw.text((xy[0], xy[1] + stroke // 2), s, font=f, fill=(60, 0, 0), anchor=anchor, stroke_width=stroke, stroke_fill=(60, 0, 0))
    draw.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))

FRED = os.path.join(FONTS, "Fredoka-var.ttf")

# ---------- profile picture 800x800 (shown as a circle) ----------
S = 800
pp = red_bg(S, S, S / 2, S * 0.42, rays=20)
leo = load("leo_smug_close.png", h=1000, pad=0.06)
leo = outlined(leo, 14)
x = (S - leo.width) // 2 + 10
pp.paste(leo, (x, S - leo.height + 250), leo)
pp.save(os.path.join(OUT, "profile_picture_800.png"))
# circle preview (how YouTube shows it)
m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).ellipse((0, 0, S - 1, S - 1), fill=255)
prev = Image.new("RGB", (S, S), (24, 24, 24)); prev.paste(pp, (0, 0), m)
prev.save(os.path.join(OUT, "_preview_profile_circle.png"))

# ---------- banner 2560x1440 (safe area 1546x423 centred) ----------
W, H = 2560, 1440
SAFE = ((W - 1546) // 2, (H - 423) // 2, (W + 1546) // 2, (H + 423) // 2)
bn = red_bg(W, H, W / 2, H / 2, rays=36)
cy = H // 2
joy = outlined(load("leo_joy_full.png", h=760, pad=0.04), 12)
pt = outlined(load("leo_point_full.png", h=760, pad=0.04), 12)
top = SAFE[1] - 10
bn.paste(joy, (560 - joy.width // 2, top), joy)
bn.paste(pt, (W - 560 - pt.width // 2 - 40, top), pt)
d = ImageDraw.Draw(bn)
text(d, (W // 2, cy - 45), "IN THIS TOWN...", 150, FRED, 14)
text(d, (W // 2, cy + 85), "weird rules. wild stories.", 62, FRED, 9, fill=(255, 230, 120))
bn.save(os.path.join(OUT, "banner_2560x1440.png"))
# preview with the safe areas marked (desktop strip + all-devices box)
pv = bn.copy(); dd = ImageDraw.Draw(pv)
dd.rectangle((0, (H - 423) // 2, W - 1, (H + 423) // 2), outline=(255, 255, 0), width=6)
dd.rectangle(SAFE, outline=(0, 255, 255), width=6)
pv.resize((1280, 720)).save(os.path.join(OUT, "_preview_banner_safe_area.png"))
print("done")
