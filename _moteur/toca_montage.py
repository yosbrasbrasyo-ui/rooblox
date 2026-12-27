# toca_montage.py — montage complet « Toca Boca » en style dessin animé plat.
# Tout est dessiné ici (formes vectorielles) : aucune image d'un autre créateur.
# Usage : python3 toca_montage.py render [i0 i1]   → segments vidéo par scène
#         python3 toca_montage.py final out.mp4    → assemblage + voix + musique
#         python3 toca_montage.py still i t out.jpg
import os, sys, json, math, random, subprocess, functools
from PIL import Image, ImageDraw, ImageFilter
import toca_cartoon as C
from toca_cartoon import W, H, S, INK, WHITE, YEL, RED, GREEN, PINK, F, rr, text, person, tablet, shade
from rbx import paste, prog, e_back, e_out, clamp

FPS = 30
SCR = '/tmp/claude-0/s/493166595728/scratchpad/toca'
VOIX = os.environ.get('VOIX_DIR', f'{SCR}/voix')
SEG = f'{SCR}/seg'
os.makedirs(SEG, exist_ok=True)
SC = json.load(open(os.environ.get('SCENES', f'{SCR}/scenes.json')))
GAP = 0.3

# ---------------------------------------------------------------- sprites
def spr(w, h, fn):
    im = Image.new('RGBA', (int(w * S), int(h * S)), (0, 0, 0, 0))
    fn(ImageDraw.Draw(im), w, h)
    return im.resize((int(w), int(h)), Image.LANCZOS)

def full(fn):
    im = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 255))
    fn(im)
    return im.resize((W, H), Image.LANCZOS)

@functools.lru_cache(None)
def guy(kind='kid', mood='smile', shirt=(255, 140, 40), hold=None, k=1.15, cap=None, hair=(90, 50, 20)):
    h = int(650 * k); w = int(320 * k)
    def fn(d, w_, h_):
        hd = tablet(hold) if hold else None
        if kind == 'host':
            person(d, w_ / 2, h_ - 6, k, shirt=(30, 28, 40), pants=(30, 30, 45), host=True)
        else:
            person(d, w_ / 2, h_ - 6, k, shirt=shirt, mood=mood, hold=hd, cap=cap, hair=hair)
    return spr(w, h, fn)

GLYPHS = ['helico', 'ciseaux', 'brocoli', 'the', 'robot', 'docteur', 'train', 'musique', 'aiguille', 'maison', 'monde', 'tv', 'boite', 'cuisine']
TILE_COL = [(255, 196, 40), (255, 92, 140), (130, 220, 90), (180, 120, 255), (60, 200, 255), (255, 140, 60), (90, 210, 190), (255, 110, 110)]

@functools.lru_cache(None)
def tile(glyph, size=220, col=None, grey=False):
    col = col or TILE_COL[GLYPHS.index(glyph) % len(TILE_COL)]
    if grey: col = (170, 170, 185)
    def fn(d, w, h):
        rr(d, (8, 14, w - 8, h - 2), w * 0.22, shade(col, 0.7), outline=None)
        rr(d, (8, 8, w - 8, h - 10), w * 0.22, col, w=6)
        c = w / 2; r = w * 0.28
        def L(*p, wd=7, f=INK): d.line([v * S for v in p], fill=f, width=int(wd * S))
        def E(x0, y0, x1, y1, f, o=INK, wd=5): d.ellipse([v * S for v in (x0, y0, x1, y1)], fill=f, outline=o, width=int(wd * S))
        def R(x0, y0, x1, y1, f, rad=8, wd=5): rr(d, (x0, y0, x1, y1), rad, f, w=wd)
        if glyph == 'helico':
            E(c - r, c - r * .4, c + r * .6, c + r * .7, (255, 80, 80)); E(c, c - r * .2, c + r * .5, c + r * .3, (170, 230, 255))
            R(c + r * .5, c, c + r * 1.25, c + r * .2, (255, 80, 80)); L(c - r * 1.1, c - r * .75, c + r * 1.1, c - r * .75, wd=9); L(c, c - r * .75, c, c - r * .4)
        elif glyph == 'ciseaux':
            E(c - r * .9, c + r * .2, c - r * .2, c + r * .9, WHITE); E(c + r * .2, c + r * .2, c + r * .9, c + r * .9, WHITE)
            L(c - r * .4, c + r * .3, c + r * .7, c - r * .9, wd=10); L(c + r * .4, c + r * .3, c - r * .7, c - r * .9, wd=10)
        elif glyph == 'brocoli':
            R(c - r * .2, c, c + r * .2, c + r * .9, (120, 200, 90)); [E(c + dx * r - r * .45, c - r * .9 + dy * r, c + dx * r + r * .45, c + dy * r, (60, 170, 70)) for dx, dy in ((-.45, .2), (.45, .2), (0, -.1))]
        elif glyph == 'the':
            R(c - r * .8, c - r * .3, c + r * .5, c + r * .8, WHITE, rad=20); E(c + r * .3, c - r * .1, c + r * 1.0, c + r * .5, None)
            L(c - r * .4, c - r * .6, c - r * .3, c - r * .9, wd=5); L(c, c - r * .6, c + r * .1, c - r * .9, wd=5)
        elif glyph == 'robot':
            R(c - r * .7, c - r * .6, c + r * .7, c + r * .6, (200, 210, 225)); E(c - r * .45, c - r * .25, c - r * .1, c + r * .1, YEL); E(c + r * .1, c - r * .25, c + r * .45, c + r * .1, YEL)
            L(c, c - r * .6, c, c - r * 1.0); E(c - r * .12, c - r * 1.15, c + r * .12, c - r * .9, RED)
        elif glyph == 'docteur':
            R(c - r * .25, c - r * .9, c + r * .25, c + r * .9, WHITE); R(c - r * .9, c - r * .25, c + r * .9, c + r * .25, WHITE)
            R(c - r * .17, c - r * .8, c + r * .17, c + r * .8, RED, wd=0); R(c - r * .8, c - r * .17, c + r * .8, c + r * .17, RED, wd=0)
        elif glyph == 'train':
            R(c - r * .9, c - r * .5, c + r * .5, c + r * .5, (230, 60, 60)); R(c + r * .1, c - r * .9, c + r * .5, c - r * .5, (60, 60, 80))
            E(c - r * .75, c + r * .3, c - r * .25, c + r * .8, (60, 60, 80)); E(c - r * .05, c + r * .3, c + r * .45, c + r * .8, (60, 60, 80))
        elif glyph == 'musique':
            E(c - r * .9, c + r * .2, c - r * .3, c + r * .7, INK); E(c + r * .1, c, c + r * .7, c + r * .5, INK)
            L(c - r * .35, c + r * .45, c - r * .35, c - r * .8, wd=8); L(c + r * .65, c + r * .25, c + r * .65, c - r * 1.0, wd=8); L(c - r * .35, c - r * .8, c + r * .65, c - r * 1.0, wd=12)
        elif glyph == 'aiguille':
            L(c - r, c + r, c + r * .8, c - r * .8, wd=8, f=(200, 200, 215)); E(c + r * .55, c - r * .95, c + r * .95, c - r * .55, None)
            d.arc([v * S for v in (c - r, c - r * .3, c + r * .2, c + r)], 0, 270, fill=RED, width=int(6 * S))
        elif glyph == 'maison':
            d.polygon([v * S for v in (c - r, c, c, c - r, c + r, c)], fill=RED, outline=INK, width=int(5 * S)); R(c - r * .75, c, c + r * .75, c + r * .9, WHITE)
            R(c - r * .2, c + r * .35, c + r * .2, c + r * .9, (120, 80, 50))
        elif glyph == 'monde':
            E(c - r, c - r, c + r, c + r, (80, 170, 255)); E(c - r * .6, c - r * .5, c + r * .1, c + r * .2, (110, 220, 90), o=None); E(c + r * .1, c + r * .1, c + r * .7, c + r * .7, (110, 220, 90), o=None)
        elif glyph == 'tv':
            R(c - r, c - r * .6, c + r, c + r * .7, (60, 64, 90), rad=18); R(c - r * .8, c - r * .4, c + r * .8, c + r * .5, (130, 230, 160), wd=0)
            L(c - r * .4, c - r * .6, c - r * .7, c - r * 1.0); L(c + r * .4, c - r * .6, c + r * .7, c - r * 1.0)
        elif glyph == 'boite':
            R(c - r, c - r * .3, c + r, c + r * .9, (200, 150, 90)); R(c - r * 1.1, c - r * .6, c + r * 1.1, c - r * .2, (220, 170, 105)); L(c, c - r * .6, c, c + r * .9, wd=5)
        elif glyph == 'cuisine':
            E(c - r, c - r * .2, c + r, c + r * .9, (200, 205, 220)); L(c + r * .9, c + r * .2, c + r * 1.3, c - r * .1, wd=10)
            E(c - r * .3, c - r * .9, c, c - r * .5, (120, 200, 90), o=None)
    return spr(size, size, fn)

@functools.lru_cache(None)
def stamp(label='RETIRÉE', size=60, col=(235, 40, 60)):
    f = F('lucky', size); tw = f.getlength(label) / S
    w, h = tw + 60, size * 1.7
    def fn(d, w_, h_):
        rr(d, (5, 5, w_ - 5, h_ - 5), 16, (255, 255, 255, 200), outline=col, w=7)
        text(d, (w_ / 2, h_ / 2 + 3), label, size, fill=col)
    return spr(w, h, fn).rotate(-12, resample=Image.BICUBIC, expand=True)

@functools.lru_cache(None)
def stat_card(head, big, sub=None, big_col=RED, w=600, h=330):
    def fn(d, w_, h_):
        rr(d, (10, 12, w_ - 2, h_ - 2), 26, (20, 10, 40, 90), outline=None)
        rr(d, (4, 4, w_ - 10, h_ - 10), 26, WHITE, w=6)
        text(d, ((w_ - 6) / 2, 52), head, 28, fill=INK, font='mont')
        bs = 74
        while bs > 30 and F('lucky', bs).getlength(big) / S > w_ - 130: bs -= 2
        bw = min(w_ - 70, F('lucky', bs).getlength(big) / S + 60)
        rr(d, ((w_ - 6) / 2 - bw / 2, h_ / 2 - 52, (w_ - 6) / 2 + bw / 2, h_ / 2 + 56), 20, big_col, w=5)
        text(d, ((w_ - 6) / 2, h_ / 2 + 4), big, bs, fill=WHITE, stroke=4)
        if sub: text(d, ((w_ - 6) / 2, h_ - 52), sub, 24, fill=(90, 90, 110), font='mont')
    return spr(w, h, fn)

@functools.lru_cache(None)
def article(head, lines, hl=(), source='', col=(130, 90, 230), w=1180):
    lines = tuple(lines); h = 150 + 82 * len(lines) + (60 if source else 0)
    def fn(d, w_, h_):
        rr(d, (10, 12, w_ - 2, h_ - 2), 28, (20, 10, 40, 90), outline=None)
        rr(d, (4, 4, w_ - 10, h_ - 10), 28, WHITE, w=6)
        rr(d, (4, 4, w_ - 10, 96), 28, col, w=6)
        text(d, (44, 52), head, 42, fill=WHITE, anchor='lm', stroke=3)
        y = 150
        for i, ln in enumerate(lines):
            f = F('fred', 50)
            if i in hl:
                tw = f.getlength(ln) / S
                rr(d, (44, y - 34, 64 + tw, y + 36), 10, YEL, outline=None)
            text(d, (54, y), ln, 50, fill=INK, font='fred', anchor='lm'); y += 82
        if source: text(d, (54, h_ - 52), 'Source : ' + source, 26, fill=(110, 110, 130), font='mont', anchor='lm')
    return spr(w, h, fn)

@functools.lru_cache(None)
def title_spr(line, size=110, col=WHITE, stroke=8):
    f = F('lucky', size); tw = f.getlength(line) / S
    return spr(tw + 60, size * 1.5, lambda d, w, h: text(d, (w / 2, h / 2), line, size, fill=col, stroke=stroke))

@functools.lru_cache(None)
def pill(label, col=RED, size=38, tcol=WHITE):
    f = F('lucky', size); tw = f.getlength(label) / S
    def fn(d, w, h):
        rr(d, (4, 4, w - 4, h - 4), h / 2 - 4, col, w=5); text(d, (w / 2, h / 2 + 2), label, size, fill=tcol)
    return spr(tw + 80, size * 1.9, fn)

@functools.lru_cache(None)
def trophy(size=300):
    def fn(d, w, h):
        c = w / 2
        d.chord([v * S for v in (c - 110, 20, c + 110, 250)], 0, 180, fill=YEL, outline=INK, width=6 * S)
        rr(d, (c - 110, 20, c + 110, 140), 10, YEL, w=6)
        d.arc([v * S for v in (c - 160, 40, c - 70, 150)], 90, 270, fill=INK, width=10 * S)
        d.arc([v * S for v in (c + 70, 40, c + 160, 150)], 270, 90, fill=INK, width=10 * S)
        rr(d, (c - 22, 240, c + 22, 280), 6, (230, 160, 20), w=5)
        rr(d, (c - 90, 280, c + 90, 320), 10, (120, 80, 40), w=5)
        pts = [(c + 40 * (1 if k % 2 == 0 else 0.45) * math.cos(k * math.pi / 5 - math.pi / 2), 85 + 40 * (1 if k % 2 == 0 else 0.45) * math.sin(k * math.pi / 5 - math.pi / 2)) for k in range(10)]
        d.polygon([(a * S, b * S) for a, b in pts], fill=WHITE, outline=INK, width=4 * S)
    return spr(size, int(size * 1.12), fn)

# ---------------------------------------------------------------- décors
THEMES = {'violet': ((50, 20, 110), (22, 10, 55)), 'teal': ((14, 80, 90), (8, 36, 48)), 'orange': ((120, 50, 30), (50, 18, 30)),
          'bleu': ((24, 50, 130), (10, 18, 55)), 'nuit': ((22, 18, 48), (10, 8, 24)), 'rose': ((110, 30, 90), (40, 12, 50)), 'vert': ((14, 90, 60), (8, 36, 32))}

def bg_theme(name):
    a, b = THEMES[name]
    def fn(im):
        d = ImageDraw.Draw(im)
        for i in range(H): t = i / H; d.line(C.s(0, i, W, i), fill=tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(3)))
        glow = Image.new('RGBA', im.size, (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
        g.ellipse(C.s(W * 0.15, H * 0.05, W * 0.85, H * 0.95), fill=shade(a, 1.9) + (110,))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(170 * S)))
        d = ImageDraw.Draw(im); rnd = random.Random(len(name))
        for _ in range(60):
            x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(2, 7)
            d.ellipse(C.s(x - r, y - r, x + r, y + r), fill=shade(a, 2.4))
        for _ in range(8):  # bulles floues
            x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(40, 110)
            d.ellipse(C.s(x - r, y - r, x + r, y + r), fill=shade(a, 1.35))
    return fn

def vignette(im):
    v = Image.new('L', (W, H), 0); ImageDraw.Draw(v).ellipse((-300, -250, W + 300, H + 250), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(180))
    dk = Image.new('RGBA', (W, H), (10, 4, 30, 255)); dk.putalpha(v.point(lambda x: int((255 - x) * 0.75)))
    im.alpha_composite(dk); return im

def bg_salon(im):
    d = ImageDraw.Draw(im)
    d.rectangle(C.s(0, 0, W, 760), fill=(255, 170, 200))
    for x in range(0, W, 90): d.line(C.s(x, 0, x, 760), fill=(255, 185, 210), width=30 * S)
    d.rectangle(C.s(0, 760, W, H), fill=(240, 240, 250))
    for i, x in enumerate(range(0, W, 120)):
        for j, y in enumerate(range(760, H, 60)):
            if (i + j) % 2: d.rectangle(C.s(x, y, x + 120, y + 60), fill=(200, 205, 225))
    rr(d, (1250, 150, 1650, 600), 200, (200, 240, 255), w=10)
    rr(d, (380, 620, 620, 900), 30, (240, 60, 110), w=7)

def bg_office(im):
    d = ImageDraw.Draw(im)
    d.rectangle(C.s(0, 0, W, 780), fill=(90, 120, 200))
    d.rectangle(C.s(0, 780, W, H), fill=(70, 70, 100))
    rr(d, (140, 120, 760, 520), 14, (170, 220, 255), w=8)
    for x in (260, 400, 540, 650):
        hh = random.Random(x).randint(120, 300); rr(d, (x, 520 - hh, x + 90, 520), 4, (120, 150, 200), w=4)
    rr(d, (300, 700, 1620, 790), 20, (150, 100, 60), w=7)

def bg_factory(im):
    d = ImageDraw.Draw(im)
    d.rectangle(C.s(0, 0, W, H), fill=(120, 130, 160))
    for x in range(0, W, 240): rr(d, (x + 20, 80, x + 200, 300), 10, (160, 200, 240), w=6)
    rr(d, (0, 640, W, 720), 10, (60, 60, 80), w=6)
    for x in range(40, W, 140): d.ellipse(C.s(x - 28, 692, x + 28, 748), fill=(90, 90, 110), outline=INK, width=5 * S)
    d.rectangle(C.s(0, 760, W, H), fill=(90, 95, 120))

def bg_kitchen(im):
    d = ImageDraw.Draw(im)
    d.rectangle(C.s(0, 0, W, 700), fill=(250, 230, 150))
    for x in range(0, W, 100):
        for y in range(0, 700, 100): d.rectangle(C.s(x + 4, y + 4, x + 96, y + 96), fill=(255, 240, 175))
    rr(d, (0, 640, W, 720), 6, (210, 120, 70), w=6)
    d.rectangle(C.s(0, 720, W, H), fill=(200, 120, 80))
    rr(d, (1400, 180, 1760, 560), 14, (200, 220, 235), w=7)

def bg_dark(im):
    d = ImageDraw.Draw(im); d.rectangle(C.s(0, 0, W, H), fill=(14, 12, 26))

BG = {'studio': C.bg_studio, 'bedroom': C.bg_bedroom, 'restaurant': C.bg_restaurant, 'salon': bg_salon, 'office': bg_office,
      'factory': bg_factory, 'kitchen': bg_kitchen, 'dark': bg_dark}

@functools.lru_cache(None)
def background(name):
    if name.startswith('split:'):
        _, l, r = name.split(':')
        cols = {'vert': (30, 170, 100), 'rouge': (220, 50, 60), 'bleu': (50, 110, 230), 'violet': (120, 60, 200), 'gris': (110, 110, 130)}
        return full(lambda im: C.bg_split(im, cols[l], cols[r]))
    if name in THEMES: return vignette(full(bg_theme(name)))
    im = full(BG[name])
    if name not in ('studio', 'dark'):  # ambiance un peu plus sombre, comme la référence
        dk = Image.new('RGBA', (W, H), (20, 8, 50, 70)); im.alpha_composite(dk)
    return vignette(im)

# ---------------------------------------------------------------- interface commune
def counter(fr, label, n, total=12, t=0.0):
    d = ImageDraw.Draw(fr)
    f = ImageFont_1x('lucky', 32); tw = f.getlength(label)
    d.rounded_rectangle((26, 22, 60 + tw, 78), 10, fill=(12, 8, 26))
    d.text((43, 52), label, font=f, fill=(255, 214, 40), anchor='lm')
    x = 96 + tw; cur = total - n
    for i in range(total):
        cx = x + i * 42
        if i < cur:      # étapes passées : pastille rouge barrée
            d.ellipse((cx - 13, 37, cx + 13, 63), fill=(230, 50, 70), outline=(12, 8, 26), width=3)
            d.line((cx - 6, 56, cx + 6, 44), fill=WHITE, width=4)
        elif i == cur:   # étape en cours : pastille jaune numérotée qui pulse
            r = 18 * (1 + 0.08 * math.sin(t * 6))
            d.ellipse((cx - r, 50 - r, cx + r, 50 + r), fill=YEL, outline=(12, 8, 26), width=3)
            d.text((cx, 51), str(n), font=ImageFont_1x('lucky', 24), fill=INK, anchor='mm')
        else:            # à venir : cercle vide
            d.ellipse((cx - 12, 38, cx + 12, 62), outline=(200, 200, 220), width=3)
            d.ellipse((cx - 3, 47, cx + 3, 53), fill=(200, 200, 220))

@functools.lru_cache(None)
def ImageFont_1x(name, size):
    from PIL import ImageFont
    files = {'lucky': 'LuckiestGuy.ttf', 'fred': 'Fredoka.ttf', 'mont': 'Montserrat.ttf'}
    return ImageFont.truetype(os.path.join(C.HERE, 'fonts', files[name]), size)

@functools.lru_cache(None)
def word_spr(wd, col):
    f = ImageFont_1x('lucky', 44)
    w = int(f.getlength(wd)) + 16
    im = Image.new('RGBA', (w, 80), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((8, 40), wd, font=f, fill=col, anchor='lm', stroke_width=6, stroke_fill=INK)
    return im

def caption(fr, txt_, lt, dur):
    words = txt_.split()
    if not words: return
    # pages de 7 mots max, temps proportionnel aux lettres
    pages = [words[i:i + 7] for i in range(0, len(words), 7)]
    tot = sum(len(w) + 2 for w in words); acc = 0; cur = 0
    p = clamp(lt / max(0.1, dur - 0.1))
    target = p * tot
    for pi, pg in enumerate(pages):
        L = sum(len(w) + 2 for w in pg)
        if acc + L >= target or pi == len(pages) - 1:
            cur = pi; break
        acc += L
    pg = pages[cur]; local = target - acc
    sprs = []; a2 = 0
    for w in pg:
        a2 += len(w) + 2
        sprs.append(word_spr(w, YEL if a2 - (len(w) + 2) <= local < a2 else WHITE))
    tw = sum(s_.width - 4 for s_ in sprs)
    x = W / 2 - tw / 2
    for s_ in sprs:
        fr.alpha_composite(s_, (int(x), 975)); x += s_.width - 4

# ---------------------------------------------------------------- animation
def pop_in(fr, sp, x, y, lt, t0, d=0.35, rot=0, base=1.0):
    p = prog(lt, t0, d)
    if p <= 0: return
    paste(fr, sp, x, y, scale=base * e_back(p), alpha=min(1, p * 3), rot=rot)

def slam(fr, sp, x, y, lt, t0, rot=0):
    p = prog(lt, t0, 0.22)
    if p <= 0: return
    paste(fr, sp, x, y, scale=1 + 1.2 * (1 - e_out(p)), alpha=min(1, p * 2.5), rot=rot)

def bob(fr, sp, x, y, lt, t0=0.0, amp=8, speed=3.0):
    p = prog(lt, t0, 0.35)
    if p <= 0: return
    paste(fr, sp, x, y + amp * math.sin(lt * speed) + (1 - e_out(p)) * 300)

# ---------------------------------------------------------------- types de scènes
def sc_studio(fr, lt, P):
    y = P.get('ty', 230)
    for i, (ln, col, sz) in enumerate(P['lines']):
        pop_in(fr, title_spr(ln, sz, col), P.get('tx', 760), y, lt, 0.15 + 0.25 * i)
        y += sz * 1.12
    if P.get('pill'): pop_in(fr, pill(P['pill']), P.get('tx', 760), y + 40, lt, 0.8)
    bob(fr, guy('host', k=1.1), 1400, 690, lt, 0.0, amp=6)
    C_bolts(fr, lt)

def C_bolts(fr, lt):
    for x, y, k in ((230, 220, 1.2), (1700, 260, 1.0)):
        b = bolt_spr(k)
        paste(fr, b, x, y + 10 * math.sin(lt * 4 + x), rot=6 * math.sin(lt * 3 + x))

@functools.lru_cache(None)
def bolt_spr(k):
    return spr(120 * k, 210 * k, lambda d, w, h: C.bolt(d, w / 2, h / 2, k))

def sc_stat(fr, lt, P):
    if P.get('guy'): bob(fr, guy(**P['guy']), P.get('gx', 560), P.get('gy', 620), lt)
    pop_in(fr, stat_card(P['head'], P['big'], P.get('sub'), P.get('col', RED)), P.get('cx', 1340), P.get('cy', 560), lt, 0.25, rot=4)
    if P.get('tiles'):
        for i, g in enumerate(P['tiles']): pop_in(fr, tile(g, 150), 260 + i * 170, 300, lt, 0.5 + 0.12 * i)

def sc_split(fr, lt, P):
    for side, x in (('L', 470), ('R', 1450)):
        tt, body, sub = P[side]
        pop_in(fr, title_spr(tt, 70, WHITE, 6), x, 160, lt, 0.1 if side == 'L' else 0.5)
        pop_in(fr, stat_card(body, sub[0], None, sub[1], w=640, h=300), x, 470, lt, 0.3 if side == 'L' else 0.8)
    if P.get('guys'):
        bob(fr, guy(**P['guys'][0], k=0.75), 470, 780, lt, 0.2)
        bob(fr, guy(**P['guys'][1], k=0.75), 1450, 780, lt, 0.7)

def sc_article(fr, lt, P):
    sp = article(P['head'], tuple(P['lines']), tuple(P.get('hl', ())), P.get('src', ''), P.get('col', (130, 90, 230)))
    p = prog(lt, 0.1, 0.5)
    paste(fr, sp, 900, 500 + 400 * (1 - e_out(p)), rot=-1.5)
    if P.get('stamp'): slam(fr, stamp(P['stamp'], 70), 1380, 720, lt, P.get('st', 1.4))
    if P.get('host', True): bob(fr, guy('host', k=0.8), 1730, 800, lt, 0.4)

def sc_stamps(fr, lt, P):
    gl = P['tiles']; n = len(gl); cols = P.get('cols', min(n, 6)); rows = math.ceil(n / cols)
    sz = P.get('size', 200)
    x0 = W / 2 - (cols - 1) * (sz + 40) / 2; y0 = P.get('y0', 380) - (rows - 1) * (sz + 40) / 2 + 60
    for i, g in enumerate(gl):
        x = x0 + (i % cols) * (sz + 40); y = y0 + (i // cols) * (sz + 40)
        pop_in(fr, tile(g, sz), x, y, lt, 0.1 + 0.08 * i, rot=(-6 + (i * 5) % 12))
        if P.get('stamp'): slam(fr, stamp(P['stamp'], 34), x + 10, y + 20, lt, P.get('st', 1.0) + 0.12 * i)
    if P.get('plate'): pop_in(fr, pill(P['plate'], (255, 196, 40), 44, INK), W / 2, 170, lt, 0.2)

def sc_room(fr, lt, P):
    if P.get('guy'): bob(fr, guy(**P['guy']), P.get('gx', 560), P.get('gy', 620), lt)
    if P.get('guy2'): bob(fr, guy(**P['guy2']), P.get('gx2', 880), P.get('gy2', 620), lt, 0.3)
    if P.get('card'): pop_in(fr, stat_card(*P['card']), P.get('cx', 1360), P.get('cy', 560), lt, 0.4, rot=3)
    if P.get('tile'):
        tx, ty = P.get('tpos', (1360, 420)); fly = P.get('fly', False)
        if fly:
            p = prog(lt, 1.0, 2.0); paste(fr, tile(P['tile'], 240), tx + 700 * p ** 2, ty - 500 * p ** 2, rot=-20 * p, alpha=1 - p * 0.3)
        else: pop_in(fr, tile(P['tile'], 240, grey=P.get('grey', False)), tx, ty, lt, 0.3)
    if P.get('stamp'): slam(fr, stamp(P['stamp'], 70), P.get('sx', 1360), P.get('sy', 520), lt, P.get('st', 1.2))
    if P.get('trophy'): pop_in(fr, trophy(), P.get('trx', 560), P.get('try_', 520), lt, 0.2)

def sc_chart(fr, lt, P):
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((300, 200, 1500, 900), 30, fill=WHITE, outline=INK, width=6)
    d.text((900, 260), P['title'], font=ImageFont_1x('lucky', 40), fill=INK, anchor='mm')
    vmax = max(v for _, v, _ in P['bars']) * 1.15
    for i, (lab, v, col) in enumerate(P['bars']):
        x = 600 + i * 600 / max(1, len(P['bars']) - 1) * (1 if len(P['bars']) > 1 else 0)
        p = e_out(prog(lt, 0.3 + 0.6 * i, 1.0)); hh = 480 * v / vmax * p
        d.rounded_rectangle((x - 120, 820 - hh, x + 120, 820), 20, fill=col, outline=INK, width=6)
        if p > 0.05:
            d.text((x, 800 - hh - 40), (P['fmt'] % (v * p)).replace('.', ','), font=ImageFont_1x('lucky', 60), fill=INK, anchor='mm', stroke_width=0)
        d.text((x, 860), lab, font=ImageFont_1x('lucky', 46), fill=INK, anchor='mm')
    if P.get('badge'): slam(fr, pill(P['badge'], GREEN, 64), 1500, 300, lt, 2.0, rot=-8)
    bob(fr, guy('host', k=0.8), 1730, 800, lt, 0.3)

def sc_timeline(fr, lt, P):
    d = ImageDraw.Draw(fr)
    pts = P['steps']; n = len(pts)
    p = e_out(prog(lt, 0.2, 2.0))
    d.rounded_rectangle((200, 520, 200 + 1520 * p, 545), 12, fill=YEL, outline=INK, width=4)
    for i, (yr, lab, col) in enumerate(pts):
        x = 300 + i * 1320 / (n - 1)
        pop_in(fr, pill(yr, col, 50), x, 532, lt, 0.3 + 0.8 * i)
        pop_in(fr, stat_card(yr, lab[0], lab[1], col, w=460, h=280), x, 300 if i % 2 == 0 else 770, lt, 0.5 + 0.8 * i)

def sc_end(fr, lt, P):
    pop_in(fr, pill('ABONNE-TOI', RED, 70), 700, 420, lt, 0.2)
    pop_in(fr, pill('VIDÉO SUIVANTE', (120, 60, 200), 50), 700, 620, lt, 0.5)
    bob(fr, guy('host', k=1.1), 1400, 690, lt)
    C_bolts(fr, lt)

def sc_sub(fr, lt, P):
    bob(fr, guy('host', k=1.1), 600, 690, lt)
    p = prog(lt, 0.6, 0.3)
    btn = pill('S\'ABONNER', RED, 80) if lt < 2.6 else pill('ABONNÉ ✓', (90, 90, 110), 80)
    pop_in(fr, btn, 1300, 500, lt, 0.4)
    if lt > 2.2:  # curseur qui clique
        k = e_out(prog(lt, 2.2, 0.4)); paste(fr, cursor_spr(), 1500 - 150 * k, 700 - 150 * k)

@functools.lru_cache(None)
def cursor_spr():
    def fn(d, w, h):
        d.polygon([v * S for v in (10, 5, 10, 95, 35, 72, 52, 110, 68, 102, 50, 66, 85, 66)], fill=WHITE, outline=INK, width=5 * S)
    return spr(100, 120, fn)

def sc_off(fr, lt, P):
    p = prog(lt, 0.2, 0.6)
    pop_in(fr, pill('OFF', (90, 90, 110), 120), W / 2, 380, lt, 0.1)
    if P.get('card'): pop_in(fr, stat_card(*P['card']), W / 2, 680, lt, 0.8)
    d = ImageDraw.Draw(fr)
    t0 = P['_dur'] - 1.1
    if lt > t0:
        k = clamp((lt - t0) / 1.0)
        d.rectangle((0, 0, W, H * 0.5 * k), fill=(0, 0, 0)); d.rectangle((0, H - H * 0.5 * k, W, H), fill=(0, 0, 0))

def sc_planet(fr, lt, P):
    for i, g in enumerate(P['tiles']):
        a = i / len(P['tiles']) * 2 * math.pi; p = e_out(prog(lt, 1.0, 1.6))
        r = 420 * (1 - p)
        paste(fr, tile(g, 160), W / 2 + r * math.cos(a), 520 + r * math.sin(a) * 0.7, scale=1 - 0.6 * p, alpha=1 - p * 0.9)
    pop_in(fr, tile('monde', 360, (80, 170, 255)), W / 2, 520, lt, 2.3)
    if P.get('label'): pop_in(fr, pill(P['label'], (255, 196, 40), 48, INK), W / 2, 820, lt, 2.6)

def sc_factory(fr, lt, P):
    gl = P['tiles']
    for i, g in enumerate(gl):
        x = -200 + ((lt * 260) + i * 330) % (W + 400)
        paste(fr, tile(g, 190), x, 560)
    if P.get('card'): pop_in(fr, stat_card(*P['card']), W / 2, 300, lt, 0.4)

def sc_coins(fr, lt, P):
    d = ImageDraw.Draw(fr)
    for i in range(int(lt * 3)):
        rnd = random.Random(i); x = rnd.uniform(500, 1400); t0 = i / 3
        y = min(760, -80 + (lt - t0) * 900)
        d.ellipse((x - 40, y - 40, x + 40, y + 40), fill=YEL, outline=INK, width=5)
    if P.get('card'): pop_in(fr, stat_card(*P['card']), P.get('cx', 1400), 400, lt, 0.4)
    bob(fr, guy('host', k=0.8), 300, 800, lt)

TYPES = {'studio': sc_studio, 'stat': sc_stat, 'split': sc_split, 'article': sc_article, 'stamps': sc_stamps, 'room': sc_room,
         'chart': sc_chart, 'timeline': sc_timeline, 'end': sc_end, 'sub': sc_sub, 'off': sc_off, 'planet': sc_planet,
         'factory': sc_factory, 'coins': sc_coins}

# ---------------------------------------------------------------- les 52 scènes
K = dict  # raccourci
SPEC = [
 # INTRO
 K(t='studio', bg='studio', lines=[('DES DIZAINES', WHITE, 100), ("D'APPLIS…", WHITE, 100), ('PRESQUE TOUTES', YEL, 76), ('DISPARUES', YEL, 76)], ty=170, pill="L'ARGENT DERRIÈRE"),
 K(t='stat', bg='violet', head='TOCA BOCA · STUDIO SUÉDOIS', big='+ 1 MILLIARD', sub='de téléchargements', col=GREEN, cx=W / 2, cy=520, tiles=('ciseaux', 'brocoli', 'helico', 'monde', 'musique', 'robot', 'the', 'train', 'tv', 'maison')),
 K(t='split', bg='split:vert:rouge', L=('AU DÉBUT', 'DES APPLIS À', ('2 $', (30, 140, 80))), R=('10 ANS APRÈS', 'PAR AN POUR SON PROPRIO', ('174,8 M$', RED))),
 K(t='stamps', bg='nuit', tiles=('helico', 'ciseaux', 'brocoli', 'the', 'robot', 'docteur', 'train', 'musique', 'aiguille', 'maison', 'tv', 'monde'), stamp='RETIRÉE', cols=6, size=180, st=0.8),
 K(t='studio', bg='studio', lines=[('12 ÉTAPES', WHITE, 130), ('SUIVONS', YEL, 90), ("L'ARGENT", YEL, 90)], ty=260),
 # N°12
 K(t='room', bg='bedroom', guy=K(kind='kid', mood='wow', shirt=(255, 140, 40), hold=(80, 210, 255)), card=('MARS 2011', '1RE APPLI', 'Toca Helicopter Taxi'), n=12, label='N°12  HELICOPTER TAXI'),
 K(t='room', bg='office', guy=K(kind='kid', shirt=(60, 140, 255), hair=(200, 160, 60)), guy2=K(kind='kid', shirt=(240, 70, 90), hair=(60, 40, 30)), gx=480, gx2=760, card=('FONDÉ LE 18 JUILLET 2010', 'STOCKHOLM', 'par deux employés de Bonnier'), cx=1380, cy=420, n=12, label='N°12  HELICOPTER TAXI'),
 K(t='article', bg='teal', head='TOCA BOCA', lines=('« L\'appli ne correspond plus', 'aux standards de qualité', 'que nous avons fixés. »'), hl=(0, 1), src='billet de Toca Boca sur Helicopter Taxi', stamp='RETIRÉE', n=12, label='N°12  HELICOPTER TAXI'),
 K(t='room', bg='bedroom', tile='helico', tpos=(1000, 520), fly=True, stamp='RETIRÉE', sx=1000, sy=520, st=2.4, n=12, label='N°12  HELICOPTER TAXI'),
 # N°11
 K(t='room', bg='salon', guy=K(kind='kid', mood='wow', shirt=(120, 200, 255), hair=(255, 120, 40)), gx=500, tile='ciseaux', tpos=(1100, 420), card=('TOCA HAIR SALON', '2011', 'le salon de coiffure'), cx=1500, cy=720, n=11, label='N°11  HAIR SALON'),
 K(t='room', bg='salon', trophy=True, trx=600, card=('2011 · ÉTATS-UNIS', "PRIX D'OR", 'catégorie médias pour enfants'), cx=1300, cy=520, n=11, label='N°11  HAIR SALON'),
 K(t='room', bg='salon', tile='ciseaux', grey=True, tpos=(W / 2, 480), stamp="PLUS EN VENTE", sx=W / 2, sy=560, st=1.0, n=11, label='N°11  HAIR SALON'),
 # N°10
 K(t='room', bg='kitchen', guy=K(kind='kid', mood='sad', shirt=(130, 220, 90)), gx=520, tile='brocoli', tpos=(900, 440), card=('FIN 2011', 'TOCA KITCHEN', 'joue avec ta nourriture'), cx=1450, cy=520, n=10, label='N°10  TOCA KITCHEN'),
 K(t='room', bg='kitchen', trophy=True, trx=600, card=('2013 · ROYAUME-UNI', 'BAFTA', 'catégorie enfants'), col=None, cx=1300, cy=520, n=10, label='N°10  TOCA KITCHEN'),
 K(t='room', bg='kitchen', tile='cuisine', grey=True, tpos=(W / 2, 460), stamp='FERMÉ', sx=W / 2, sy=520, st=1.0, n=10, label='N°10  TOCA KITCHEN'),
 # N°9
 K(t='factory', bg='factory', tiles=('the', 'robot', 'docteur', 'train', 'musique', 'aiguille', 'maison'), card=('2011 → 2015', 'UNE APPLI', 'puis une autre, puis une autre…'), n=9, label='N°9  LA FABRIQUE À JOUETS'),
 K(t='article', bg='orange', head='LA PHILOSOPHIE TOCA BOCA', lines=('« Ce ne sont pas des jeux,', 'ce sont des jouets. »'), hl=(1,), src='Toca Boca', col=(240, 120, 40), n=9, label='N°9  LA FABRIQUE À JOUETS'),
 K(t='coins', bg='violet', card=('LE MODÈLE', '1 ACHAT', 'une appli = un paiement'), n=9, label='N°9  LA FABRIQUE À JOUETS'),
 # N°8
 K(t='stamps', bg='nuit', tiles=('the', 'robot', 'docteur', 'maison', 'aiguille', 'brocoli'), cols=6, size=190, n=8, label='N°8  LES VIEILLES APPLIS', plate='NOUVEL IPHONE = APPLI CASSÉE ?'),
 K(t='room', bg='factory', guy=K(kind='kid', mood='sad', shirt=(90, 110, 140), cap=(240, 160, 40)), gx=600, card=('ENTRETENIR', '$$$', 'des dizaines de vieilles applis'), cx=1350, n=8, label='N°8  LES VIEILLES APPLIS'),
 K(t='stamps', bg='nuit', tiles=('the', 'robot', 'docteur', 'maison', 'aiguille', 'brocoli', 'train', 'musique', 'ciseaux', 'helico', 'cuisine', 'boite'), stamp='RETIRÉE', cols=6, size=170, n=8, label='N°8  LES VIEILLES APPLIS'),
 # N°7
 K(t='room', bg='office', guy=K(kind='kid', shirt=(40, 60, 120), hair=(60, 40, 30)), guy2=K(kind='kid', shirt=(200, 40, 50), hair=(30, 30, 30)), gx=640, gx2=1000, card=('2016', 'RACHAT', 'Toca Boca + Sago Mini → Spin Master'), cx=1450, cy=330, n=7, label='N°7  LE RACHAT'),
 K(t='stat', bg='bleu', head='PRIX DES DEUX STUDIOS', big='263 M SEK', sub="≈ 28 millions d'euros de l'époque", col=(40, 120, 255), cx=W / 2, cy=520, n=7, label='N°7  LE RACHAT'),
 K(t='factory', bg='factory', tiles=('boite', 'monde', 'tv', 'boite', 'monde'), card=('SPIN MASTER', 'JOUETS', 'et maintenant… le mobile'), n=7, label='N°7  LE RACHAT'),
 # N°6
 K(t='split', bg='split:vert:rouge', L=('LA PROMESSE', 'TOCA TV · PAR MOIS', ('4,99 $', (30, 140, 80))), R=('LA RÉALITÉ', 'QUELQUES MOIS PLUS TARD', ('ARRÊTÉE', RED)), guys=(K(kind='kid', mood='smile', shirt=(255, 214, 40), hold=(255, 120, 120)), K(kind='kid', mood='sad', shirt=(120, 120, 140))), n=6, label='N°6  TOCA TV'),
 K(t='room', bg='violet', trophy=True, trx=600, card=('2017', 'PRIMÉE', 'meilleur service vidéo pour enfants'), cx=1300, n=6, label='N°6  TOCA TV'),
 K(t='article', bg='violet', head='TOCA BOCA', lines=('« Les abonnements ont été', 'plus faibles que prévu. »'), hl=(1,), src="message de Toca Boca sur l'arrêt de Toca TV", stamp='ARRÊTÉE', n=6, label='N°6  TOCA TV'),
 K(t='off', bg='dark', card=('TOCA TV', 'PRIMÉE…', '…et arrêtée la même année'), n=6, label='N°6  TOCA TV'),
 # N°5
 K(t='stamps', bg='teal', tiles=('maison', 'boite', 'monde', 'docteur', 'aiguille', 'train'), cols=6, size=200, plate='TOCA LIFE : UNE MAISON DE POUPÉE', n=5, label='N°5  LES APPLIS TOCA LIFE'),
 K(t='stamps', bg='teal', tiles=('maison', 'boite', 'monde', 'docteur', 'aiguille', 'train', 'the', 'robot', 'musique', 'tv', 'brocoli'), cols=6, size=170, plate='11 APPLIS · VENDUES SÉPARÉMENT', n=5, label='N°5  LES APPLIS TOCA LIFE'),
 K(t='coins', bg='teal', card=('ANCIEN MODÈLE', '1 LIEU', '= 1 appli à acheter'), n=5, label='N°5  LES APPLIS TOCA LIFE'),
 # N°4
 K(t='planet', bg='bleu', tiles=('maison', 'boite', 'docteur', 'aiguille', 'train', 'the', 'robot', 'musique', 'tv', 'brocoli', 'ciseaux'), label='21 NOVEMBRE 2018 · TOCA LIFE: WORLD', n=4, label2='N°4  TOCA LIFE: WORLD'),
 K(t='stat', bg='bleu', head='TOCA LIFE: WORLD', big='GRATUIT', sub='au téléchargement', col=GREEN, guy=K(kind='kid', mood='wow', shirt=(255, 92, 140), hold=(130, 230, 160)), gx=520, cx=1350, n=4, label='N°4  TOCA LIFE: WORLD'),
 K(t='coins', bg='bleu', card=('NOUVEAU MODÈLE', 'ACHATS', 'dans l\'appli, sans fin'), n=4, label='N°4  TOCA LIFE: WORLD'),
 K(t='room', bg='bleu', trophy=True, trx=600, card=('APPLE · 2021', "APPLI DE L'ANNÉE", 'sur iPhone'), cx=1300, n=4, label='N°4  TOCA LIFE: WORLD'),
 # N°3
 K(t='chart', bg='vert', title='REVENUS JEUX NUMÉRIQUES DE SPIN MASTER', bars=(('2020', 98.0, (150, 160, 190)), ('2021', 174.8, (44, 220, 70))), fmt='%.1f M$', badge='+127,6 %', n=3, label="N°3  L'ARGENT"),
 K(t='article', bg='vert', head='SPIN MASTER · 28 FÉV. 2022', lines=('Revenus jeux numériques :', '174,8 millions de dollars,', 'principalement les achats', 'dans Toca Life World.'), hl=(2, 3), src='Spin Master, résultats annuels 2021', col=(30, 160, 90), n=3, label="N°3  L'ARGENT"),
 K(t='split', bg='split:bleu:vert', L=('2016', 'PRIX DES 2 STUDIOS', ('263 M SEK', (40, 120, 255))), R=('2021', 'EN UNE SEULE ANNÉE', ('174,8 M$', (30, 140, 80))), n=3, label="N°3  L'ARGENT"),
 K(t='stamps', bg='nuit', tiles=('maison', 'boite', 'monde', 'docteur', 'aiguille', 'train', 'the', 'robot', 'musique', 'tv', 'brocoli'), stamp='RETIRÉE', cols=6, size=170, plate='JANVIER 2024', n=3, label="N°3  L'ARGENT"),
 # N°2
 K(t='sub', bg='studio', n=2, label='N°2  TOCA BOCA JR'),
 K(t='room', bg='orange', tile='boite', tpos=(W / 2, 500), card=('OCTOBRE 2023', 'TOCA BOCA JR', 'les vieilles applis dans une boîte'), cx=W / 2, cy=250, n=2, label='N°2  TOCA BOCA JR'),
 K(t='stat', bg='orange', head='PIKNIK', big='ABONNEMENT', sub='pour les enfants de maternelle', col=(240, 120, 40), tiles=('the', 'robot', 'train', 'musique', 'maison', 'docteur'), cx=W / 2, cy=600, n=2, label='N°2  TOCA BOCA JR'),
 K(t='split', bg='split:vert:rouge', L=('AVANT', 'TU ACHÈTES', ('1 FOIS', (30, 140, 80))), R=('MAINTENANT', 'TU PAIES', ('CHAQUE MOIS', RED)), n=2, label='N°2  TOCA BOCA JR'),
 # N°1
 K(t='room', bg='rose', guy=K(kind='kid', shirt=(60, 140, 255)), guy2=K(kind='kid', shirt=(255, 196, 40), hair=(30, 20, 20)), gx=500, gx2=800, card=('30 AVRIL 2024', 'TOCA BOCA DAYS', 'un monde en 3D, en ligne'), cx=1400, n=1, label='N°1  TOCA BOCA DAYS'),
 K(t='stat', bg='rose', head='ACCÈS ANTICIPÉ', big='AUSTRALIE', sub='et Nouvelle-Zélande d\'abord', col=(200, 60, 130), cx=W / 2, cy=520, n=1, label='N°1  TOCA BOCA DAYS'),
 K(t='room', bg='rose', tile='monde', tpos=(W / 2, 480), card=('LANCEMENT MONDIAL', 'JAMAIS', None), cx=W / 2, cy=800, n=1, label='N°1  TOCA BOCA DAYS'),
 K(t='off', bg='dark', card=('MODE EN LIGNE', '25 AOÛT 2025', 'arrêté'), n=1, label='N°1  TOCA BOCA DAYS'),
 K(t='split', bg='split:bleu:rouge', L=('HELICOPTER TAXI', 'RETIRÉE, MAIS…', ('MARCHE ENCORE', (40, 120, 255))), R=('TOCA BOCA DAYS', 'SERVEURS COUPÉS', ('PLUS RIEN', RED)), n=1, label='N°1  TOCA BOCA DAYS'),
 # FIN
 K(t='timeline', bg='violet', steps=(('2011', ('1 ACHAT', 'le jouet à quelques dollars'), (255, 140, 60)), ('2018', ('GRATUIT', '+ achats dans le jeu'), GREEN), ('2023', ('ABONNEMENT', 'chaque mois'), RED))),
 K(t='room', bg='orange', tile='boite', tpos=(W / 2, 480), card=('NOVEMBRE 2025', 'JR CLASSICS', 'les vieilles applis, en compil'), cx=W / 2, cy=800),
 K(t='studio', bg='studio', lines=[('TA PREMIÈRE', WHITE, 100), ('APPLI TOCA ?', YEL, 100)], ty=330, pill='DIS-LE EN COMMENTAIRE'),
 K(t='end', bg='studio'),
]
assert len(SPEC) == len(SC), (len(SPEC), len(SC))

# ---------------------------------------------------------------- rendu
def frame(i, lt):
    P = SPEC[i]; dur = SC[i]['dur'] + GAP
    fr = background(P['bg']).copy(); P['_dur'] = dur
    # léger zoom lent du décor
    TYPES[P['t']](fr, lt, P)
    if 'n' in P: counter(fr, P.get('label2', P.get('label')), P['n'], t=lt)
    caption(fr, SC[i]['text'], lt, SC[i]['dur'])
    if lt < 0.12:  # petit flash de transition
        fl = Image.new('RGBA', (W, H), (255, 255, 255, int(160 * (1 - lt / 0.12)))); fr.alpha_composite(fl)
    return fr

def render(i):
    out = f'{SEG}/{i:02d}.mp4'
    if os.path.exists(out): return
    dur = SC[i]['dur'] + GAP; n = int(round(dur * FPS))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out + '.tmp.mp4'], stdin=subprocess.PIPE)
    for f in range(n):
        p.stdin.write(frame(i, f / FPS).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); os.rename(out + '.tmp.mp4', out); print('ok', i, flush=True)

def final(out):
    import wave
    lst = f'{SCR}/concat.txt'
    open(lst, 'w').write(''.join(f"file '{SEG}/{i:02d}.mp4'\n" for i in range(len(SC))))
    # voix : chaque wav + silence GAP
    parts = []
    for i in range(len(SC)):
        parts.append(f'{VOIX}/{i:02d}.wav')
    flt = ''.join(f'[{k}:a]aresample=48000,apad=pad_dur={GAP}[a{k}];' for k in range(len(parts)))
    flt += ''.join(f'[a{k}]' for k in range(len(parts))) + f'concat=n={len(parts)}:v=0:a=1[v]'
    args = ['ffmpeg', '-v', 'error', '-y']
    for pth in parts: args += ['-i', pth]
    args += ['-filter_complex', flt, '-map', '[v]', f'{SCR}/voix_totale.wav']
    subprocess.run(args, check=True)
    music = '/home/user/rooblox/MUSIQUE/Rubberband_-_The_Grey_Room___Density__Time.mp3'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', f'{SCR}/voix_totale.wav',
                    '-stream_loop', '-1', '-i', music, '-filter_complex',
                    '[2:a]volume=0.055,afade=t=in:d=1[m];[1:a]aresample=48000[v];[v][m]amix=inputs=2:duration=first:dropout_transition=0,loudnorm=I=-14:TP=-1.5[a]',
                    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', out], check=True)
    print('final', out)

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'render':
        a = int(sys.argv[2]) if len(sys.argv) > 2 else 0; b = int(sys.argv[3]) if len(sys.argv) > 3 else len(SC)
        step = int(sys.argv[4]) if len(sys.argv) > 4 else 1
        for i in range(a, b, step): render(i)
    elif cmd == 'final': final(sys.argv[2])
    elif cmd == 'still':
        i, t, out = int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
        frame(i, t).convert('RGB').save(out, quality=90)
    elif cmd == 'sheet':
        t = float(sys.argv[2]); out = sys.argv[3]; ids = [int(x) for x in sys.argv[4].split(',')]
        sh = Image.new('RGB', (1920, 1080 * math.ceil(len(ids) / 4) // 4 * 1))
        cols = 4; w, h = 480, 270
        sh = Image.new('RGB', (w * cols, h * math.ceil(len(ids) / cols)))
        for k, i in enumerate(ids):
            sh.paste(frame(i, t).convert('RGB').resize((w, h)), ((k % cols) * w, (k // cols) * h))
        sh.save(out, quality=88)
