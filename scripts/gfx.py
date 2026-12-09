"""Reference-matched graphics for the golf documentary, rendered at 3840x2160.
Every function returns full-frame RGBA PIL images (transparent where nothing is drawn),
or a list of frames for animated elements."""
import math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 3840, 2160
S = 2  # measurements are taken from the 1080p reference and doubled
FONT = next(p for p in (os.path.join(os.path.dirname(os.path.abspath(__file__)), "Montserrat.ttf"),
                        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "Montserrat.ttf")) if os.path.exists(p))
GOLD = (232, 182, 48)
WHITE = (255, 255, 255)
GREEN_D = (14, 30, 18)
GREEN_L = (28, 52, 32)
BLACK = (18, 18, 18)
_cache = {}


def font(size, weight="ExtraBold"):
    k = (size, weight)
    if k not in _cache:
        f = ImageFont.truetype(FONT, size)
        f.set_variation_by_name(weight)
        _cache[k] = f
    return _cache[k]


def ease(t):  # easeInOutCubic
    t = max(0.0, min(1.0, t))
    return 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def blank():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def tracked(draw, xy, text, f, fill, spacing, anchor_center=False):
    """Draw text with letter spacing. Returns width."""
    widths = [draw.textlength(c, font=f) for c in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x, y = xy
    if anchor_center:
        x -= total / 2
    for c, w in zip(text, widths):
        draw.text((x, y), c, font=f, fill=fill)
        x += w + spacing
    return total


def shadowed(layer, radius=10, alpha=150):
    """Soft drop shadow under the drawn content for readability (as in the reference)."""
    a = layer.split()[3]
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sh.putalpha(a.point(lambda v: v * alpha // 255).filter(ImageFilter.GaussianBlur(radius)))
    out = Image.alpha_composite(sh, layer)
    return out


# ---------- A. centered cinematic title ----------
def title_center(kicker, main, sub=None, underline=True, y=None, main_size=64):
    im = blank(); d = ImageDraw.Draw(im)
    cy = y if y is not None else H // 2 - 40
    fk = font(15 * S, "Bold"); fm = font(main_size * S, "ExtraBold")
    if kicker:
        tracked(d, (W / 2, cy - 70 * S), kicker.upper(), fk, GOLD, 9 * S, anchor_center=True)
    lines = main.split("\n")
    yy = cy - 40 * S
    for ln in lines:
        tw = d.textlength(ln, font=fm)
        d.text((W / 2 - tw / 2, yy), ln, font=fm, fill=WHITE)
        yy += int(main_size * 1.18) * S
    if sub:
        fs = font(19 * S, "SemiBold")
        tw = d.textlength(sub, font=fs)
        d.text((W / 2 - tw / 2, yy + 10 * S), sub, font=fs, fill=(235, 235, 235))
        yy += 40 * S
    if underline:
        d.rectangle([W / 2 - 22 * S, yy + 14 * S, W / 2 + 22 * S, yy + 17 * S], fill=GOLD)
    return shadowed(im, 14, 120)


# ---------- B. lower-left informational text ----------
def lower_left(kicker, main, size=30):
    im = blank(); d = ImageDraw.Draw(im)
    x, y = 56 * S, H - 150 * S
    d.rectangle([x, y - 16 * S, x + 26 * S, y - 14 * S], fill=GOLD)
    tracked(d, (x, y - 6 * S), kicker.upper(), font(11 * S, "Bold"), GOLD, 2 * S)
    d.text((x, y + 12 * S), main, font=font(size * S, "ExtraBold"), fill=WHITE)
    return shadowed(im, 12, 170)


# ---------- C. white keyword box ----------
def keybox(kicker, parts, cx=None, cy=None, size=30):
    """parts: list of (text, highlighted) tuples."""
    im = blank(); d = ImageDraw.Draw(im)
    fm = font(size * S, "ExtraBold"); fk = font(8 * S, "Bold")
    widths = [d.textlength(t, font=fm) for t, _ in parts]
    tw = sum(widths)
    padx, pady = 22 * S, 16 * S
    bw, bh = tw + 2 * padx, size * S + 2 * pady + 16 * S
    cx = cx or W * 0.62; cy = cy or H * 0.80
    x0, y0 = int(cx - bw / 2), int(cy - bh / 2)
    sh = blank(); ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + 6, x0 + bw, y0 + bh + 6], 6 * S, fill=(0, 0, 0, 110))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(14))); d = ImageDraw.Draw(im)
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], 4 * S, fill=(250, 250, 247))
    if kicker:
        tracked(d, (x0 + padx, y0 + 10 * S), kicker.upper(), fk, (120, 120, 120), 1 * S)
    x = x0 + padx; ty = y0 + pady + 10 * S
    for (t, hl), w in zip(parts, widths):
        if hl:
            d.rectangle([x - 3 * S, ty + 2 * S, x + w + 3 * S, ty + size * S + 6 * S], fill=GOLD)
        d.text((x, ty), t, font=fm, fill=BLACK)
        x += w
    return im


# ---------- D. location label ----------
def pin(d, x, y, r, color=GOLD):
    d.ellipse([x - r, y - r, x + r, y + r], fill=color)
    d.polygon([(x - r * 0.86, y + r * 0.5), (x + r * 0.86, y + r * 0.5), (x, y + r * 2.3)], fill=color)
    d.ellipse([x - r * 0.4, y - r * 0.4, x + r * 0.4, y + r * 0.4], fill=(30, 30, 30))


def location(name, sub=None):
    im = blank(); d = ImageDraw.Draw(im)
    x, y = 70 * S, H - 120 * S
    pin(d, x, y + 2 * S, 8 * S)
    d.text((x + 20 * S, y - 12 * S), name.upper(), font=font(30 * S, "ExtraBold"), fill=WHITE)
    if sub:
        d.text((x + 22 * S, y + 26 * S), sub, font=font(13 * S, "SemiBold"), fill=(230, 230, 230))
    return shadowed(im, 12, 170)


# ---------- checklist (one layer per item so items reveal on cue) ----------
def checklist_layers(kicker, items, checked_upto=None):
    x, y0, gap = 150 * S, H / 2 - (len(items) * 34 * S) / 2 - 20 * S, 66 * S
    head = blank(); d = ImageDraw.Draw(head)
    d.rectangle([x, y0 - 40 * S, x + 26 * S, y0 - 38 * S], fill=GOLD)
    tracked(d, (x, y0 - 28 * S), kicker.upper(), font(13 * S, "Bold"), GOLD, 2 * S)
    layers = [shadowed(head, 10, 160)]
    for i, it in enumerate(items):
        im = blank(); d = ImageDraw.Draw(im)
        y = y0 + 10 * S + i * gap
        b = 30 * S
        d.rounded_rectangle([x, y, x + b, y + b], 4 * S, fill=GOLD)
        d.line([(x + 7 * S, y + 16 * S), (x + 13 * S, y + 22 * S), (x + 24 * S, y + 8 * S)], fill=(20, 20, 20), width=4 * S, joint="curve")
        d.text((x + b + 20 * S, y - 3 * S), it, font=font(31 * S, "ExtraBold"), fill=WHITE)
        layers.append(shadowed(im, 10, 160))
    return layers


# ---------- counter ----------
def fmt_num(v, decimals, comma=True):
    s = f"{v:,.{decimals}f}" if comma else f"{v:.{decimals}f}"
    return s


def counter_frames(kicker, final, decimals=0, prefix="", suffix="", sub=None, n=36, start=0.0, comma=True):
    frames = []
    for i in range(n + 1):
        t = ease_out(i / n)
        v = start + (final - start) * t
        im = blank(); d = ImageDraw.Draw(im)
        fk = font(14 * S, "Bold"); fm = font(110 * S, "ExtraBold")
        tracked(d, (W / 2, H / 2 - 120 * S), kicker.upper(), fk, GOLD, 4 * S, anchor_center=True)
        txt = prefix + fmt_num(v, decimals, comma) + suffix
        tw = d.textlength(txt, font=fm)
        d.text((W / 2 - tw / 2, H / 2 - 95 * S), txt, font=fm, fill=WHITE)
        yy = H / 2 + 50 * S
        if sub:
            fs = font(20 * S, "SemiBold"); sw = d.textlength(sub, font=fs)
            d.text((W / 2 - sw / 2, yy), sub, font=fs, fill=(235, 235, 235)); yy += 42 * S
        lw = 44 * S * t
        d.rectangle([W / 2 - lw / 2, yy + 8 * S, W / 2 + lw / 2, yy + 11 * S], fill=GOLD)
        frames.append(shadowed(im, 14, 130))
    return frames


# ---------- bar chart ----------
def bar_frames(title_parts, kicker, labels, values, highlight, value_fmt="{:.0f}", n=40, unit="", note=None, vmax=None):
    """title_parts as in keybox-style headline: list of (text, highlighted)."""
    frames = []
    vmax = vmax or max(values) * 1.1
    k = len(values)
    cw = min(260 * S, int((W * 0.62) / k))
    bw = int(cw * 0.42)
    x0 = W / 2 - cw * k / 2
    base = H - 230 * S
    top = 420 * S
    for i in range(n + 1):
        im = blank(); d = ImageDraw.Draw(im)
        tracked(d, (W / 2, 250 * S), kicker.upper(), font(13 * S, "Bold"), GOLD, 3 * S, anchor_center=True)
        fm = font(40 * S, "ExtraBold")
        ws = [d.textlength(t, font=fm) for t, _ in title_parts]
        x = W / 2 - sum(ws) / 2
        for (t, hl), w in zip(title_parts, ws):
            if hl:
                d.rectangle([x - 4 * S, 282 * S, x + w + 4 * S, 336 * S], fill=GOLD)
            d.text((x, 284 * S), t, font=fm, fill=BLACK if hl else WHITE)
            x += w
        d.line([(x0 - 20 * S, base), (x0 + cw * k + 20 * S, base)], fill=(255, 255, 255, 120), width=2 * S)
        for j, (lab, v) in enumerate(zip(labels, values)):
            t = ease_out((i / n) * 1.6 - j * 0.12)
            hpx = (base - top) * (v / vmax) * t
            cx = x0 + cw * j + cw / 2
            col = GOLD if j == highlight else WHITE
            d.rectangle([cx - bw / 2, base - hpx, cx + bw / 2, base], fill=col)
            fl = font(17 * S, "Bold"); lw = d.textlength(lab, font=fl)
            d.text((cx - lw / 2, base + 16 * S), lab, font=fl, fill=WHITE)
            if t > 0.95:
                vs = value_fmt.format(v) + unit
                fv = font(22 * S, "ExtraBold"); vw = d.textlength(vs, font=fv)
                d.text((cx - vw / 2, base - hpx - 40 * S), vs, font=fv, fill=col)
        if note:
            fn_ = font(10 * S, "Medium"); nw = d.textlength(note, font=fn_)
            d.text((W - 40 * S - nw, H - 34 * S), note, font=fn_, fill=(200, 200, 200))
        frames.append(shadowed(im, 10, 110))
    return frames


# ---------- dark green diagram background ----------
def green_bg():
    im = Image.new("RGB", (W, H), GREEN_D)
    g = Image.radial_gradient("L").resize((W, H))  # 0 centre -> 255 edge
    light = Image.new("RGB", (W, H), GREEN_L)
    im = Image.composite(im, light, g)
    return im.convert("RGBA")


def heading(d, kicker, main, y=150 * S):
    if kicker:
        tracked(d, (W / 2, y - 30 * S), kicker.upper(), font(12 * S, "Bold"), GOLD, 3 * S, anchor_center=True)
    fm = font(34 * S, "ExtraBold"); tw = d.textlength(main, font=fm)
    d.text((W / 2 - tw / 2, y), main, font=fm, fill=WHITE)


def save_frames(frames, folder):
    os.makedirs(folder, exist_ok=True)
    for i, f in enumerate(frames):
        f.save(os.path.join(folder, f"{i:04d}.png"), compress_level=1)
