# kit.py — briques réutilisables pour les scènes du montage complet (style « Redpoull × Roblox » validé sur l'APERÇU 1)
import os, math, random, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from rbx import *
from rbx import _paste_clip
import frise as F

SCR = '/tmp/claude-0/s/493166595728/scratchpad'
CLIPS_FR = f'{SCR}/plat/clips_moi'         # gameplay filmé par la chaîne (960×540 / 384×216), voir gameplay.py
BANK_FR = f'{SCR}/banque_moi'              # gameplay filmé par la chaîne (1280×720), voir gameplay.py
ARCH_FR = f'{SCR}/archives/ep_fr'          # archives du domaine public (1000×750), textes en français

DARK = (6, 10, 26)
GREY = (200, 208, 225)
SOFT = (225, 232, 246)

# ---------------------------------------------------------------- fond
def bgf(s):
    return bg_frame(s + 30, 'night' if s >= F.PART2 else 'day')

def night(s): return s >= F.PART2

# ---------------------------------------------------------------- textes
def cap(fr, s, t0, segs, y=975, size=68, t1=None, x=1080):
    if s < t0 or (t1 is not None and s > t1 + 0.25): return
    sc, a = pop(s, t0, 0.3)
    if t1 is not None and s > t1: a *= 1 - prog(s, t1, 0.25)
    paste(fr, rich(tuple(segs), 'lucky', size), x, y, scale=0.85 + 0.15 * sc, alpha=a)

def title(fr, s, t0, segs, y=130, size=78, t1=None, x=W / 2):
    cap(fr, s, t0, segs, y=y, size=size, t1=t1, x=x)

def word(fr, s, t0, text, x, y, col=WHITE, size=90, font_='lucky', rot=0, t1=None, grad=None):
    if s < t0 or (t1 is not None and s > t1 + 0.25): return
    sc, a = pop(s, t0, 0.3)
    if t1 is not None and s > t1: a *= 1 - prog(s, t1, 0.25)
    sp = rich(((text, col),), font_, size, grad=grad) if grad else txt(text, col, font_, size)
    paste(fr, sp, x, y, scale=sc, alpha=a, rot=rot)

def label(text, col=SOFT, size=30, w=650):
    return txt(text, col, 'fred', size, wght=w, sw=3)

@functools.lru_cache(maxsize=128)
def _pill(text, dot):
    return pill(text, dot=dot, size=26)

def ctx(fr, text, a=1.0, dot=GREEN):
    """étiquette de contexte en haut à gauche (« SELON PEOPLE MAKE GAMES », « RECONSTITUTION »…)"""
    sp = _pill(text, dot)
    paste(fr, sp, 34 + sp.width / 2, 62, alpha=a)

def src(fr, text, a=1.0):
    """ligne de source en bas à droite"""
    sp = txt(text, SOFT, 'fred', 24, wght=600, sw=3)
    paste(fr, sp, 1888 - sp.width / 2, 1046, alpha=a)

def stamp(fr, s, t0, text, x, y, col=(255, 90, 90), rot=-8, size=84):
    sc, a = pop(s, t0, 0.2)
    if a <= 0: return
    sp = txt(text, WHITE, 'lucky', size)
    w = sp.width + 70
    paste(fr, panel(w, int(size * 1.35), top=col, bot=shade(col, 0.7), r=18, lip=8), x, y + 6, scale=lerp(1.8, 1, sc), alpha=a, rot=rot)
    paste(fr, sp, x, y, scale=lerp(1.8, 1, sc), alpha=a, rot=rot)

def fmt(v, dec=0):
    s = f'{v:,.{dec}f}'.replace(',', ' ').replace('.', ',')
    return s

def counter(fr, s, t0, t1, value, dec=0, pre='', suf='', lab=None, x=W / 2, y=470, size=190,
            grad=((255, 245, 150), (255, 160, 15)), lab_col=WHITE, lab_size=58):
    sc, a = pop(s, t0 - 0.1, 0.3)
    if a <= 0: return
    v = value * e_out(prog(s, t0, max(0.3, t1 - t0)))
    dx, dy = shake_offset(s, t1)
    paste(fr, rich(((pre + fmt(v, dec) + suf, WHITE),), 'lucky', size, grad=grad), x + dx, y + dy, scale=sc, alpha=a)
    if lab:
        paste(fr, txt(lab, lab_col, 'lucky', lab_size), x, y + size * 0.78, scale=sc, alpha=a * prog(s, t1 - 0.2, 0.3))

def big(fr, s, t0, text, x=W / 2, y=500, size=200, grad=((255, 245, 150), (255, 160, 15)), shake=True, rot=0, t1=None):
    if s < t0 or (t1 is not None and s > t1 + 0.25): return
    sc, a = pop(s, t0, 0.32)
    if t1 is not None and s > t1: a *= 1 - prog(s, t1, 0.25)
    dx, dy = shake_offset(s, t0 + 0.05) if shake else (0, 0)
    paste(fr, rich(((text, WHITE),), 'lucky', size, grad=grad), x + dx, y + dy, scale=sc, alpha=a, rot=rot)

GOLDG = ((255, 245, 150), (255, 160, 15))
GREENG = ((180, 255, 170), (30, 200, 60))
REDG = ((255, 130, 120), (205, 20, 30))
BLUEG = ((170, 225, 255), (40, 120, 255))

def dark(fr, a, col=DARK):
    if a > 0.003: fr.alpha_composite(Image.new('RGBA', (W, H), col + (int(255 * clamp(a)),)))

def flash(fr, s, t0, d=0.25, k=150):
    f = 1 - prog(s, t0, d)
    if s >= t0 and f > 0: fr.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(k * f))))

def bigq(fr, s, t0, segs, size=120, y=520, dim=0.8):
    """fond assombri + grosse phrase (questions, « Mais attends »)"""
    if s < t0 - 0.05: return
    dark(fr, dim * prog(s, t0 - 0.05, 0.3))
    sc, a = pop(s, t0, 0.35)
    paste(fr, rich(tuple(segs), 'lucky', size), W / 2, y, scale=sc * (1 + 0.03 * max(0, s - t0)), alpha=a)

def plate(text, col=(255, 232, 100), col2=(250, 165, 20), size=64, padx=60):
    sp = txt(text, WHITE, 'lucky', size)
    return panel(sp.width + padx, int(size * 1.6), top=col, bot=col2, r=24, lip=10), sp

def date_plate(fr, s, t0, text, x=W / 2, y=170, size=64, col=(255, 232, 100), col2=(250, 165, 20)):
    sc, a = pop(s, t0, 0.3)
    if a <= 0: return
    pl, sp = plate(text, col, col2, size)
    paste(fr, pl, x, y + 4, scale=sc, alpha=a)
    paste(fr, sp, x, y - 2, scale=sc, alpha=a)

# ---------------------------------------------------------------- télés et extraits
@functools.lru_cache(maxsize=256)
def _list(d): return sorted(f for f in os.listdir(d) if f[0] != '.' and f.lower().endswith(('.jpg', '.png')))

def clip_dir(name, small):
    kind, n = name.split(':')
    if kind == 'clip': return f'{CLIPS_FR}/{n}_{"S" if small else "L"}', 16 / 9
    if kind == 'bank': return f'{BANK_FR}/{n}', 16 / 9
    if kind == 'arch': return f'{ARCH_FR}/{n}', 4 / 3
    raise ValueError(name)

def _placeholder(name):
    im = Image.new('RGBA', (1280, 720), (40, 40, 52, 255))
    paste(im, txt('EN ATTENTE : ' + name, WHITE, 'lilita', 60), 640, 360)
    return im.convert('RGB')

def clip_img(name, lt, small=False, speed=1.0, loop=True):
    d, _ = clip_dir(name, small)
    if os.environ.get('PREVIEW') and not (os.path.isdir(d) and os.listdir(d)):
        return _placeholder(name)
    fl = _list(d)
    i = int(max(0, lt) * 30 * speed)
    i = i % len(fl) if loop else min(i, len(fl) - 1)
    return Image.open(f'{d}/{fl[i]}').convert('RGB')

@functools.lru_cache(maxsize=24)
def tv_shell(w, h, small=False, night_=False):
    pad = 22 if small else 40
    top, bot = ((70, 76, 104), (40, 44, 68))
    sh = panel(w + 2 * pad, h + 2 * pad + (18 if small else 40), top=top, bot=bot, r=18 if small else 40, ow=4 if small else 7, lip=8 if small else 16)
    if not small:
        d = ImageDraw.Draw(sh)
        for i, c in enumerate([(255, 90, 90), (255, 210, 60), (60, 230, 90)]):
            x = sh.width - 64 - i * 42; y = sh.height - 46
            d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=c, outline=OUT, width=4)
    return sh, pad

@functools.lru_cache(maxsize=24)
def scr_mask(w, h, r):
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); return m

def tv(name, lt, w, small=None, zoom=1.0, speed=1.0, loop=True, sepia=False):
    small = (w <= 520) if small is None else small
    _, ar = clip_dir(name, small)
    h = int(w / ar)
    sh, pad = tv_shell(w, h, small)
    sh = sh.copy()
    im = clip_img(name, lt, small and name.startswith('clip:'), speed, loop)
    if zoom != 1.0:
        cw, ch = im.width / zoom, im.height / zoom
        im = im.crop(((im.width - cw) / 2, (im.height - ch) / 2, (im.width + cw) / 2, (im.height + ch) / 2))
    im = im.resize((w, h), Image.BILINEAR)
    if sepia:
        g = np.asarray(im.convert('L')).astype(np.float32)
        im = Image.fromarray(np.stack([g * 1.07, g * 0.92, g * 0.72], -1).clip(0, 255).astype(np.uint8))
    sh.paste(im, (pad, pad), scr_mask(w, h, 12 if small else 28))
    return sh

def full_clip(fr, name, lt, a=1.0, zoom=1.0, speed=1.0):
    """extrait plein écran (fond flouté + image), pour les respirations « tac tac tac »"""
    im = clip_img(name, lt, False, speed)
    z = 1.0 + 0.04 * min(lt, 4) * zoom
    sc = max(W / im.width, H / im.height) * z
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.BILINEAR).convert('RGBA')
    x, y = (W - im.width) // 2, (H - im.height) // 2
    if a < 0.997:
        im.putalpha(int(255 * a))
    _paste_clip(fr, im, x, y)

# ---------------------------------------------------------------- avatars
SKINS = [(255, 204, 51), (241, 194, 125), (141, 85, 36), (255, 220, 177), (224, 172, 105)]

@functools.lru_cache(maxsize=64)
def av(skin=SKIN, shirt=(30, 110, 230), pants=(70, 170, 60), k=40, hat=None, mood='smile', s=1.0):
    parts = avatar_parts(0, 0, 0, skin, shirt, pants, s)
    hz = 5.15 * s
    if hat == 'top':
        parts += [(0.25 * s, -0.25 * s, hz, 1.5 * s, 1.5 * s, 0.14 * s, (30, 30, 38), 'flat', False),
                  (0.5 * s, 0.0, hz + 0.14 * s, 1.0 * s, 1.0 * s, 0.95 * s, (30, 30, 38), 'flat', False)]
    elif hat == 'helmet':
        parts += [(0.3 * s, -0.2 * s, hz - 0.05, 1.4 * s, 1.4 * s, 0.4 * s, (250, 200, 40), 'flat', False)]
    elif hat == 'cap':
        parts += [(0.35 * s, -0.15 * s, hz - 0.05, 1.3 * s, 1.3 * s, 0.3 * s, (220, 50, 50), 'flat', False),
                  (0.35 * s, 1.1 * s, hz - 0.05, 1.3 * s, 0.55 * s, 0.1 * s, (190, 30, 40), 'flat', False)]
    elif hat == 'sparkle':
        parts += [(0.2 * s, -0.3 * s, hz - 0.05, 1.6 * s, 1.6 * s, 0.15 * s, (40, 120, 255), 'flat', False),
                  (0.45 * s, -0.05 * s, hz + 0.1 * s, 1.1 * s, 1.1 * s, 0.8 * s, (60, 150, 255), 'flat', False)]
    elif hat == 'hair':
        parts += [(0.35 * s, -0.15 * s, hz - 0.1, 1.3 * s, 1.3 * s, 0.32 * s, (90, 60, 40), 'flat', False)]
    w, h = int(k * 7.25 * max(1, s)), int(k * 9.2 * max(1, s))
    sp, heads = render_iso(parts, k, (w, h), (w * 0.51, h * 0.78), faces={(0.4 * s, -0.1 * s): mood})
    bb = sp.getbbox()
    return sp.crop(bb) if bb else sp

STYLE = {
    'joueur': dict(skin=SKIN, shirt=(30, 110, 230), pants=(70, 170, 60)),
    'createur': dict(skin=(224, 172, 105), shirt=(40, 40, 50), pants=(60, 70, 110)),
    'ado': dict(skin=(241, 194, 125), shirt=(255, 130, 30), pants=(40, 45, 70), hat='hair'),
    'enfant': dict(skin=(255, 220, 177), shirt=(60, 200, 120), pants=(40, 60, 140), hat='cap', s=0.8),
    'patron': dict(skin=(241, 194, 125), shirt=(30, 30, 40), pants=(30, 30, 40), hat='top'),
    'mineur': dict(skin=(224, 172, 105), shirt=(120, 90, 60), pants=(70, 60, 50), hat='helmet'),
    'parent': dict(skin=(141, 85, 36), shirt=(150, 70, 220), pants=(40, 40, 60), hat='hair'),
    'studio': dict(skin=(255, 220, 177), shirt=(250, 200, 40), pants=(30, 60, 140)),
    'pirate': dict(skin=(150, 150, 160), shirt=(25, 25, 30), pants=(25, 25, 30), hat='cap'),
}

def person(kind, k=40, mood='smile', **over):
    st = dict(STYLE[kind]); st.update(over)
    return av(k=k, mood=mood, **st)

def tag(fr, s, t0, text, x, y, col=WHITE, sub=None, sub_col=GREEN, size=56):
    sc, a = pop(s, t0, 0.3)
    if a <= 0: return
    paste(fr, txt(text, col, 'lucky', size), x, y, scale=sc, alpha=a)
    if sub: paste(fr, txt(sub, sub_col, 'fred', 30, wght=700), x, y - size * 0.95, scale=sc, alpha=a)

# ---------------------------------------------------------------- icônes (dessinées, style Roblox)
def _canvas(size, S=3):
    im = Image.new('RGBA', (size * S, size * S), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im), size * S

def _done(im, size): return im.resize((size, size), Image.LANCZOS)

@functools.lru_cache(maxsize=128)
def icon(name, size=150, col=None):
    im, d, s = _canvas(size)
    o = OUT; lw = int(s * 0.045)
    def R(x0, y0, x1, y1, f, r=0.06, w=lw): d.rounded_rectangle((x0 * s, y0 * s, x1 * s, y1 * s), int(r * s), fill=f, outline=o, width=w)
    def E(x0, y0, x1, y1, f, w=lw): d.ellipse((x0 * s, y0 * s, x1 * s, y1 * s), fill=f, outline=o, width=w)
    def P(pts, f, w=lw): d.polygon([(x * s, y * s) for x, y in pts], fill=f, outline=o, width=w)
    def L(pts, f, w=None): d.line([(x * s, y * s) for x, y in pts], fill=f, width=w or lw, joint='curve')
    def T(x, y, t, f=WHITE, sz=0.3, fn='lucky'): d.text((x * s, y * s), t, font=font(fn, int(sz * s)), anchor='mm', fill=f, stroke_width=int(s * 0.03), stroke_fill=o)
    if name == 'calc':
        R(.2, .08, .8, .92, (90, 100, 130)); R(.28, .16, .72, .36, (150, 255, 160), .03)
        for i in range(3):
            for j in range(3): R(.28 + i * .155, .44 + j * .155, .4 + i * .155, .55 + j * .155, (240, 240, 250), .03, int(lw * .7))
    elif name == 'lock':
        d.arc((.3 * s, .1 * s, .7 * s, .55 * s), 180, 360, fill=o, width=int(s * .13)); d.arc((.3 * s, .1 * s, .7 * s, .55 * s), 180, 360, fill=(190, 195, 210), width=int(s * .07))
        R(.2, .4, .8, .9, GOLD); E(.44, .55, .56, .67, o); R(.47, .62, .53, .78, o, .01, 1)
    elif name == 'wallet':
        R(.1, .25, .9, .85, (150, 90, 50)); R(.1, .25, .9, .42, (120, 70, 40)); R(.6, .48, .95, .68, (180, 110, 60)); E(.7, .53, .8, .63, GOLD)
        R(.22, .12, .62, .3, (90, 200, 100), .03)
    elif name == 'mega':
        P([(.12, .4), (.3, .4), (.72, .15), (.72, .85), (.3, .6), (.12, .6)], (255, 90, 90)); R(.2, .6, .32, .82, (230, 230, 240), .03)
        for k, a in enumerate((-.25, 0, .25)): L([(.8, .5 + a * .6), (.92, .5 + a * 1.1)], WHITE, int(s * .05))
    elif name == 'play':
        R(.08, .18, .92, .82, (255, 60, 60), .18); P([(.42, .35), (.42, .65), (.66, .5)], WHITE)
    elif name == 'file':
        P([(.22, .08), (.62, .08), (.8, .26), (.8, .92), (.22, .92)], (240, 244, 252)); P([(.62, .08), (.62, .26), (.8, .26)], (200, 206, 220))
        for k in range(4): L([(.32, .4 + k * .12), (.7, .4 + k * .12)], (150, 158, 180), int(s * .035))
    elif name == 'virus':
        for k in range(8):
            a = k * math.pi / 4; L([(.5 + .3 * math.cos(a), .5 + .3 * math.sin(a)), (.5 + .44 * math.cos(a), .5 + .44 * math.sin(a))], (200, 30, 40), int(s * .06))
            E(.5 + .44 * math.cos(a) - .05, .5 + .44 * math.sin(a) - .05, .5 + .44 * math.cos(a) + .05, .5 + .44 * math.sin(a) + .05, (255, 80, 80), int(lw * .6))
        R(.24, .24, .76, .76, (255, 70, 70), .1); E(.36, .38, .46, .5, o); E(.54, .38, .64, .5, o); L([(.38, .64), (.5, .58), (.62, .64)], o, int(s * .04))
    elif name == 'gear':
        for k in range(8):
            a = k * math.pi / 4
            P([(.5 + .3 * math.cos(a - .2), .5 + .3 * math.sin(a - .2)), (.5 + .46 * math.cos(a - .14), .5 + .46 * math.sin(a - .14)),
               (.5 + .46 * math.cos(a + .14), .5 + .46 * math.sin(a + .14)), (.5 + .3 * math.cos(a + .2), .5 + .3 * math.sin(a + .2))], (150, 160, 180))
        E(.16, .16, .84, .84, (170, 180, 200)); E(.36, .36, .64, .64, (60, 66, 90))
    elif name == 'tablet':
        R(.12, .1, .88, .9, (30, 32, 44), .08); R(.18, .16, .82, .8, (60, 110, 230), .03); E(.46, .83, .54, .88, (90, 95, 110), int(lw * .5))
    elif name == 'studio':
        R(.1, .3, .9, .92, (120, 170, 255)); P([(.06, .32), (.5, .08), (.94, .32)], (255, 100, 100))
        for i in range(3):
            for j in range(2): R(.18 + i * .24, .42 + j * .22, .34 + i * .24, .56 + j * .22, (255, 240, 150), .02, int(lw * .7))
    elif name == 'trophy':
        d.arc((.12 * s, .18 * s, .42 * s, .5 * s), 90, 270, fill=o, width=int(s * .06)); d.arc((.58 * s, .18 * s, .88 * s, .5 * s), 270, 90, fill=o, width=int(s * .06))
        P([(.25, .1), (.75, .1), (.68, .5), (.56, .6), (.44, .6), (.32, .5)], GOLD); R(.44, .58, .56, .76, GOLD_D, .01); R(.28, .76, .72, .9, (150, 90, 40))
    elif name == 'hat':
        E(.08, .62, .92, .86, (40, 110, 240)); R(.26, .2, .74, .74, (60, 150, 255), .05); R(.26, .56, .74, .66, (255, 230, 90), .01, int(lw * .7))
        for x, y in ((.36, .32), (.6, .42), (.45, .48), (.66, .26)): P([(x, y - .05), (x + .02, y - .01), (x + .06, y), (x + .02, y + .01), (x, y + .05), (x - .02, y + .01), (x - .06, y), (x - .02, y - .01)], WHITE, 1)
    elif name == 'crown':
        P([(.12, .75), (.12, .3), (.32, .5), (.5, .2), (.68, .5), (.88, .3), (.88, .75)], GOLD); R(.12, .7, .88, .84, GOLD_D, .02)
        for x in (.3, .5, .7): E(x - .05, .55, x + .05, .65, (255, 80, 80), int(lw * .6))
    elif name == 'sword':
        P([(.46, .06), (.54, .06), (.56, .62), (.44, .62)], (210, 220, 235)); R(.26, .6, .74, .7, GOLD_D, .02); R(.45, .7, .55, .88, (120, 70, 40), .02); E(.43, .86, .57, .96, GOLD)
    elif name == 'cal':
        R(.12, .16, .88, .9, WHITE); R(.12, .16, .88, .36, (255, 80, 80)); R(.28, .06, .36, .24, (90, 95, 110), .02); R(.64, .06, .72, .24, (90, 95, 110), .02)
        for i in range(4):
            for j in range(3): R(.2 + i * .16, .44 + j * .14, .3 + i * .16, .53 + j * .14, (210, 216, 230), .01, 1)
    elif name == 'bulb':
        E(.24, .08, .76, .6, (255, 230, 90)); R(.36, .58, .64, .76, (180, 185, 200), .02); R(.4, .76, .6, .86, (120, 125, 140), .02)
        L([(.42, .45), (.5, .3), (.58, .45)], (230, 150, 20), int(s * .035))
    elif name == 'warn':
        P([(.5, .08), (.94, .88), (.06, .88)], GOLD); R(.46, .34, .54, .66, o, .02, 1); E(.45, .71, .55, .81, o, 1)
    elif name == 'loupe':
        E(.12, .1, .64, .62, (170, 220, 255)); L([(.58, .58), (.88, .88)], (120, 70, 40), int(s * .12))
    elif name == 'board':
        R(.06, .14, .94, .74, (40, 110, 70)); R(.06, .14, .94, .74, None, .04); L([(.2, .34), (.5, .34)], WHITE, int(s * .03)); L([(.2, .48), (.7, .48)], WHITE, int(s * .03))
        R(.06, .74, .94, .8, (150, 100, 60), .01); L([(.3, .8), (.22, .96)], o); L([(.7, .8), (.78, .96)], o)
    elif name == 'clock':
        E(.1, .1, .9, .9, WHITE); L([(.5, .5), (.5, .24)], o, int(s * .05)); L([(.5, .5), (.68, .6)], o, int(s * .05))
    elif name == 'idcard':
        R(.06, .2, .94, .8, (230, 236, 250)); E(.14, .32, .4, .6, (255, 204, 51)); L([(.5, .38), (.84, .38)], (120, 130, 160), int(s * .04)); L([(.5, .52), (.78, .52)], (160, 168, 190), int(s * .04))
        R(.14, .64, .84, .72, (60, 200, 120), .02, 1)
    elif name == 'chart':
        R(.08, .1, .92, .9, WHITE, .05)
        for i, h in enumerate((.3, .5, .4, .7)): R(.18 + i * .18, .82 - h, .3 + i * .18, .82, (60, 170, 255), .02, int(lw * .7))
        L([(.18, .6), (.4, .42), (.58, .5), (.84, .2)], GOLD, int(s * .05))
    elif name == 'down':
        R(.08, .1, .92, .9, WHITE, .05); L([(.16, .24), (.38, .38), (.52, .32), (.84, .76)], (230, 40, 50), int(s * .06)); P([(.74, .78), (.9, .82), (.88, .64)], (230, 40, 50), 1)
    elif name == 'house':
        P([(.08, .46), (.5, .1), (.92, .46)], (255, 100, 100)); R(.18, .44, .82, .9, (250, 230, 180), .02); R(.42, .62, .58, .9, (150, 100, 60), .02)
    elif name == 'rocket':
        P([(.5, .05), (.68, .3), (.68, .7), (.32, .7), (.32, .3)], (235, 240, 250)); E(.42, .3, .58, .46, (90, 180, 255))
        P([(.32, .5), (.16, .74), (.32, .7)], (255, 80, 80)); P([(.68, .5), (.84, .74), (.68, .7)], (255, 80, 80)); P([(.4, .7), (.5, .94), (.6, .7)], (255, 180, 40))
    elif name == 'cart':
        L([(.06, .18), (.2, .18), (.3, .66), (.8, .66)], o, int(s * .06)); P([(.22, .26), (.9, .26), (.82, .56), (.28, .56)], (90, 200, 255)); E(.28, .72, .4, .84, (90, 95, 110)); E(.68, .72, .8, .84, (90, 95, 110))
    elif name == 'bank':
        P([(.06, .34), (.5, .08), (.94, .34)], (220, 225, 240)); R(.1, .82, .9, .92, (200, 206, 222), .01)
        for i in range(4): R(.16 + i * .2, .38, .26 + i * .2, .8, (235, 238, 248), .01, int(lw * .7))
    elif name == 'law':
        R(.18, .06, .82, .94, (250, 246, 230), .03)
        for k in range(5): L([(.28, .2 + k * .1), (.72, .2 + k * .1)], (150, 140, 120), int(s * .03))
        E(.52, .66, .78, .92, (220, 50, 50)); T(.65, .79, '!', WHITE, .2)
    elif name == 'pick':
        d.arc((.1 * s, .08 * s, .9 * s, .6 * s), 200, 340, fill=o, width=int(s * .14)); d.arc((.1 * s, .08 * s, .9 * s, .6 * s), 200, 340, fill=(180, 186, 200), width=int(s * .08))
        R(.45, .18, .55, .92, (150, 100, 60), .02)
    elif name == 'jeton':
        E(.08, .08, .92, .92, (200, 160, 90)); E(.2, .2, .8, .8, (220, 180, 110)); T(.5, .5, 'C°', (120, 80, 30), .3)
    elif name == 'people':
        for i, (x, c) in enumerate(((.25, (255, 120, 120)), (.75, (120, 180, 255)), (.5, (120, 220, 120)))):
            E(x - .13, .14 + (i == 2) * .1, x + .13, .4 + (i == 2) * .1, SKIN); R(x - .19, .42 + (i == 2) * .1, x + .19, .86, c, .08)
    elif name == 'ban':
        E(.08, .08, .92, .92, (255, 70, 70)); L([(.22, .22), (.78, .78)], WHITE, int(s * .1))
    elif name == 'robux':
        return coin(size)
    elif name == 'dollar':
        R(.06, .24, .94, .76, (90, 200, 110), .08); E(.36, .3, .64, .7, (150, 235, 150)); T(.5, .5, '$', WHITE, .34)
    elif name == 'pie':
        E(.08, .08, .92, .92, (60, 200, 90)); d.pieslice((.08 * s, .08 * s, .92 * s, .92 * s), -90, 18, fill=(255, 80, 80), outline=o, width=lw)
    elif name == 'shield':
        P([(.5, .06), (.88, .2), (.84, .58), (.5, .94), (.16, .58), (.12, .2)], (90, 170, 255)); L([(.34, .5), (.46, .62), (.68, .36)], WHITE, int(s * .07))
    elif name == 'server':
        for k in range(3): R(.14, .1 + k * .28, .86, .32 + k * .28, (110, 120, 150), .04); E(.68, .17 + k * .28, .76, .25 + k * .28, GREEN, 1)
    elif name == 'cloche':
        P([(.5, .1), (.74, .3), (.78, .66), (.88, .76), (.12, .76), (.22, .66), (.26, .3)], GOLD); E(.42, .74, .58, .9, GOLD_D)
    elif name == 'comment':
        R(.08, .12, .92, .7, WHITE, .12); P([(.24, .68), (.24, .9), (.46, .68)], WHITE);
        for k in range(3): E(.3 + k * .16, .36, .38 + k * .16, .44, (120, 130, 160), 1)
    elif name == 'question':
        E(.08, .08, .92, .92, (120, 90, 255)); T(.5, .52, '?', WHITE, .6)
    elif name == 'flop':
        R(.1, .1, .9, .9, WHITE, .05); L([(.16, .7), (.3, .26), (.44, .74), (.84, .78)], (230, 40, 50), int(s * .06))
    elif name == 'loop':
        d.arc((.14 * s, .14 * s, .86 * s, .86 * s), 30, 330, fill=o, width=int(s * .16)); d.arc((.14 * s, .14 * s, .86 * s, .86 * s), 30, 330, fill=(90, 220, 120), width=int(s * .1))
        P([(.78, .36), (.98, .44), (.86, .62)], (90, 220, 120))
    elif name == 'cursor':
        P([(.2, .06), (.2, .84), (.38, .66), (.52, .96), (.64, .9), (.5, .6), (.78, .6)], WHITE)
    elif name == 'globe':
        E(.08, .08, .92, .92, (80, 160, 255)); P([(.3, .2), (.5, .3), (.44, .5), (.24, .46)], (90, 210, 100), int(lw * .6)); P([(.56, .56), (.78, .5), (.74, .78), (.58, .76)], (90, 210, 100), int(lw * .6))
    elif name == 'pin':
        P([(.5, .94), (.2, .46), (.8, .46)], (255, 70, 70)); E(.18, .08, .82, .7, (255, 70, 70)); E(.38, .26, .62, .5, WHITE)
    else:
        raise KeyError(name)
    return _done(im, size)

@functools.lru_cache(maxsize=128)
def icard(name, title_, sub=None, col=(60, 170, 255), w=420, h=420, isz=190, tsize=46):
    """carte « objet d'inventaire » : icône dans une case colorée + titre en dessous"""
    im = Image.new('RGBA', (w, h + 14), (0, 0, 0, 0))
    im.alpha_composite(panel(w, h, top=(58, 66, 100), bot=(34, 40, 66), r=30, ow=5, lip=12), (0, 0))
    box = panel(isz + 50, isz + 40, top=shade(col, 1.15), bot=shade(col, 0.8), r=26, ow=5, lip=8)
    paste(im, box, w / 2, 34 + (isz + 48) / 2)
    paste(im, icon(name, isz), w / 2, 34 + (isz + 40) / 2)
    yt = 34 + isz + 40 + 18
    tl = title_.split('\n')
    for n, line in enumerate(tl):
        sp = txt(line, WHITE, 'lucky', tsize)
        sc = min(1.0, (w - 30) / sp.width)
        paste(im, sp, w / 2, yt + 26 + n * tsize * 1.05, scale=sc)
    if sub:
        sp = txt(sub, GOLD, 'fred', 28, wght=700, sw=3)
        paste(im, sp, w / 2, h - 28, scale=min(1.0, (w - 30) / sp.width))
    return im

def cards(fr, s, items, y=520, w=420, h=420, gap=40, isz=190, tsize=46, active=None):
    """items : [(t0, icône, titre, sous-titre, couleur)] — les cartes arrivent l'une après l'autre"""
    n = len(items)
    tot = n * w + (n - 1) * gap
    for i, (t0, ic, ti, su, col) in enumerate(items):
        sc, a = pop(s, t0, 0.35)
        if a <= 0: continue
        x = W / 2 - tot / 2 + w / 2 + i * (w + gap)
        hl = 1.0 if active is None or active(i) else 0.6
        paste(fr, icard(ic, ti, su, col, w, h, isz, tsize), x, y, scale=sc * (1.04 if active and active(i) else 1.0), alpha=a * hl)

# ---------------------------------------------------------------- graphiques
def hbars(fr, s, items, x0=520, y0=380, bw=1100, bh=110, gap=60, unit='%', vmax=100.0, dec=0):
    """items : [(t0, libellé, valeur, couleur)] barres horizontales qui se remplissent"""
    for i, (t0, lab, v, col) in enumerate(items):
        sc, a = pop(s, t0, 0.3)
        if a <= 0: continue
        y = y0 + i * (bh + gap)
        paste(fr, txt(lab, WHITE, 'lucky', 54), x0 - 30 - txt(lab, WHITE, 'lucky', 54).width / 2, y, alpha=a)
        paste(fr, glass(bw + 20, bh + 20, r=30), x0 + bw / 2, y, alpha=a)
        k = e_out(prog(s, t0 + 0.1, 0.8))
        fw = int(bw * v / vmax * k)
        if fw > 40:
            paste(fr, panel(fw, bh - 14, top=shade(col, 1.15), bot=shade(col, 0.8), r=26, ow=5, lip=0), x0 + fw / 2, y)
        paste(fr, txt(fmt(v * k, dec) + ' ' + unit, WHITE, 'lucky', 60), x0 + max(fw, 60) + 110, y, alpha=a)

def linechart(fr, s, t0, dur, pts, box=(400, 300, 1600, 800), col=GREEN, wdt=14, a=1.0, dot=True):
    """pts : valeurs 0..1 régulièrement espacées ; la ligne se dessine pendant dur"""
    x0, y0, x1, y1 = box
    k = e_inout(prog(s, t0, dur))
    if k <= 0: return
    n = len(pts) - 1
    xy = [(x0 + (x1 - x0) * i / n, y1 - (y1 - y0) * v) for i, v in enumerate(pts)]
    upto = k * n
    m = int(upto)
    path = xy[:m + 1]
    if m < n:
        f = upto - m
        path.append((lerp(xy[m][0], xy[m + 1][0], f), lerp(xy[m][1], xy[m + 1][1], f)))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if len(path) > 1:
        d.line(path, fill=OUT + (255,), width=wdt + 10, joint='curve')
        d.line(path, fill=col + (255,), width=wdt, joint='curve')
        if dot:
            px, py = path[-1]
            d.ellipse((px - 18, py - 18, px + 18, py + 18), fill=WHITE, outline=OUT, width=5)
    if a < 1: lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a)))
    fr.alpha_composite(lay)
    return path[-1]

def chart_frame(fr, s, t0, box=(400, 300, 1600, 800), xl=None, yl=None, a=1.0):
    sc, al = pop(s, t0, 0.3)
    if al <= 0: return
    x0, y0, x1, y1 = box
    paste(fr, glass(x1 - x0 + 120, y1 - y0 + 120, r=34), (x0 + x1) / 2, (y0 + y1) / 2, alpha=al * a)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(5):
        y = y0 + (y1 - y0) * i / 4
        d.line([(x0, y), (x1, y)], fill=(255, 255, 255, 40), width=2)
    d.line([(x0, y1), (x1, y1)], fill=(255, 255, 255, 160), width=4)
    lay.putalpha(lay.getchannel('A').point(lambda v: int(v * al * a)))
    fr.alpha_composite(lay)
    if xl: paste(fr, txt(xl, SOFT, 'fred', 30, wght=650, sw=3), (x0 + x1) / 2, y1 + 40, alpha=al * a)
    if yl: paste(fr, txt(yl, SOFT, 'fred', 30, wght=650, sw=3), x0 + txt(yl, SOFT, 'fred', 30, wght=650, sw=3).width / 2, y0 - 40, alpha=al * a)

def progress(fr, s, t0, frac, x=W / 2, y=560, w=1200, h=96, col=GREEN, mark=None, mark_lab=None, lab=None, t_fill=0.8, frac0=0.0):
    sc, a = pop(s, t0, 0.3)
    if a <= 0: return
    paste(fr, glass(w + 24, h + 24, r=(h + 24) // 2), x, y, alpha=a)
    k = e_out(prog(s, t0 + 0.15, t_fill))
    f = lerp(frac0, frac, k)
    fw = int(w * f)
    if fw > h * 0.6:
        bar = Image.new('RGBA', (fw, h), (0, 0, 0, 0))
        ImageDraw.Draw(bar).rounded_rectangle((0, 0, fw - 1, h - 1), h // 2, fill=col, outline=OUT, width=5)
        paste(fr, bar, x - w / 2 + fw / 2, y, alpha=a)
    if mark is not None:
        mx = x - w / 2 + w * mark
        paste(fr, panel(14, h + 70, top=WHITE, bot=(210, 215, 230), r=6, ow=4, lip=0, shine=False), mx, y, alpha=a)
        if mark_lab: paste(fr, txt(mark_lab, WHITE, 'lucky', 44), mx, y - h / 2 - 70, alpha=a)
    if lab: paste(fr, txt(lab, SOFT, 'fred', 34, wght=700, sw=3), x, y + h / 2 + 50, alpha=a)
    return f

# ---------------------------------------------------------------- cartes « document »
@functools.lru_cache(maxsize=32)
def browser(w, h, addr, head, lines, foot=None, col=(40, 120, 255)):
    im = Image.new('RGBA', (w, h + 16), (0, 0, 0, 0))
    im.alpha_composite(panel(w, h, top=(245, 247, 252), bot=(225, 230, 242), r=26, ow=6, lip=12, shine=False), (0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, w - 7, 70), 20, fill=(208, 214, 230))
    for i, c in enumerate([(255, 90, 90), (255, 200, 60), (60, 210, 90)]):
        d.ellipse((30 + i * 36 - 10, 38 - 10, 30 + i * 36 + 10, 38 + 10), fill=c, outline=OUT, width=3)
    d.rounded_rectangle((150, 18, w - 40, 58), 18, fill=WHITE, outline=(170, 178, 200), width=2)
    d.text((176, 38), addr, font=font('fred', 26, 600), anchor='lm', fill=(90, 98, 120))
    d.rounded_rectangle((40, 100, w - 40, 210), 18, fill=col)
    d.text((w / 2, 155), head, font=font('lucky', 56), anchor='mm', fill=WHITE, stroke_width=4, stroke_fill=OUT)
    y = 260
    for ln in lines:
        d.text((w / 2, y), ln, font=font('fred', 44, 700), anchor='mm', fill=(30, 36, 60)); y += 66
    if foot:
        d.rounded_rectangle((w / 2 - 230, h - 120, w / 2 + 230, h - 40), 24, fill=(60, 210, 90), outline=OUT, width=4)
        d.text((w / 2, h - 80), foot, font=font('lucky', 40), anchor='mm', fill=WHITE, stroke_width=3, stroke_fill=OUT)
    return im

@functools.lru_cache(maxsize=32)
def press(media, date, lines, w=1100, col=(220, 40, 50)):
    """carte d'article en français (nom du média + date, aucun logo ni photo)"""
    h = 200 + 74 * len(lines)
    im = Image.new('RGBA', (w, h + 16), (0, 0, 0, 0))
    im.alpha_composite(panel(w, h, top=(250, 250, 252), bot=(232, 236, 244), r=22, ow=6, lip=12, shine=False), (0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, w - 7, 96), 18, fill=col)
    d.text((40, 52), media, font=font('lucky', 50), anchor='lm', fill=WHITE, stroke_width=3, stroke_fill=OUT)
    d.text((w - 40, 52), date, font=font('fred', 34, 700), anchor='rm', fill=WHITE)
    y = 150
    for ln in lines:
        d.text((40, y), ln, font=font('fred', 52, 700), anchor='lm', fill=(25, 28, 40)); y += 74
    return im

@functools.lru_cache(maxsize=16)
def bubble(text, w=None, col=WHITE, tcol=(25, 28, 40), size=44, tail='left'):
    f = font('fred', size, 700)
    lines = text.split('\n')
    tw = max(f.getlength(l) for l in lines)
    w = w or int(tw + 80); h = int(len(lines) * size * 1.3 + 60)
    im = Image.new('RGBA', (w, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    tx = 60 if tail == 'left' else w - 60
    d.polygon([(tx - 20, h - 10), (tx + 20, h - 10), (tx - 30 if tail == 'left' else tx + 30, h + 34)], fill=col, outline=OUT)
    d.rounded_rectangle((3, 3, w - 4, h - 4), 30, fill=col, outline=OUT, width=5)
    d.polygon([(tx - 17, h - 12), (tx + 17, h - 12), (tx - 26 if tail == 'left' else tx + 26, h + 28)], fill=col)
    for i, l in enumerate(lines):
        d.text((w / 2, 30 + size * 0.65 + i * size * 1.3), l, font=f, anchor='mm', fill=tcol)
    return im

def coins_rain(fr, s, t0, n=40, seed=5, dur=4.0, x0=300, x1=1880, a=1.0):
    rnd = random.Random(seed)
    for i in range(n):
        x = rnd.uniform(x0, x1); sp = rnd.uniform(380, 620); st = t0 + rnd.uniform(0, dur)
        y = -80 + (s - st) * sp
        if s < st or y > 1150: continue
        sq = abs(math.cos((s - st) * rnd.uniform(4, 8) + i))
        c = coin(100); c = c.resize((max(4, int(c.width * sq)), c.height), Image.BILINEAR)
        paste(fr, c, x, y, scale=rnd.uniform(0.45, 0.8), alpha=a)

def coin_flow(fr, s, t0, a_xy, b_xy, n=8, dur=0.8, step=0.1, arc=200, size=90, sc0=0.8, sc1=0.5):
    for i in range(n):
        u = prog(s, t0 + i * step, dur)
        if 0 < u < 1:
            e = e_inout(u)
            paste(fr, coin(size), lerp(a_xy[0], b_xy[0], e), lerp(a_xy[1], b_xy[1], e) - arc * math.sin(u * math.pi), scale=lerp(sc0, sc1, u))

def arrow_to(fr, s, t0, x, y, rot=0, col=WHITE, w=200, h=110):
    sc = e_back(prog(s, t0, 0.35))
    if sc > 0: paste(fr, arrow(w, h, col), x, y, scale=sc, rot=rot)

def cross(fr, s, t0, x, y, w=420, rot=-12):
    k = e_out(prog(s, t0, 0.22))
    if k <= 0: return
    bw = int(w * k)
    if bw > 10:
        paste(fr, panel(bw, 30, top=(255, 80, 80), bot=(210, 30, 40), r=14, ow=4, lip=0, shine=False), x - w / 2 + bw / 2, y, rot=rot)

def chap_num(fr, s, t0, n, total=4, label=None):
    """grand numéro d'étape d'une histoire (1, 2, 3, 4)"""
    sc, a = pop(s, t0, 0.3)
    if a <= 0: return
    dark(fr, 0.55 * a)
    paste(fr, panel(300, 300, top=(255, 232, 100), bot=(250, 165, 20), r=60, lip=18), W / 2, 470, scale=sc, alpha=a, rot=-4)
    paste(fr, txt(str(n), WHITE, 'lucky', 230), W / 2, 462, scale=sc, alpha=a, rot=-4)
    for i in range(total):
        c = GREEN if i < n else (90, 96, 120)
        paste(fr, panel(70, 22, top=c, bot=shade(c, 0.7), r=10, ow=3, lip=4, shine=False), W / 2 - (total - 1) * 45 + i * 90, 700, alpha=a)
    if label: paste(fr, txt(label, WHITE, 'lucky', 60), W / 2, 790, scale=sc, alpha=a)
