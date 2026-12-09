"""Dark-green technical diagram slides (reference style). Each diagram is f(t)->RGBA frame, t in [0,1]
for the build animation; the last frame is held for the rest of the shot."""
import math
from PIL import Image, ImageDraw
from gfx import W, H, S, GOLD, WHITE, font, ease, ease_out, green_bg, heading, tracked

LINE = 3 * S
DIM = (255, 255, 255, 90)


def _txt_c(d, x, y, s, size=16, w="Bold", fill=WHITE):
    f = font(size * S, w); tw = d.textlength(s, font=f); d.text((x - tw / 2, y), s, font=f, fill=fill)


def iron_outline(cx, cy, scale=1.0):
    """Back view of an iron head: hosel on the left, toe on the right."""
    k = S * scale
    pts = [(-230, 70), (-205, -40), (-150, -70), (190, -125), (235, -95), (245, -20), (225, 60), (170, 95), (-170, 95)]
    hosel = [(-235, 70), (-255, -200), (-225, -205), (-200, -40)]
    tr = lambda p: (cx + p[0] * k, cy + p[1] * k)
    return [tr(p) for p in pts], [tr(p) for p in hosel]


def draw_iron(d, cx, cy, kind, t=1.0, scale=1.0, hl=GOLD):
    head, hosel = iron_outline(cx, cy, scale)
    k = S * scale
    d.polygon(hosel, outline=WHITE, width=LINE)
    d.polygon(head, outline=WHITE, width=LINE)
    a = int(255 * ease(t))
    if kind == "blade":  # mass band behind the centre of the face
        band = [(cx - 150 * k, cy + 10 * k), (cx + 175 * k, cy - 30 * k), (cx + 190 * k, cy + 45 * k), (cx - 150 * k, cy + 70 * k)]
        d.polygon(band, fill=hl[:3] + (a,))
    elif kind == "cavity":  # mass pushed to the perimeter
        inner = [(cx - 135 * k, cy + 40 * k), (cx - 120 * k, cy - 30 * k), (cx + 170 * k, cy - 80 * k), (cx + 195 * k, cy + 20 * k), (cx + 160 * k, cy + 55 * k)]
        d.polygon(head, fill=hl[:3] + (a,))
        d.polygon(inner, fill=(20, 40, 24, 255), outline=WHITE, width=2 * S)
    elif kind == "ping69":
        c1 = [(cx - 140 * k, cy + 60 * k), (cx + 175 * k, cy + 45 * k), (cx + 175 * k, cy + 75 * k), (cx - 140 * k, cy + 82 * k)]
        c2 = [(cx - 125 * k, cy - 5 * k), (cx + 170 * k, cy - 75 * k), (cx + 200 * k, cy + 5 * k), (cx - 120 * k, cy + 38 * k)]
        for i, c in enumerate((c1, c2)):
            ti = ease((t - i * 0.4) / 0.6)
            if ti > 0:
                d.polygon(c, fill=(20, 40, 24, 255), outline=hl[:3] + (int(255 * ti),), width=3 * S)


def frame(fn, t):
    im = green_bg(); d = ImageDraw.Draw(im, "RGBA"); fn(d, t); return im


def heel_toe(d, t):
    heading(d, "Karsten's putter", "Weight moved to the heel and toe")
    cx, cy = W / 2, H / 2 + 80 * S
    d.rounded_rectangle([cx - 300 * S, cy - 60 * S, cx + 300 * S, cy + 60 * S], 20 * S, outline=WHITE, width=LINE)
    d.line([(cx - 40 * S, cy - 60 * S), (cx - 20 * S, cy - 330 * S)], fill=WHITE, width=LINE)
    e = ease(t)
    for sx in (-1, 1):
        x = cx + sx * (40 + 200 * e) * S
        d.rounded_rectangle([x - 55 * S, cy - 45 * S, x + 55 * S, cy + 45 * S], 12 * S, fill=GOLD + (230,))
    if t > 0.6:
        _txt_c(d, cx - 240 * S, cy + 90 * S, "HEEL", 15)
        _txt_c(d, cx + 240 * S, cy + 90 * S, "TOE", 15)


def blade_mass(d, t):
    heading(d, "Traditional forged blade", "Mass sits right behind the centre")
    draw_iron(d, W / 2, H / 2 + 120 * S, "blade", t, 1.6)
    if t > 0.5:
        a = int(255 * ease((t - 0.5) / 0.5))
        _txt_c(d, W / 2 + 40 * S, H / 2 + 330 * S, "THICK BAND OF STEEL", 16, fill=GOLD + (a,))


def strike_twist(d, t):
    heading(d, "The miss", "Centre strike vs toe strike")
    for i, (label, off) in enumerate((("PURE", 0), ("TOE", 150))):
        cx = W / 2 + (-480 + 960 * i) * S; cy = H / 2 + 120 * S
        ang = 0 if i == 0 else -9 * ease(t)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
        draw_iron(ld, cx, cy, "blade", 1, 1.0)
        dx = cx + off * S
        ld.ellipse([dx - 18 * S, cy - 8 * S, dx + 18 * S, cy + 28 * S], fill=WHITE)
        if ang:
            layer = layer.rotate(ang, center=(cx, cy), resample=Image.BICUBIC)
        d._image.alpha_composite(layer)
        _txt_c(d, cx, cy + 230 * S, label, 18, fill=GOLD if i else WHITE)
        if i == 1 and t > 0.5:
            _txt_c(d, cx, cy + 270 * S, "head twists, ball comes up short and right", 13, "SemiBold")


def ping69(d, t):
    heading(d, "1961", "Two cavities milled into a forged head")
    draw_iron(d, W / 2, H / 2 + 120 * S, "ping69", t, 1.6)
    if t > 0.8:
        _txt_c(d, W / 2, H / 2 + 340 * S, "PING 69  •  THE FIRST PERIMETER-WEIGHTED IRON", 15, fill=GOLD)


def blade_vs_cavity(d, t):
    heading(d, "Same job, different weight", "Blade vs cavity back")
    for i, (k, lab) in enumerate((("blade", "BLADE"), ("cavity", "CAVITY BACK"))):
        cx = W / 2 + (-470 + 940 * i) * S
        draw_iron(d, cx, H / 2 + 100 * S, k, ease((t - i * 0.3) / 0.7), 1.0)
        _txt_c(d, cx, H / 2 + 260 * S, lab, 20, fill=GOLD if i else WHITE)


def split_set(d, t):
    heading(d, "Masters, April 1997", "Tiger's blended set")
    labels = ["2", "3", "4", "5", "6", "7", "8", "9", "PW"]
    x0 = W / 2 - 4 * 170 * S; base = H / 2 + 290 * S
    for i, lab in enumerate(labels):
        ti = ease(t * 1.8 - i * 0.08)
        if ti <= 0: continue
        x = x0 + i * 170 * S; hgt = (470 - i * 18) * S * ti
        col = GOLD if i < 3 else WHITE
        d.line([(x, base - hgt), (x, base)], fill=col, width=4 * S)
        d.polygon([(x - 6 * S, base), (x + 36 * S, base), (x + 42 * S, base - 26 * S), (x - 2 * S, base - 34 * S)], fill=col)
        _txt_c(d, x + 14 * S, base + 22 * S, lab, 16)
    if t > 0.7:
        _txt_c(d, x0 + 170 * S + 14 * S, base + 70 * S, "MIZUNO MP-29", 16, fill=GOLD)
        _txt_c(d, x0 + 6 * 170 * S, base + 70 * S, "MIZUNO MP-14", 16)


def grooves(d, t):
    heading(d, "1984 rule change", "V groove vs U groove")
    for i, (lab, shape) in enumerate((("V GROOVE", "v"), ("U / \"SQUARE\" GROOVE", "u"))):
        cx = W / 2 + (-480 + 960 * i) * S; top = H / 2 - 20 * S
        e = ease((t - i * 0.35) / 0.65)
        if e <= 0: continue
        pts = [(cx - 330 * S, top), (cx - 110 * S, top)]
        if shape == "v":
            pts += [(cx, top + 220 * S * e), (cx + 110 * S, top)]
        else:
            pts += [(cx - 110 * S, top + 220 * S * e), (cx + 110 * S, top + 220 * S * e), (cx + 110 * S, top)]
        pts += [(cx + 330 * S, top)]
        d.line(pts, fill=GOLD if i else WHITE, width=5 * S, joint="curve")
        _txt_c(d, cx, top + 300 * S, lab, 20, fill=GOLD if i else WHITE)


def groove_spacing(d, t):
    heading(d, "The measurement fight", "Where does a groove start?")
    top = H / 2 - 60 * S; r = 40 * S
    xs = [W / 2 - 420 * S, W / 2 + 120 * S]
    pts = [(W / 2 - 900 * S, top)]
    for x in xs:
        pts += [(x - r, top), (x, top + r), (x, top + 240 * S), (x + 220 * S, top + 240 * S), (x + 220 * S, top + r), (x + 220 * S + r, top)]
    pts += [(W / 2 + 900 * S, top)]
    d.line(pts, fill=WHITE, width=5 * S, joint="curve")
    e1 = ease(t / 0.5); e2 = ease((t - 0.45) / 0.5)
    y1 = top - 60 * S; y2 = top + 330 * S
    if e1 > 0:
        a, b = xs[0] + 220 * S + r, xs[1] - r
        d.line([(a, y1), (a + (b - a) * e1, y1)], fill=WHITE, width=3 * S)
        _txt_c(d, (a + b) / 2, y1 - 50 * S, "USGA: EDGE TO EDGE", 15)
    if e2 > 0:
        a, b = xs[0] + 220 * S, xs[1]
        d.line([(a, y2), (a + (b - a) * e2, y2)], fill=GOLD, width=3 * S)
        _txt_c(d, (a + b) / 2, y2 + 20 * S, "KARSTEN: WALL TO WALL", 15, fill=GOLD)


def timeline(items, kicker, title):
    def f(d, t):
        heading(d, kicker, title)
        n = len(items); x0, x1 = W / 2 - 820 * S, W / 2 + 820 * S; y = H / 2 + 40 * S
        d.line([(x0, y), (x0 + (x1 - x0) * ease(t), y)], fill=DIM, width=3 * S)
        for i, (yr, lab, hl) in enumerate(items):
            ti = ease((t * 1.3 - i / n) * 2)
            if ti <= 0: continue
            x = x0 + (x1 - x0) * (i + 0.5) / n
            col = GOLD if hl else WHITE
            d.ellipse([x - 14 * S, y - 14 * S, x + 14 * S, y + 14 * S], fill=col)
            _txt_c(d, x, y - 110 * S, yr, 36, "ExtraBold", fill=col + (int(255 * ti),))
            for j, ln in enumerate(lab.split("\n")):
                _txt_c(d, x, y + 50 * S + j * 40 * S, ln, 17, "SemiBold", fill=(255, 255, 255, int(255 * ti)))
    return f


def loft_lines(title_k, title, pairs, note=None):
    """pairs: list of (label, degrees, highlighted). Draws loft lines fanned from a common face point."""
    def f(d, t):
        heading(d, title_k, title)
        n = len(pairs); gap = (560 if n > 2 else 720) * S
        for i, (lab, deg, hl) in enumerate(pairs):
            cx = W / 2 - gap * (n - 1) / 2 + gap * i
            e = ease((t - i * 0.2) / 0.55)
            col = GOLD if hl else WHITE
            base = H / 2 + 250 * S
            d.line([(cx - 170 * S, base), (cx + 170 * S, base)], fill=DIM, width=2 * S)
            d.line([(cx, base), (cx, base - 300 * S)], fill=DIM, width=2 * S)
            if e > 0:
                a = math.radians(deg * e)
                d.line([(cx, base), (cx + math.sin(a) * 300 * S, base - math.cos(a) * 300 * S)], fill=col, width=5 * S)
                _txt_c(d, cx + 20 * S, base - 420 * S, f"{deg * e:.1f}°".replace(".0°", "°"), 60, "ExtraBold", fill=col)
            _txt_c(d, cx, base + 30 * S, lab, 17, fill=col)
        if note:
            _txt_c(d, W / 2, H - 70 * S, note, 11, "Medium", fill=(210, 210, 210))
    return f


def launch_lines(d, t):
    heading(d, "Golf Digest Rapsodo test", "Stronger loft, lower launch")
    ox, oy = W / 2 - 700 * S, H / 2 + 330 * S
    d.line([(ox - 100 * S, oy), (ox + 1450 * S, oy)], fill=DIM, width=3 * S)
    for i, (deg, lab, col) in enumerate(((21.0, "32° players iron", WHITE), (15.3, "26.5° game improvement", GOLD))):
        e = ease((t - i * 0.3) / 0.7)
        if e <= 0: continue
        a = math.radians(deg); L = 1350 * S * e
        d.line([(ox, oy), (ox + math.cos(a) * L, oy - math.sin(a) * L)], fill=col, width=5 * S)
        if e > 0.95:
            _txt_c(d, ox + math.cos(a) * 1350 * S - 100 * S, oy - math.sin(a) * 1350 * S - 60 * S, lab, 17, fill=col)
    if t > 0.85:
        _txt_c(d, W / 2, oy + 40 * S, "5.7° LOWER LAUNCH", 24, "ExtraBold", fill=GOLD)
        _txt_c(d, W / 2, H - 70 * S, "Launch lines illustrative; difference as reported by Golf Digest", 11, "Medium", fill=(210, 210, 210))


def descent(d, t):
    heading(d, "MyGolfSpy stock 6-iron test", "Landing angle")
    gy = H / 2 + 330 * S; gx = W / 2 + 380 * S
    d.line([(W / 2 - 900 * S, gy), (W / 2 + 800 * S, gy)], fill=DIM, width=3 * S)
    for i, (deg, lab, col) in enumerate(((43.5, "BLADE  43.5°", GOLD), (39.8, "GAME IMPROVEMENT  ~40°", WHITE))):
        e = ease((t - i * 0.3) / 0.7)
        if e <= 0: continue
        a = math.radians(deg); L = 760 * S
        sx, sy = gx - math.cos(a) * L, gy - math.sin(a) * L
        d.line([(sx, sy), (sx + (gx - sx) * e, sy + (gy - sy) * e)], fill=col, width=5 * S)
        _txt_c(d, sx - (60 + 330 * i) * S, sy - 60 * S + i * 40 * S, lab, 18, fill=col)
    if t > 0.85:
        _txt_c(d, W / 2, H - 70 * S, "Angles as reported by MyGolfSpy; lines drawn to scale", 11, "Medium", fill=(210, 210, 210))


def dispersion(d, t):
    heading(d, "MyGolfSpy shot area (sq yd)", "Stock lofts  vs  matched lofts")
    rows = (("STOCK", 1094, 1191), ("MATCHED 27°", 777, 886))
    for i, (lab, b, g) in enumerate(rows):
        cx = W / 2 + (-440 + 880 * i) * S; cy = H / 2 + 60 * S
        e = ease((t - i * 0.3) / 0.7)
        if e <= 0: continue
        for area, col, txt in ((g, WHITE, f"GI  {g:,}"), (b, GOLD, f"BLADE  {b:,}")):
            rx = math.sqrt(area / 1191) * 330 * S * e; ry = rx * 0.5
            d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=col, width=4 * S)
        _txt_c(d, cx, cy + 230 * S, lab, 20)
        _txt_c(d, cx, cy + 280 * S, f"BLADE {b:,}  •  GAME IMPROVEMENT {g:,}", 15, "SemiBold", fill=(230, 230, 230))


def strike_pattern(d, t, spread):
    import random
    random.seed(7 if spread else 3)
    heading(d, "The foot-powder test", "Tight pattern" if not spread else "Heel-to-toe pattern")
    cx, cy = W / 2, H / 2 + 100 * S
    head, hosel = iron_outline(cx, cy, 1.7)
    d.polygon(hosel, outline=WHITE, width=LINE); d.polygon(head, outline=WHITE, width=LINE)
    n = int(20 * ease(t))
    for i in range(n):
        if spread:
            x = cx + random.uniform(-280, 300) * S; y = cy + random.uniform(-70, 90) * S
        else:
            x = cx + 40 * S + random.gauss(0, 22) * S; y = cy + 20 * S + random.gauss(0, 18) * S
        d.ellipse([x - 12 * S, y - 12 * S, x + 12 * S, y + 12 * S], fill=GOLD + (200,))
    if t > 0.9:
        _txt_c(d, cx, cy + 300 * S, "20 BALLS  •  " + ("SCATTERED: STAY IN A CAVITY BACK" if spread else "A QUARTER-SIZED PATCH: TRY A BLADE"), 16, fill=GOLD)


DIAGRAMS = {
    "heel_toe": heel_toe, "blade_mass": blade_mass, "strike_twist": strike_twist, "ping69": ping69,
    "blade_vs_cavity": blade_vs_cavity, "split_set": split_set, "grooves": grooves, "groove_spacing": groove_spacing,
    "launch": launch_lines, "descent": descent, "dispersion": dispersion,
    "strike_tight": lambda d, t: strike_pattern(d, t, False), "strike_spread": lambda d, t: strike_pattern(d, t, True),
    "legal_timeline": timeline([("1984", "USGA allows\nU grooves", False), ("1989", "Ping & 9 pros\nsue the Tour", True),
                                ("1990", "USGA settles,\nEye 2 grandfathered", False), ("1993", "Tour settles,\npays Ping's fees", True)],
                               "The groove war", "Seven years in court"),
    "loft_7iron": loft_lines("Loft creep", "The modern 7-iron",
                             [("7-IRON, 1980s", 35.5, False), ("GAME IMPROVEMENT 7-IRON", 28, True), ("5-IRON, A CENTURY AGO", 36, False)],
                             "Golf Magazine; Golf Digest Hot List average"),
    "loft_pw": loft_lines("Where the gap wedge came from", "Pitching wedge loft",
                          [("PITCHING WEDGE, c. 2000", 47.5, False), ("STRONGEST TODAY", 40, True)], "Golf Monthly"),
}


def render(name, n=45):
    fn = DIAGRAMS[name]
    return [frame(fn, i / n) for i in range(n + 1)]
