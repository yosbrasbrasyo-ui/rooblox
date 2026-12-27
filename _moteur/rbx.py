# rbx.py — moteur graphique « Redpoull × Roblox »
# Images PIL + numpy, envoyées à ffmpeg. Tout est dessiné ici : aucune image externe à part le pack Redpoull.
import math, os, random, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30
HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, 'fonts')

# ---------- palette ----------
OUT = (14, 20, 42)          # contour bleu nuit (style Roblox)
GREEN = (44, 250, 62)       # vert Redpoull
GREEN_D = (14, 150, 40)
GOLD = (255, 210, 50)
GOLD_D = (232, 140, 10)
RED = (255, 66, 66)
RED_D = (190, 22, 34)
WHITE = (255, 255, 255)
SKY_T = (36, 118, 255)
SKY_B = (160, 220, 255)
GRASS = (88, 190, 70)
SKIN = (255, 204, 51)       # jaune « noob » classique
DIRT = (150, 96, 56)

def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def prog(t, t0, d): return clamp((t - t0) / d) if d > 0 else (1.0 if t >= t0 else 0.0)
def e_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def e_inout(x): x = clamp(x); return x * x * (3 - 2 * x)
def e_back(x, s=1.9):
    x = clamp(x) - 1
    return x * x * ((s + 1) * x + s) + 1
def lerp(a, b, x): return a + (b - a) * x
def shade(c, f): return tuple(int(clamp(v * f, 0, 255)) for v in c[:3])
def mix(c1, c2, x): return tuple(int(lerp(a, b, x)) for a, b in zip(c1[:3], c2[:3]))

# ---------- polices ----------
_FONT_FILES = {'lucky': 'LuckiestGuy.ttf', 'fred': 'Fredoka.ttf', 'lilita': 'LilitaOne.ttf', 'mont': 'Montserrat.ttf'}

@functools.lru_cache(None)
def font(name, size, wght=None):
    f = ImageFont.truetype(os.path.join(FD, _FONT_FILES[name]), int(size))
    if wght is not None:
        try:
            if name == 'fred': f.set_variation_by_axes([wght, 100])
            else: f.set_variation_by_axes([wght])
        except Exception:
            pass
    return f

def vgrad(w, h, c0, c1, y0=0, y1=None):
    y1 = h if y1 is None else y1
    a = np.clip((np.arange(h) - y0) / max(1, (y1 - y0)), 0, 1)[:, None]
    arr = np.empty((h, w, 4), np.uint8)
    for i in range(3):
        arr[..., i] = (c0[i] * (1 - a) + c1[i] * a).astype(np.uint8)
    arr[..., 3] = 255
    return Image.fromarray(arr, 'RGBA')

# ---------- texte ----------
@functools.lru_cache(maxsize=512)
def rich(segs, fname='lucky', size=64, stroke=OUT, sw=None, wght=None, shadow=True, grad=None, extrude=0, extrude_col=None):
    """segs : tuple de (texte, couleur). Renvoie un sprite RGBA bien rogné."""
    f = font(fname, size, wght)
    sw = max(2, int(size * 0.075)) if sw is None else sw
    asc, desc = f.getmetrics()
    full = ''.join(s for s, _ in segs)
    tw = int(f.getlength(full)) + 2 * sw
    pad = 16 + int(size * 0.1)
    w = tw + 2 * pad
    h = asc + desc + 2 * sw + 2 * pad + extrude
    base = pad + sw + asc
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    if shadow:
        sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        ds = ImageDraw.Draw(sh)
        x = pad + sw
        for s, c in segs:
            ds.text((x, base + int(size * 0.07) + extrude), s, font=f, anchor='ls', fill=(0, 0, 0, 140), stroke_width=sw, stroke_fill=(0, 0, 0, 140))
            x += f.getlength(s)
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(max(1, size * 0.045))))
    d = ImageDraw.Draw(im)
    for k in range(extrude, 0, -1):
        x = pad + sw
        for s, c in segs:
            d.text((x, base + k), s, font=f, anchor='ls', fill=extrude_col or shade(c, 0.55), stroke_width=sw, stroke_fill=stroke)
            x += f.getlength(s)
    x = pad + sw
    for s, c in segs:
        d.text((x, base), s, font=f, anchor='ls', fill=c, stroke_width=sw, stroke_fill=stroke)
        x += f.getlength(s)
    if grad is not None:
        m = Image.new('L', (w, h), 0)
        ImageDraw.Draw(m).text((pad + sw, base), full, font=f, anchor='ls', fill=255)
        bb = m.getbbox() or (0, 0, w, h)
        g = vgrad(w, h, grad[0], grad[1], bb[1], bb[3])
        im.paste(g, (0, 0), m)
        # reflet brillant en haut des lettres
        hl = Image.new('L', (w, h), 0)
        ImageDraw.Draw(hl).rectangle((0, bb[1], w, bb[1] + (bb[3] - bb[1]) * 0.38), fill=70)
        hl = Image.fromarray(np.minimum(np.array(hl), np.array(m)))
        im.paste(Image.new('RGBA', (w, h), (255, 255, 255, 255)), (0, 0), hl)
    bb = im.getbbox()
    return im.crop(bb) if bb else im

def txt(s, color=WHITE, fname='lucky', size=64, **kw):
    return rich(((s, color),), fname, size, **kw)

# ---------- panneaux façon interface de jeu ----------
@functools.lru_cache(maxsize=128)
def panel(w, h, top=(255, 255, 255), bot=(222, 232, 248), r=26, ow=6, lip=12, lipc=None, outline=OUT, shine=True):
    S = 2
    W2, H2, L2 = w * S, h * S, lip * S
    im = Image.new('RGBA', (W2, H2 + L2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lipc = lipc or shade(bot, 0.62)
    d.rounded_rectangle((0, L2, W2 - 1, H2 + L2 - 1), r * S, fill=lipc + (255,), outline=outline, width=ow * S)
    g = vgrad(W2, H2, top, bot)
    m = Image.new('L', (W2, H2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, W2 - 1, H2 - 1), r * S, fill=255)
    im.paste(g, (0, 0), m)
    if shine:
        sh = Image.new('RGBA', (W2, H2 + L2), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((ow * S + 8, ow * S + 8, W2 - ow * S - 9, int(H2 * 0.42)), max(2, (r - 6) * S), fill=(255, 255, 255, 46))
        im.alpha_composite(sh)
    d.rounded_rectangle((0, 0, W2 - 1, H2 - 1), r * S, outline=outline, width=ow * S)
    return im.resize((w, h + lip), Image.LANCZOS)

@functools.lru_cache(maxsize=64)
def glass(w, h, r=24, alpha=215, edge=(255, 255, 255, 50)):
    """Panneau sombre translucide (interface Roblox moderne)."""
    S = 2
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), r * S, fill=(16, 20, 34, alpha), outline=edge, width=3 * S)
    return im.resize((w, h), Image.LANCZOS)

@functools.lru_cache(maxsize=64)
def pill(label, dot=GREEN, size=26):
    """Étiquette en haut à gauche, comme « • PHOTO RÉELLE » dans la base."""
    f = font('fred', size, 650)
    tw = int(f.getlength(label))
    w, h = tw + 64, int(size * 1.9)
    im = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), h, fill=(14, 18, 30, 225), outline=(255, 255, 255, 60), width=3)
    d.ellipse((34, h - 11, 56, h + 11), fill=dot)
    im = im.resize((w, h), Image.LANCZOS)
    ImageDraw.Draw(im).text((40, h // 2 + 1), label, font=f, anchor='lm', fill=WHITE)
    return im

# ---------- moteur isométrique (blocs à picots) ----------
C30 = math.cos(math.radians(30))

class Iso:
    def __init__(self, k, ox, oy):
        self.k, self.ox, self.oy = k, ox, oy
    def P(self, x, y, z):
        return (self.ox + (x - y) * C30 * self.k, self.oy + (x + y) * 0.5 * self.k - z * self.k)

def draw_cuboid(d, iso, x, y, z, w, dp, h, col, studs=True, ow=3, outline=OUT, top_col=None):
    P = iso.P
    top = [P(x, y, z + h), P(x + w, y, z + h), P(x + w, y + dp, z + h), P(x, y + dp, z + h)]
    right = [P(x + w, y, z), P(x + w, y + dp, z), P(x + w, y + dp, z + h), P(x + w, y, z + h)]
    left = [P(x, y + dp, z), P(x + w, y + dp, z), P(x + w, y + dp, z + h), P(x, y + dp, z + h)]
    d.polygon(left, fill=shade(col, 0.86), outline=outline, width=ow)
    d.polygon(right, fill=shade(col, 0.68), outline=outline, width=ow)
    d.polygon(top, fill=top_col or shade(col, 1.12), outline=outline, width=ow)
    if studs and w >= 0.99 and dp >= 0.99:
        k = iso.k
        a, b, hz = 0.29 * 1.2247 * k, 0.29 * 0.7071 * k, 0.16 * k
        for i in range(int(round(w))):
            for j in range(int(round(dp))):
                cx, cy = P(x + i + 0.5, y + j + 0.5, z + h)
                d.ellipse((cx - a, cy - b, cx + a, cy + b), fill=shade(col, 0.8))
                d.rectangle((cx - a, cy - hz, cx + a, cy), fill=shade(col, 0.8))
                d.ellipse((cx - a, cy - hz - b, cx + a, cy - hz + b), fill=shade(col, 1.25), outline=shade(col, 0.75), width=max(1, ow // 2))

def avatar_parts(x, y, z, skin=SKIN, shirt=(30, 110, 230), pants=(70, 170, 60), s=1.0):
    """Personnage en blocs (R6). Le visage est tourné vers l'avant gauche de l'écran."""
    return [
        (x - 1 * s, y, z + 2 * s, 1 * s, 1 * s, 2 * s, skin, 'arm'),
        (x, y, z, 1 * s, 1 * s, 2 * s, pants, 'leg'),
        (x + 1 * s, y, z, 1 * s, 1 * s, 2 * s, pants, 'leg'),
        (x, y, z + 2 * s, 2 * s, 1 * s, 2 * s, shirt, 'torso'),
        (x + 2 * s, y, z + 2 * s, 1 * s, 1 * s, 2 * s, skin, 'arm'),
        (x + 0.4 * s, y - 0.1 * s, z + 4 * s, 1.2 * s, 1.2 * s, 1.15 * s, skin, 'head'),
    ]

def draw_face(d, iso, hx, hy, hz, hw, hd, hh, mood='smile'):
    P = iso.P
    yf = hy + hd
    k = iso.k
    for u in (0.32, 0.68):
        cx, cy = P(hx + u * hw, yf, hz + 0.6 * hh)
        d.ellipse((cx - 0.07 * k, cy - 0.12 * k, cx + 0.07 * k, cy + 0.12 * k), fill=OUT)
    pts = []
    for i in range(9):
        u = 0.3 + 0.4 * i / 8
        bend = math.sin(math.pi * (u - 0.3) / 0.4)
        dz = -0.09 * hh * bend if mood == 'smile' else (0.07 * hh * bend if mood == 'sad' else 0)
        pts.append(P(hx + u * hw, yf, hz + 0.32 * hh + dz))
    d.line(pts, fill=OUT, width=max(2, int(0.06 * k)), joint='curve')

def render_iso(parts, k, size, origin, ss=2, ow=3, faces=None):
    """parts : liste de (x,y,z,w,d,h,couleur,tag[,studs]). Renvoie une image RGBA."""
    w, h = size
    im = Image.new('RGBA', (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    iso = Iso(k * ss, origin[0] * ss, origin[1] * ss)
    order = sorted(parts, key=lambda p: (p[0] + p[1], p[2]))
    heads = []
    for p in order:
        x, y, z, pw, pd, ph, col, tag = p[:8]
        studs = p[8] if len(p) > 8 else (tag not in ('arm', 'leg', 'torso', 'head', 'flat'))
        draw_cuboid(d, iso, x, y, z, pw, pd, ph, col, studs=studs, ow=ow * ss)
        if tag == 'head':
            draw_face(d, iso, x, y, z, pw, pd, ph, mood=(faces or {}).get((x, y), 'smile'))
            heads.append(iso.P(x + pw / 2, y + pd / 2, z + ph))
    im = im.resize((w, h), Image.LANCZOS)
    return im, [(hx / ss, hy / ss) for hx, hy in heads]

# ---------- objets ----------
@functools.lru_cache(maxsize=32)
def coin(size=120, label='R$'):
    S = 3
    s = size * S
    im = Image.new('RGBA', (s, int(s * 1.12)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy, r = s / 2, s / 2, s * 0.46
    hexp = lambda r, oy=0: [(cx + r * math.cos(math.radians(60 * i + 30)), cy + oy + r * math.sin(math.radians(60 * i + 30))) for i in range(6)]
    d.polygon(hexp(r, s * 0.08), fill=GOLD_D, outline=OUT, width=5 * S)
    g = vgrad(s, int(s * 1.12), (255, 236, 120), (240, 160, 20))
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(hexp(r), fill=255)
    im.paste(g, (0, 0), m)
    d.polygon(hexp(r), outline=OUT, width=5 * S)
    d.polygon(hexp(r * 0.72), outline=(200, 120, 0), width=4 * S)
    f = font('lucky', int(s * 0.36))
    d.text((cx, cy + s * 0.02), label, font=f, anchor='mm', fill=WHITE, stroke_width=4 * S, stroke_fill=(150, 80, 0))
    return im.resize((size, int(size * 1.12)), Image.LANCZOS)

@functools.lru_cache(maxsize=8)
def bill(w=560, label='10 $'):
    S = 2
    h = int(w * 0.46)
    im = Image.new('RGBA', ((w + 20) * S, (h + 28) * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 14 * S, w * S, (h + 14) * S), 26 * S, fill=(30, 120, 60), outline=OUT, width=6 * S)
    g = vgrad(w * S, h * S, (150, 235, 140), (60, 170, 90))
    m = Image.new('L', (w * S, h * S), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * S - 1, h * S - 1), 26 * S, fill=255)
    im.paste(g, (0, 0), m)
    for i in range(-h, w, 26):
        d.line([((i) * S, 0), ((i + h) * S, h * S)], fill=(255, 255, 255, 28), width=3 * S)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), 26 * S, outline=OUT, width=6 * S)
    d.rounded_rectangle((22 * S, 22 * S, (w - 22) * S, (h - 22) * S), 18 * S, outline=(255, 255, 255, 150), width=3 * S)
    # médaillon : tête en blocs
    cx, cy, r = int(w * 0.3) * S, int(h * 0.5) * S, int(h * 0.3) * S
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(210, 245, 200), outline=OUT, width=5 * S)
    hs = r * 0.95
    d.rounded_rectangle((cx - hs / 2, cy - hs / 2, cx + hs / 2, cy + hs / 2), 10 * S, fill=SKIN, outline=OUT, width=4 * S)
    for ex in (-0.18, 0.18):
        d.ellipse((cx + ex * hs - 5 * S, cy - 0.1 * hs - 9 * S, cx + ex * hs + 5 * S, cy - 0.1 * hs + 9 * S), fill=OUT)
    d.arc((cx - 0.22 * hs, cy - 0.05 * hs, cx + 0.22 * hs, cy + 0.28 * hs), 20, 160, fill=OUT, width=4 * S)
    f = font('lucky', int(h * 0.42) * S)
    d.text((int(w * 0.69) * S, int(h * 0.55) * S), label, font=f, anchor='mm', fill=WHITE, stroke_width=6 * S, stroke_fill=(20, 90, 40))
    return im.resize((w + 20, h + 28), Image.LANCZOS)

def check_icon(size=60, ok=True):
    S = 3
    s = size * S
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = GREEN if ok else RED
    d.ellipse((2, 2, s - 3, s - 3), fill=shade(c, 0.9), outline=OUT, width=4 * S)
    if ok:
        d.line([(s * 0.27, s * 0.52), (s * 0.44, s * 0.68), (s * 0.74, s * 0.34)], fill=WHITE, width=int(s * 0.12), joint='curve')
    else:
        d.line([(s * 0.32, s * 0.32), (s * 0.68, s * 0.68)], fill=WHITE, width=int(s * 0.12))
        d.line([(s * 0.68, s * 0.32), (s * 0.32, s * 0.68)], fill=WHITE, width=int(s * 0.12))
    return im.resize((size, size), Image.LANCZOS)

def arrow(w=160, h=90, col=WHITE):
    S = 3
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(0, h * 0.32), (w * 0.6, h * 0.32), (w * 0.6, 0), (w, h * 0.5), (w * 0.6, h), (w * 0.6, h * 0.68), (0, h * 0.68)]
    pts = [(x * S * 0.94 + 6, y * S * 0.9 + 6) for x, y in pts]
    d.polygon(pts, fill=col, outline=OUT, width=5 * S)
    return im.resize((w, h), Image.LANCZOS)

def cursor(size=70):
    S = 3
    s = size * S
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(0.1, 0.05), (0.1, 0.85), (0.3, 0.66), (0.45, 0.98), (0.58, 0.92), (0.44, 0.61), (0.72, 0.61)]
    d.polygon([(x * s, y * s) for x, y in pts], fill=WHITE, outline=OUT, width=4 * S)
    return im.resize((size, size), Image.LANCZOS)

# ---------- composition ----------
def paste(canvas, sprite, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
    """Colle un sprite centré en (cx,cy), avec échelle, transparence et rotation."""
    if sprite is None or alpha <= 0.003 or scale <= 0.01:
        return
    sp = sprite
    if abs(scale - 1) > 0.004:
        sp = sp.resize((max(1, int(sp.width * scale)), max(1, int(sp.height * scale))), Image.BILINEAR)
    if abs(rot) > 0.05:
        sp = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 0.997:
        a = sp.getchannel('A').point(lambda v: int(v * alpha))
        sp = sp.copy(); sp.putalpha(a)
    x, y = int(cx - sp.width / 2), int(cy - sp.height / 2)
    canvas.alpha_composite(sp, (x, y)) if (x >= 0 and y >= 0 and x + sp.width <= canvas.width and y + sp.height <= canvas.height) else _paste_clip(canvas, sp, x, y)

def _paste_clip(canvas, sp, x, y):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(canvas.width, x + sp.width), min(canvas.height, y + sp.height)
    if x1 <= x0 or y1 <= y0: return
    canvas.alpha_composite(sp.crop((x0 - x, y0 - y, x1 - x, y1 - y)), (x0, y0))

def pop(t, t0, d=0.32):
    """Apparition « pop » : grossit au-delà de 100 % puis se pose."""
    p = prog(t, t0, d)
    return (e_back(p) if p > 0 else 0.0), min(1.0, p * 3)

# ---------- décors ----------
def _cloud(w, seed):
    rnd = random.Random(seed)
    S = 2
    h = int(w * 0.42)
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    blocks = []
    for i in range(6):
        bw = rnd.uniform(0.25, 0.45) * w; bh = rnd.uniform(0.35, 0.6) * h
        bx = rnd.uniform(0, w - bw); by = h - bh - rnd.uniform(0, h * 0.25)
        blocks.append((bx, by, bw, bh))
    for bx, by, bw, bh in blocks:
        d.rounded_rectangle((bx * S, (by + 10) * S, (bx + bw) * S, (by + bh) * S), 14 * S, fill=(205, 222, 245, 255))
    for bx, by, bw, bh in blocks:
        d.rounded_rectangle((bx * S, by * S, (bx + bw) * S, (by + bh - 10) * S), 14 * S, fill=(255, 255, 255, 255))
    im = im.resize((w, h), Image.LANCZOS)
    a = im.getchannel('A').point(lambda v: int(v * 0.92)); im.putalpha(a)
    return im

@functools.lru_cache(maxsize=2)
def background(mode='day'):
    """Décor de fond : ciel + grand sol quadrillé à picots (baseplate) + îles flottantes au loin."""
    BW, BH = 2100, 1180
    if mode == 'day':
        sky = vgrad(BW, BH, SKY_T, SKY_B, 0, 700)
        gtop, gbot, line = (120, 205, 95), (60, 150, 55), (40, 110, 40)
    else:
        sky = vgrad(BW, BH, (6, 8, 26), (44, 30, 92), 0, 720)
        gtop, gbot, line = (40, 50, 80), (18, 22, 40), (70, 80, 120)
    im = sky.copy()
    d = ImageDraw.Draw(im)
    hy = 700
    if mode == 'night':
        rnd = random.Random(3)
        for _ in range(260):
            x, y = rnd.uniform(0, BW), rnd.uniform(0, hy - 40)
            r = rnd.choice([1, 1, 1.5, 2])
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, rnd.randint(90, 230)))
    # silhouettes de mondes au loin
    far = Image.new('RGBA', (BW, BH), (0, 0, 0, 0))
    isl = []
    rnd = random.Random(7)
    for i in range(9):
        x0 = 60 + i * 235 + rnd.uniform(-40, 40)
        parts = []
        hgt = rnd.choice([2, 3, 4, 6, 8])
        parts.append((0, 0, 0, 3, 3, 1, (150, 190, 230) if mode == 'day' else (60, 60, 110), 'flat', False))
        for j in range(rnd.randint(1, 3)):
            parts.append((rnd.randint(0, 2), rnd.randint(0, 2), 1, 1, 1, rnd.randint(1, hgt), (170, 205, 240) if mode == 'day' else (75, 70, 130), 'flat', False))
        sp, _ = render_iso(parts, 22, (260, 300), (130, 200), ss=1, ow=0)
        far.alpha_composite(sp, (int(x0), hy - 250 + rnd.randint(-10, 20)))
    far = far.filter(ImageFilter.GaussianBlur(1.6))
    a = far.getchannel('A').point(lambda v: int(v * 0.75)); far.putalpha(a)
    im.alpha_composite(far)
    # sol en perspective
    g = vgrad(BW, BH - hy, gtop, gbot)
    im.paste(g, (0, hy))
    d = ImageDraw.Draw(im)
    vx = BW / 2
    for i in range(-40, 41):
        xb = vx + i * 150
        d.line([(vx + i * 6, hy), (xb, BH)], fill=line, width=2)
    zs = [1.0 / (0.02 + 0.06 * n) for n in range(1, 40)]
    for n in range(1, 60):
        y = hy + (BH - hy) * (n / 60) ** 2.2
        d.line([(0, y), (BW, y)], fill=line, width=2 if y > hy + 40 else 1)
    # brume à l'horizon
    haze = Image.new('RGBA', (BW, BH), (0, 0, 0, 0))
    hd = ImageDraw.Draw(haze)
    hc = (220, 240, 255) if mode == 'day' else (90, 70, 150)
    for k in range(60):
        hd.line([(0, hy - 30 + k), (BW, hy - 30 + k)], fill=hc + (int(150 * (1 - abs(k - 30) / 30)),))
    im.alpha_composite(haze.filter(ImageFilter.GaussianBlur(8)))
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    # vignette légère
    yy, xx = np.mgrid[0:BH, 0:BW]
    v = 1 - 0.35 * (((xx - BW / 2) / (BW / 2)) ** 2 + ((yy - BH / 2) / (BH / 2)) ** 2) / 2
    arr = np.array(im).astype(np.float32)
    arr[..., :3] *= v[..., None]
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8), 'RGBA')

_CLOUDS = None
def clouds():
    global _CLOUDS
    if _CLOUDS is None:
        _CLOUDS = [(_cloud(w, s), y, sp, x0) for (w, s, y, sp, x0) in [(420, 1, 90, 14, 200), (300, 2, 230, 9, 1100), (520, 3, 40, 18, 1500), (260, 4, 330, 7, 600), (360, 5, 160, 11, 2300)]]
    return _CLOUDS

def bg_frame(t, mode='day', drift=1.0):
    bg = background(mode)
    ox = int(60 + 40 * math.sin(t * 0.05) * drift)
    oy = int(40 + 20 * math.sin(t * 0.07 + 1) * drift)
    fr = bg.crop((ox, oy, ox + W, oy + H)).copy()
    if mode == 'day':
        for cl, y, sp, x0 in clouds():
            x = (x0 - t * sp) % (W + cl.width + 200) - cl.width
            fr.alpha_composite(cl, (int(x), y))
    return fr

# ---------- transition en blocs ----------
@functools.lru_cache(maxsize=4)
def tile(size=120, col=GREEN):
    parts = [(0, 0, 0, 1, 1, 0.35, col, 'tile', True)]
    sp, _ = render_iso(parts, size * 0.62, (size, size), (size / 2, size * 0.36), ss=2, ow=2)
    sq = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(sq)
    d.rounded_rectangle((2, 2, size - 3, size - 3), 14, fill=col, outline=OUT, width=5)
    d.rounded_rectangle((10, 10, size - 11, size * 0.45), 10, fill=(255, 255, 255, 60))
    cx, cy, r = size / 2, size / 2 + 4, size * 0.22
    d.ellipse((cx - r, cy - r + 6, cx + r, cy + r + 6), fill=shade(col, 0.7))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=shade(col, 1.15), outline=shade(col, 0.7), width=3)
    return sq

def block_wipe(canvas, t, tc, dur=0.5, col=GREEN):
    """Rideau de blocs centré sur tc : couvre l'écran (tc - dur/2 → tc) puis le découvre."""
    if not (tc - dur / 2 - 0.3 <= t <= tc + dur / 2 + 0.3):
        return
    size = 120
    cols, rows = W // size + 1, H // size + 1
    sq = tile(size, col)
    half = dur / 2
    for r in range(rows):
        for c in range(cols):
            delay = (c + r) / (cols + rows) * 0.22
            if t < tc:
                s = e_out(prog(t, tc - half - 0.11 + delay, half * 0.7))
            else:
                s = 1 - e_inout(prog(t, tc + delay * 0.8, half * 0.8))
            if s > 0.02:
                paste(canvas, sq, c * size + size / 2, r * size + size / 2, scale=s * 1.06)

def shake_offset(t, t0, d=0.22, amp=14):
    p = prog(t, t0, d)
    if p <= 0 or p >= 1: return 0, 0
    a = amp * (1 - p)
    return int(a * math.sin(t * 90)), int(a * math.cos(t * 77))
