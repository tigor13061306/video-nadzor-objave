"""Test tri uvoda (29.11.2026): isti Reel o disku servera sa tri različita uvoda (A, B, C).
Grafovi, tabela problema i telefon su nacrtani kodom (originalan sadržaj, bez AI slika).
Glas: materijal/pf/glas/<folder>_1..6.wav (1 = uvod, 2-6 = scene). Scene se produže prema dužini glasa.
Poziv iz scenarij.py:  from proba_disk import napravi; napravi("A")
"""
import math, os, subprocess, sys, functools, random, wave, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD = os.path.join(ROOT, "alati", "fonts") + os.sep
BG = (14, 26, 43)
PANEL = (19, 36, 58)
CYAN = (34, 195, 230)
WHITE = (255, 255, 255)
MUTED = (150, 168, 190)
RED = (228, 89, 89)
ORANGE = (233, 118, 89)
YELLOW = (255, 200, 89)
GREEN = (89, 219, 143)


@functools.lru_cache(None)
def F(weight, size):
    return ImageFont.truetype(FD + f"Inter-{weight}.otf", size)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    x = clamp(x)
    return 3 * x * x - 2 * x * x * x


@functools.lru_cache(None)
def text_img(text, weight, size, color):
    f = F(weight, size)
    l, t, r, b = f.getbbox(text)
    im = Image.new("RGBA", (r - l + 8, b - t + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - l, 4 - t), text, font=f, fill=color + (255,))
    return im


def put(base, im, cx, cy, alpha=1.0, scale=1.0, anchor="c"):
    """Paste RGBA image with alpha and scale. anchor c = center, l = left-middle."""
    if alpha <= 0.01:
        return
    if abs(scale - 1) > 0.005:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if alpha < 0.999:
        a = im.getchannel("A").point(lambda v: int(v * alpha))
        im = im.copy()
        im.putalpha(a)
    x = int(cx - im.width / 2) if anchor == "c" else int(cx)
    y = int(cy - im.height / 2)
    base.alpha_composite(im, (max(0, x), max(0, y)) if x >= 0 and y >= 0 else (0, 0)) if (x >= 0 and y >= 0) else _paste_clip(base, im, x, y)


def _paste_clip(base, im, x, y):
    cx0, cy0 = max(0, -x), max(0, -y)
    crop = im.crop((cx0, cy0, im.width, im.height))
    base.alpha_composite(crop, (max(0, x), max(0, y)))


def rich_line(parts, size, weight="ExtraBold"):
    """parts: list of (text, color). Returns RGBA image of one line."""
    ims = [text_img(t, weight, size, c) for t, c in parts]
    sp = int(size * 0.0)
    w = sum(i.width for i in ims) - 8 * (len(ims) - 1)
    h = max(i.height for i in ims)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    x = 0
    f = F(weight, size)
    for (t, c), im in zip(parts, ims):
        # align by baseline: render each with same font metrics -> use font ascent offset
        l, tt, r, b = f.getbbox(t)
        out.alpha_composite(im, (x, max(0, tt - f.getbbox("H")[1])))
        x += im.width - 8
    return out


def slam(base, im, cx, cy, t0, t, dur=0.2):
    if t < t0:
        return
    p = (t - t0) / dur
    s = 1.0 + 0.28 * (1 - ease_out(p))
    put(base, im, cx, cy, alpha=clamp(p * 3), scale=s)


def rise(base, im, cx, cy, t0, t, dur=0.3, dist=40, anchor="c"):
    if t < t0:
        return
    p = ease_out((t - t0) / dur)
    put(base, im, cx, cy + dist * (1 - p), alpha=p, anchor=anchor)


# ---------- static backgrounds ----------
def make_bg(color=BG, grid=True):
    im = Image.new("RGBA", (W, H), color + (255,))
    if grid:
        d = ImageDraw.Draw(im)
        g = tuple(int(c * 0.88 + cc * 0.12) for c, cc in zip(color, (34, 60, 90)))
        for x in range(0, W, 60):
            d.line([(x, 0), (x, H)], fill=g, width=1)
        for y in range(0, H, 60):
            d.line([(0, y), (W, y)], fill=g, width=1)
    return im


BG_IMG = make_bg()
BG_DARK = make_bg((7, 13, 22), grid=False)


def brand_tag(base, alpha=1.0):
    lay = Image.new("RGBA", (420, 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 10, 70, 80), 14, fill=CYAN + (255,))
    pf = text_img("PF", "ExtraBold", 34, BG)
    lay.alpha_composite(pf, (35 - pf.width // 2, 45 - pf.height // 2))
    nm = text_img("Pametnija firma", "SemiBold", 34, WHITE)
    lay.alpha_composite(nm, (90, 45 - nm.height // 2))
    put(base, lay, 70, 150, alpha=alpha, anchor="l")


def caption(base, lines, t, starts, y=1440):
    """lines: list of parts-lists; starts: start time per line."""
    for i, (parts, t0) in enumerate(zip(lines, starts)):
        im = rich_line(parts, 66, "Bold")
        rise(base, im, W / 2, y + i * 92, t0, t, dur=0.28, dist=30)


def panel(base, box, alpha=1.0, border=CYAN, radius=28):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, radius, fill=PANEL + (int(245 * alpha),), outline=border + (int(110 * alpha),), width=3)
    base.alpha_composite(lay)


# ---------- graph helper ----------
def disk_series(n, start, end, seed=3):
    rnd = random.Random(seed)
    pts = []
    for i in range(n):
        x = i / (n - 1)
        v = start + (end - start) * (x ** 1.35) + rnd.uniform(-0.8, 0.8)
        pts.append(v)
    pts[-1] = end
    return pts


def draw_graph(base, box, values, prog, title, show_thresh=True, head_label=True, alpha=1.0):
    x0, y0, x1, y1 = box
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)

    def Y(v):
        return y1 - (v / 100.0) * (y1 - y0)

    for v in (0, 25, 50, 75, 100):
        d.line([(x0, Y(v)), (x1, Y(v))], fill=(60, 84, 112, 160), width=2)
        lab = text_img(f"{v}%", "Medium", 26, MUTED)
        lay.alpha_composite(lab, (x0 - lab.width - 14, int(Y(v) - lab.height / 2)))
    if show_thresh:
        for v, col, txt in ((80, YELLOW, "Upozorenje 80%"), (90, RED, "Kritično 90%")):
            yy = Y(v)
            for xs in range(x0, x1, 28):
                d.line([(xs, yy), (min(xs + 16, x1), yy)], fill=col + (230,), width=4)
            d.text((x0 + 8, yy - 8), txt, font=F("SemiBold", 26), fill=col + (255,), anchor="ld")
    n = len(values)
    k = max(2, int(1 + prog * (n - 1)))
    pts = [(x0 + (x1 - x0) * i / (n - 1), Y(values[i])) for i in range(k)]
    # partial last segment
    fexact = prog * (n - 1)
    if k < n and fexact > k - 1:
        fr = fexact - (k - 1)
        va = values[k - 1] + (values[k] - values[k - 1]) * fr
        pts.append((x0 + (x1 - x0) * fexact / (n - 1), Y(va)))
    poly = pts + [(pts[-1][0], y1), (pts[0][0], y1)]
    d.polygon(poly, fill=CYAN + (45,))
    d.line(pts, fill=CYAN + (255,), width=7, joint="curve")
    hx, hy = pts[-1]
    v_now = 100 * (y1 - hy) / (y1 - y0)
    col = GREEN if v_now < 80 else (YELLOW if v_now < 90 else RED)
    d.ellipse((hx - 16, hy - 16, hx + 16, hy + 16), fill=col + (255,))
    d.ellipse((hx - 28, hy - 28, hx + 28, hy + 28), outline=col + (140,), width=4)
    if alpha < 0.999:
        lay.putalpha(lay.getchannel("A").point(lambda a: int(a * alpha)))
    base.alpha_composite(lay)
    return v_now, col


# ======================= HOOKS =======================
def warn_triangle(size, color):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pad = size * 0.06
    d.polygon([(size / 2, pad), (size - pad, size - pad * 1.5), (pad, size - pad * 1.5)], fill=color + (255,))
    ex = text_img("!", "Black", int(size * 0.55), BG)
    im.alpha_composite(ex, (int(size / 2 - ex.width / 2), int(size * 0.58 - ex.height / 2)))
    return im


TRI = warn_triangle(300, RED)


def hook_A(t):
    base = BG_IMG.copy()
    pulse = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 2.0)
    red = Image.new("RGBA", (W, H), (120, 20, 30, int(70 + 60 * pulse)))
    base.alpha_composite(red)
    brand_tag(base)
    slam(base, TRI, W / 2, 560, 0.0, t, 0.18)
    s = 1 + 0.05 * pulse
    l1 = rich_line([("Vaš server staje", WHITE)], 104)
    l2 = rich_line([("za ", WHITE), ("3 dana.", (255, 120, 120))], 104)
    slam(base, l1, W / 2, 900, 0.0, t)
    slam(base, l2, W / 2, 1030, 0.12, t)
    l3 = rich_line([("Znate li to?", CYAN)], 96)
    slam(base, l3, W / 2, 1260, 1.3, t, 0.2)
    return base


def hook_B(t):
    base = BG_DARK.copy()
    brand_tag(base, 0.7)
    shake = 0
    if 1.9 <= t < 2.25:
        shake = int(14 * math.sin((t - 1.9) * 90) * (1 - (t - 1.9) / 0.35))
    clock = rich_line([("Petak, 17:02", WHITE)], 140, "Bold")
    slam(base, clock, W / 2, 640, 0.0, t, 0.18)
    l2 = rich_line([("Sistem ne radi.", (230, 230, 235))], 92)
    slam(base, l2, W / 2, 880, 0.85, t)
    if t >= 1.9:
        box = Image.new("RGBA", (760, 200), (0, 0, 0, 0))
        dd = ImageDraw.Draw(box)
        dd.rounded_rectangle((0, 0, 759, 199), 30, fill=RED + (255,))
        tx = text_img("Disk: 100%", "Black", 110, WHITE)
        box.alpha_composite(tx, (380 - tx.width // 2, 100 - tx.height // 2))
        slam(base, box, W / 2 + shake, 1180, 1.9, t, 0.16)
    if t >= 1.9:
        fl = clamp(1 - (t - 1.9) / 0.25)
        if fl > 0:
            base.alpha_composite(Image.new("RGBA", (W, H), (255, 60, 60, int(90 * fl))))
    return base


C_SERIES = [40 + 59 * ((i / 59) ** 2.6) + (random.Random(i).uniform(-1.2, 1.2) if i < 59 else 0) for i in range(60)]


def hook_C(t):
    base = BG_IMG.copy()
    brand_tag(base)
    panel(base, (60, 300, 1020, 1240))
    ttl = text_img("SRV-01 · Disk C:", "SemiBold", 40, WHITE)
    put(base, ttl, 110, 370, anchor="l")
    prog = ease_in_out(t / 1.4) if t < 1.4 else 1.0
    v, col = draw_graph(base, (170, 460, 960, 1160), C_SERIES, prog, "", show_thresh=True)
    num = text_img(f"{int(round(v))}%", "Black", 84, col)
    put(base, num, 980 - num.width, 372, anchor="l")
    if t >= 1.4:
        fl = clamp(1 - (t - 1.4) / 0.3)
        base.alpha_composite(Image.new("RGBA", (W, H), (228, 60, 60, int(110 * fl))))
    l1 = rich_line([("Ovaj graf je mogao", WHITE)], 90)
    l2 = rich_line([("spasiti ", WHITE), ("vikend.", CYAN)], 90)
    slam(base, l1, W / 2, 1420, 0.25, t)
    slam(base, l2, W / 2, 1530, 0.4, t)
    return base


# ======================= BODY =======================
S1, S2, S3, S4, S5 = 0.0, 3.4, 6.6, 10.0, 12.8
BODY_DUR = 15.6
D_SERIES = disk_series(70, 61, 92)


def body(t):
    base = BG_IMG.copy()
    brand_tag(base)
    if t < S2:
        lt = t - S1
        a = ease_out(lt / 0.25)
        panel(base, (60, 300, 1020, 1240), alpha=a)
        ttl = text_img("SRV-01 · Disk C: zadnjih 7 dana", "SemiBold", 38, WHITE)
        put(base, ttl, 110, 370, alpha=a, anchor="l")
        prog = ease_in_out((lt - 0.15) / 2.6)
        v, col = draw_graph(base, (170, 470, 960, 1120), D_SERIES, max(0.02, prog), "", alpha=a)
        num = text_img(f"{int(round(v))}%", "Black", 80, col)
        put(base, num, 980 - num.width, 372, alpha=a, anchor="l")
        days = ["pon", "uto", "sri", "čet", "pet", "sub", "ned"]
        dl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ddl = ImageDraw.Draw(dl)
        for i, dname in enumerate(days):
            ddl.text((170 + (960 - 170) * i / 6, 1150), dname, font=F("Medium", 26), fill=MUTED + (int(255 * a),), anchor="mt")
        base.alpha_composite(dl)
        caption(base, [[("Disk se puni ", WHITE), ("polako.", CYAN)], [("Niko to ne gleda.", WHITE)]], lt, [0.3, 1.5])
    elif t < S3:
        lt = t - S2
        panel(base, (60, 380, 1020, 1180))
        ttl = text_img("Problemi", "Bold", 46, WHITE)
        put(base, ttl, 110, 460, anchor="l")
        hl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        hd = ImageDraw.Draw(hl)
        for txt, x in (("Vrijeme", 100), ("Ozbiljnost", 280), ("Problem", 540)):
            hd.text((x, 560), txt, font=F("SemiBold", 28), fill=MUTED + (255,), anchor="lm")
        base.alpha_composite(hl)
        rows = [
            ("16:41", "VISOKO", ORANGE, "Disk C: iznad 90%", 0.15),
            ("16:41", "UPOZORENJE", YELLOW, "Pun za oko 3 dana", 0.55),
            ("16:30", "OK", GREEN, "Server radi", 0.95),
        ]
        for i, (tm, sev, col, prob, t0) in enumerate(rows):
            if lt < t0:
                continue
            p = ease_out((lt - t0) / 0.3)
            y = 650 + i * 160
            row = Image.new("RGBA", (920, 130), (0, 0, 0, 0))
            dd = ImageDraw.Draw(row)
            glow = 0
            if i == 0:
                glow = 0.5 + 0.5 * math.sin(lt * 2 * math.pi * 1.6)
            dd.rounded_rectangle((0, 0, 919, 129), 18, fill=(28, 48, 74, 255), outline=col + (int(120 + 135 * glow),), width=3)
            tmi = text_img(tm, "SemiBold", 34, WHITE)
            row.alpha_composite(tmi, (20, 65 - tmi.height // 2))
            sv = text_img(sev, "ExtraBold", 28, BG)
            bw = sv.width + 36
            dd.rounded_rectangle((200, 40, 200 + bw, 90), 12, fill=col + (255,))
            row.alpha_composite(sv, (200 + 18, 65 - sv.height // 2))
            pr = text_img(prob, "SemiBold", 34, WHITE)
            row.alpha_composite(pr, (460, 65 - pr.height // 2))
            put(base, row, 80 + 60 * (1 - p), y + 65, alpha=p, anchor="l")
        caption(base, [[("Sistem to ", WHITE), ("primijeti prvi.", CYAN)]], lt, [0.4])
    elif t < S4:
        lt = t - S3
        # phone
        pw, ph = 560, 1000
        px, py = (W - pw) // 2, 300
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle((px - 14, py - 14, px + pw + 14, py + ph + 14), 70, fill=(40, 52, 70, 255))
        d.rounded_rectangle((px, py, px + pw, py + ph), 58, fill=(9, 16, 28, 255))
        d.rounded_rectangle((px + pw / 2 - 70, py + 22, px + pw / 2 + 70, py + 52), 15, fill=(0, 0, 0, 255))
        base.alpha_composite(lay)
        clk = text_img("16:41", "Light", 130, WHITE)
        put(base, clk, W / 2, py + 220)
        dt = text_img("petak, 27. novembar", "Medium", 30, MUTED)
        put(base, dt, W / 2, py + 320)
        if lt >= 0.3:
            p = ease_out((lt - 0.3) / 0.35)
            card = Image.new("RGBA", (pw - 50, 230), (0, 0, 0, 0))
            dd = ImageDraw.Draw(card)
            dd.rounded_rectangle((0, 0, card.width - 1, 229), 30, fill=(36, 50, 70, 250))
            dd.rounded_rectangle((24, 26, 84, 86), 14, fill=CYAN + (255,))
            pf = text_img("PF", "ExtraBold", 26, BG)
            card.alpha_composite(pf, (54 - pf.width // 2, 56 - pf.height // 2))
            a1 = text_img("Upozorenje · SRV-01", "Bold", 30, WHITE)
            card.alpha_composite(a1, (104, 30))
            a2 = text_img("sada", "Medium", 24, MUTED)
            card.alpha_composite(a2, (card.width - a2.width - 24, 34))
            b1 = text_img("Disk C: 90%.", "SemiBold", 32, WHITE)
            b2 = text_img("Pun za oko 3 dana.", "SemiBold", 32, YELLOW)
            card.alpha_composite(b1, (104, 100))
            card.alpha_composite(b2, (104, 148))
            put(base, card, W / 2, py + 470 - 120 * (1 - p), alpha=p)
        caption(base, [[("Upozorenje stiže na telefon,", WHITE)], [("3 dana ", CYAN), ("prije kvara.", WHITE)]], lt, [0.5, 1.4])
    elif t < S5:
        lt = t - S4
        ttl = rich_line([("Šta pratimo", WHITE)], 84)
        rise(base, ttl, W / 2, 470, 0.0, lt)
        items = ["Diskove i servere", "Internet i mrežu", "Backup", "Programe i baze"]
        for i, it in enumerate(items):
            t0 = 0.3 + i * 0.38
            if lt < t0:
                continue
            p = ease_out((lt - t0) / 0.25)
            y = 660 + i * 150
            row = Image.new("RGBA", (820, 120), (0, 0, 0, 0))
            dd = ImageDraw.Draw(row)
            dd.rounded_rectangle((0, 0, 819, 119), 22, fill=PANEL + (255,), outline=CYAN + (90,), width=3)
            dd.ellipse((26, 26, 94, 94), fill=GREEN + (255,))
            dd.line([(44, 62), (56, 75), (78, 46)], fill=BG + (255,), width=9, joint="curve")
            tx = text_img(it, "Bold", 46, WHITE)
            row.alpha_composite(tx, (124, 60 - tx.height // 2))
            put(base, row, W / 2, y, alpha=p, scale=0.9 + 0.1 * p)
        caption(base, [[("Sve na ", WHITE), ("jednom mjestu.", CYAN)]], lt, [1.9])
    else:
        lt = t - S5
        a = ease_out(lt / 0.3)
        logo = Image.new("RGBA", (260, 260), (0, 0, 0, 0))
        dd = ImageDraw.Draw(logo)
        dd.rounded_rectangle((0, 0, 259, 259), 50, fill=CYAN + (255,))
        pf = text_img("PF", "Black", 120, BG)
        logo.alpha_composite(pf, (130 - pf.width // 2, 118 - pf.height // 2))
        dd.rectangle((70, 196, 190, 208), fill=BG + (255,))
        put(base, logo, W / 2, 600, alpha=a, scale=0.85 + 0.15 * a)
        q = rich_line([("Želite ovo u svojoj firmi?", WHITE)], 68, "Bold")
        rise(base, q, W / 2, 860, 0.2, lt)
        cta_box = Image.new("RGBA", (860, 170), (0, 0, 0, 0))
        dd = ImageDraw.Draw(cta_box)
        dd.rounded_rectangle((0, 0, 859, 169), 85, fill=CYAN + (255,))
        tx = text_img("Pišite nam u poruke.", "ExtraBold", 66, BG)
        cta_box.alpha_composite(tx, (430 - tx.width // 2, 85 - tx.height // 2))
        slam(base, cta_box, W / 2, 1060, 0.7, lt, 0.2)
        nm = text_img("Pametnija firma · nadzor sistema i automatizacija", "Medium", 32, MUTED)
        rise(base, nm, W / 2, 1260, 1.0, lt)
    return base




# ---------------- zvuk ----------------

SR = 44100
rng = np.random.default_rng(7)


def t_arr(d):
    return np.arange(int(SR * d)) / SR


def add(buf, sig, t0, gain=1.0):
    i = int(t0 * SR)
    j = min(len(buf), i + len(sig))
    if i < len(buf):
        buf[i:j] += sig[: j - i] * gain


def lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    acc = 0.0
    for k in range(len(x)):
        acc = (1 - a) * x[k] + a * acc
        y[k] = acc
    return y


def note(n):  # midi -> hz
    return 440 * 2 ** ((n - 69) / 12)


# ---------------- music ----------------
BPM = 112
BEAT = 60 / BPM
BAR = 4 * BEAT
CHORDS = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]  # Am F C G


def kick():
    t = t_arr(0.35)
    f = 45 + 80 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 9)


def hat():
    t = t_arr(0.05)
    n = rng.standard_normal(len(t))
    n = n - lowpass(n, 6000)
    return n * np.exp(-t * 90) * 0.5


def pluck(freq, d=0.3):
    t = t_arr(d)
    s = sum(np.sin(2 * np.pi * freq * h * t) / h for h in (1, 2, 3))
    return s * np.exp(-t * 11)


def pad_tone(freqs, d):
    t = t_arr(d)
    env = np.minimum(1, t / 0.25) * np.minimum(1, (d - t) / 0.25)
    s = np.zeros_like(t)
    for f in freqs:
        for det in (-0.6, 0.6):
            s += np.sin(2 * np.pi * (f + det) * t)
    return s * env / (len(freqs) * 2)


def bass(freq, d):
    t = t_arr(d)
    s = sum(np.sin(2 * np.pi * freq * h * t) / h for h in (1, 2, 3, 4))
    return s * np.exp(-t * 6) * np.minimum(1, t / 0.005)


def music(DUR):
    N = int(SR * DUR)
    m = np.zeros(N)
    nb = int(DUR / BEAT) + 1
    K, Hh = kick(), hat()
    for b in range(nb):
        t0 = b * BEAT
        add(m, K, t0, 0.55)
        add(m, Hh, t0 + BEAT / 2, 0.22)
    nbar = int(DUR / BAR) + 1
    for i in range(nbar):
        ch = CHORDS[i % 4]
        add(m, pad_tone([note(n) for n in ch], BAR), i * BAR, 0.16)
        for e in range(8):
            add(m, bass(note(ch[0] - 24), BEAT / 2), i * BAR + e * BEAT / 2, 0.22)
            arp = ch[e % 3] + 12
            add(m, pluck(note(arp)), i * BAR + e * BEAT / 2, 0.06)
    return m


# ---------------- sfx ----------------
def hit():
    t = t_arr(0.7)
    s = np.sin(2 * np.pi * (55 + 40 * np.exp(-t * 20)) * t) * np.exp(-t * 6)
    n = rng.standard_normal(len(t)) * np.exp(-t * 40) * 0.4
    return s + n


def alarm_beep(f):
    t = t_arr(0.16)
    s = np.sign(np.sin(2 * np.pi * f * t)) * 0.35 + np.sin(2 * np.pi * f * t) * 0.4
    return s * np.minimum(1, t / 0.005) * np.minimum(1, (0.16 - t) / 0.02)


def whoosh(d=0.4):
    t = t_arr(d)
    n = rng.standard_normal(len(t))
    n = lowpass(n, 2500) - lowpass(n, 300)
    env = np.sin(np.pi * t / d) ** 2
    return n * env * 1.6


def ping():
    t = t_arr(0.6)
    s = (np.sin(2 * np.pi * 1318 * t) + 0.5 * np.sin(2 * np.pi * 1976 * t)) * np.exp(-t * 7)
    return s * 0.5


def tick():
    t = t_arr(0.05)
    return np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 80) * 0.6


def riser(d):
    t = t_arr(d)
    f = 180 + 1100 * (t / d) ** 2
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3
    n = rng.standard_normal(len(t))
    n = n - lowpass(n, 1500)
    return (s + n * 0.25) * (t / d) ** 1.5




PLAN_BODY = [3.4, 3.2, 3.4, 2.8, 2.8]


def wav_mono44(path):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"])
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def zvuk(version, total, B, starts, voices, out):
    N = int(SR * total)
    m = music(total)[:N]
    sfx = np.zeros(N)
    vo = np.zeros(N)
    if version == "A":
        add(sfx, hit(), 0.0, 0.9)
        for k, tt in enumerate((0.05, 0.6, 1.15, 1.9, 2.45)):
            add(sfx, alarm_beep(880 if k % 2 == 0 else 660), tt, 0.22)
        add(sfx, hit(), 1.3, 0.8)
    elif version == "B":
        duck = np.ones(N); duck[:int(1.9 * SR)] = 0.35; m = m * duck
        add(sfx, hit(), 0.0, 1.0); add(sfx, hit(), 0.85, 0.7); add(sfx, hit(), 1.9, 1.0)
        add(sfx, alarm_beep(880), 1.92, 0.25); add(sfx, alarm_beep(660), 2.12, 0.25)
    else:
        add(sfx, riser(1.4), 0.0, 0.7); add(sfx, hit(), 1.4, 1.0)
        for k, tt in enumerate((1.42, 1.62, 1.82)):
            add(sfx, alarm_beep(880 if k % 2 == 0 else 660), tt, 0.25)
    for s in starts:
        add(sfx, whoosh(), B + s - 0.2, 0.45)
    for k in (0.15, 0.55, 0.95):
        add(sfx, tick(), B + starts[1] + k, 0.7)
    add(sfx, ping(), B + starts[2] + 0.3, 0.8)
    for i in range(4):
        add(sfx, tick(), B + starts[3] + 0.3 + i * 0.38, 0.8)
    add(sfx, hit(), B + starts[4] + 0.7, 0.6)
    for t0, p in voices:
        add(vo, wav_mono44(p), t0, 1.0)
    # music ducks under voice
    env = (np.abs(vo) > 0.01).astype(float)
    k = int(0.25 * SR)
    env = np.convolve(env, np.ones(k) / k, mode="same")
    env = np.clip(env * 3, 0, 1)
    gain = 1.0 - 0.6 * env
    vpk = np.max(np.abs(vo)) if np.any(vo) else 1.0
    mix = m * 0.8 * gain + sfx * 0.75 * (1 - 0.4 * env) + vo / vpk * 0.95
    fo = int(1.0 * SR)
    mix[-fo:] *= np.linspace(1, 0, fo)
    mix = np.tanh(mix * 1.05)
    mix = mix / np.max(np.abs(mix)) * 0.89
    data = (np.stack([mix, mix], axis=1) * 32767).astype(np.int16)
    with wave.open(out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())


def render_seg(fn, dur, out):
    n = int(round(dur * FPS))
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                          "-pix_fmt", "yuv420p", "-r", str(FPS), out], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(fn(i / FPS).convert("RGB").tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("ffmpeg render " + out)


def wav_len(p):
    with wave.open(p) as w:
        return w.getnframes() / w.getframerate()


def napravi(version, folder=None):
    global S1, S2, S3, S4, S5, BODY_DUR
    folder = folder or os.getcwd()
    ime = os.path.basename(os.path.abspath(folder))
    glas = [os.path.join(ROOT, "materijal", "pf", "glas", "%s_%d.wav" % (ime, i)) for i in range(1, 7)]
    ima = [os.path.exists(g) for g in glas]
    L = [wav_len(g) if e else 0.0 for g, e in zip(glas, ima)]
    hook_dur = max(3.0, L[0] + 0.05 + 0.4)
    durs = [max(p, l + 0.25 + 0.45) for p, l in zip(PLAN_BODY, L[1:])]
    starts = [sum(durs[:i]) for i in range(5)]
    S1, S2, S3, S4, S5 = starts
    BODY_DUR = sum(durs)
    total = hook_dur + BODY_DUR
    hook = {"A": hook_A, "B": hook_B, "C": hook_C}[version]
    tmp = os.path.join(folder, "_tmp")
    os.makedirs(tmp, exist_ok=True)
    render_seg(hook, hook_dur, os.path.join(tmp, "h.mp4"))
    render_seg(body, BODY_DUR, os.path.join(tmp, "b.mp4"))
    with open(os.path.join(tmp, "l.txt"), "w") as f:
        f.write("file 'h.mp4'\nfile 'b.mp4'\n")
    voices = []
    if ima[0]:
        voices.append((0.05, glas[0]))
    for i in range(5):
        if ima[i + 1]:
            voices.append((hook_dur + starts[i] + 0.25, glas[i + 1]))
    zvuk(version, total, hook_dur, starts, voices, os.path.join(tmp, "a.wav"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "l.txt"),
                    "-i", os.path.join(tmp, "a.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-shortest", "-movflags", "+faststart", os.path.join(tmp, "v.mp4")], check=True)
    os.replace(os.path.join(tmp, "v.mp4"), os.path.join(folder, "video.mp4"))
    shutil.rmtree(tmp, ignore_errors=True)
    print("video.mp4: %.1f s, glas %d/6" % (total, sum(ima)))
