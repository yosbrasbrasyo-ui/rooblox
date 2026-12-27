# preview.py — extrait de validation du style « Redpoull × Roblox »
#   accroche → INTRO_1 VERT → 3 quêtes → PARTIE 1 → (saut) → calcul 10 $ → 2,13 $
# Commandes :
#   python3 preview.py stills A 1.0,5.0,... dossier_sortie
#   python3 preview.py video A debut_frame fin_frame sortie.mp4
#   python3 preview.py audio A sortie.wav
#   python3 preview.py info
import sys, os, json, math, random, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rbx import *
from rbx import _paste_clip
import sfx

SCR = '/tmp/claude-0/s/493166595728/scratchpad/prev'
OV = SCR + '/ov'
ASSETS = os.path.join(HERE, 'assets')
TIM = json.load(open(os.environ.get('TIMING', SCR + '/timing.json'), encoding='utf-8'))
VOICE_GAIN_DB = float(TIM.get('_voice_gain_db', 0.0))

def D(i): return TIM[i]['to'] - TIM[i]['ss']

# ---------------- minutage ----------------
def build_times():
    T = {}
    # Segment A : accroche
    gaps = [('h1', 0.6), ('h2', 0.3), ('h3', 0.08), ('h4', 0.55), ('h5', 0.35), ('h6', 0.5), ('h7', 0.7), ('h8', 0.4)]
    t = 0.0
    prev = None
    for i, g in gaps:
        t = (0 if prev is None else T[prev] + D(prev)) + g
        T[i] = t; prev = i
    T['A_end'] = T['h8'] + D('h8') + 1.6
    # Segment B : programme + chapitre + calcul
    gaps = [('p1', 0.45), ('p2', 0.3), ('p3', 0.3), ('p4', 0.3), ('p5', 0.45)]
    prev = None
    for i, g in gaps:
        T[i] = (0 if prev is None else T[prev] + D(prev)) + g; prev = i
    T['chap'] = T['p5'] + D('p5') + 0.5
    T['slate'] = T['chap'] + 3.0
    calc = [('c1', 0.45), ('c2', 0.3), ('c3', 0.4), ('c4', 0.45), ('c5', 0.25), ('c6', 0.4), ('c7', 0.5),
            ('c8', 0.35), ('c9', 0.4), ('c10', 0.5), ('c11', 1.1), ('c12', 0.55)]
    prev = None
    for i, g in calc:
        T[i] = (T['slate'] + 1.7 if prev is None else T[prev] + D(prev)) + g; prev = i
    T['B_end'] = T['c12'] + D('c12') + 3.0
    return T

T = build_times()
END = {'A': T['A_end'], 'B': T['B_end']}
ORDER = {'A': ['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'h7', 'h8'],
         'B': ['p1', 'p2', 'p3', 'p4', 'p5', 'c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7', 'c8', 'c9', 'c10', 'c11', 'c12']}

def cue(i, frag, frac=0.5):
    """Instant absolu où un mot est prononcé dans la phrase i (repli : une fraction de la phrase)."""
    for w, rt in TIM[i].get('words', []):
        if frag.lower() in w.lower():
            return T[i] + rt
    return T[i] + D(i) * frac

def prix_t():
    """instant où le prix 2,13 $ tombe : juste à la fin de « ça donne » (pas d'attente)"""
    return cue('c10', 'donne') + 0.3

# réactions du pack (remplacent l'avatar-coin pendant 2,2 s)
REACT = {'A': [(lambda: T['h8'] + 0.15, '08_reaction_choc')],
         'B': [(lambda: T['c12'] + D('c12') + 0.2, '10_reaction_wow')]}

# ---------------- éléments de décor ----------------
@functools.lru_cache(None)
def garden():
    parts = [(0, 0, 0, 12, 12, 1, GRASS, 'base')]
    for r in range(4):
        y = 1.2 + r * 2.7
        parts.append((1, y, 1, 10, 1.6, 0.35, DIRT, 'soil', False))
        for c in range(6):
            x = 1.4 + c * 1.6
            parts.append((x, y + 0.5, 1.35, 0.55, 0.55, 0.75, (255, 140, 30), 'carrot', False))
            parts.append((x + 0.12, y + 0.62, 2.1, 0.3, 0.3, 0.45, (70, 200, 60), 'leaf', False))
    parts.append((10.6, 10.4, 1, 1, 1, 0.8, (180, 120, 70), 'crate'))
    sp, _ = render_iso(parts, 34, (900, 640), (450, 90))
    return sp

CROWD_STYLES = [((255, 204, 51), (30, 110, 230), (70, 170, 60)), ((241, 194, 125), (220, 50, 50), (40, 40, 60)),
                ((141, 85, 36), (250, 200, 40), (30, 60, 140)), ((255, 220, 177), (40, 180, 120), (60, 60, 60)),
                ((224, 172, 105), (150, 70, 220), (230, 230, 230)), ((255, 204, 51), (255, 120, 20), (20, 120, 200))]

@functools.lru_cache(None)
def mini_avatar(v):
    skin, shirt, pants = CROWD_STYLES[v]
    sp, _ = render_iso(avatar_parts(0, 0, 0, skin, shirt, pants), 13, (110, 130), (55, 100), ow=2)
    return sp

@functools.lru_cache(None)
def crowd():
    rnd = random.Random(11)
    out = []
    for i in range(120):
        y = rnd.uniform(705, 1050)
        x = rnd.uniform(330, 1900)
        if 760 < x < 1460 and y < 800: continue   # derrière l'île
        out.append((x, y, rnd.randrange(6), rnd.random()))
    out.sort(key=lambda p: p[1])
    return out

@functools.lru_cache(None)
def room():
    wood = (190, 138, 88)
    parts = [(0, 0, 0, 7, 6, 1, wood, 'floor'),
             (0, 0, 1, 7, 0.4, 3.4, (110, 160, 225), 'wall', False),
             (0, 0.4, 1, 0.4, 5.6, 3.4, (95, 145, 210), 'wall', False),
             (3.2, 0.5, 1, 2.8, 1.4, 1.1, (120, 80, 50), 'desk'),
             (3.6, 0.75, 2.1, 1.8, 0.25, 1.1, (30, 34, 50), 'screen', False),
             (4.2, 2.3, 1, 1, 1, 0.7, (220, 60, 60), 'chair')]
    parts += avatar_parts(1.5, 2.4, 1, (224, 172, 105), (255, 130, 30), (40, 45, 70), 1.0)
    sp, heads = render_iso(parts, 44, (760, 700), (380, 170))
    # écran allumé (vert Redpoull) sur la face avant du moniteur
    d = ImageDraw.Draw(sp)
    iso = Iso(44, 380, 170)
    P = iso.P
    scr = [P(3.72, 1.0, 2.25), P(5.28, 1.0, 2.25), P(5.28, 1.0, 3.08), P(3.72, 1.0, 3.08)]
    d.polygon(scr, fill=(60, 255, 120), outline=OUT, width=2)
    return sp, heads[0]

@functools.lru_cache(None)
def noob():
    sp, heads = render_iso(avatar_parts(0, 0, 0), 58, (420, 520), (215, 410))
    return sp, heads[0]

@functools.lru_cache(None)
def creator_av():
    sp, heads = render_iso(avatar_parts(0, 0, 0, (224, 172, 105), (40, 40, 50), (60, 70, 110)), 40, (300, 380), (150, 290))
    return sp

@functools.lru_cache(None)
def chest():
    parts = [(0, 0, 0, 2, 1.4, 1.0, (230, 160, 30), 'flat', False), (0, 0, 1.0, 2, 1.4, 0.55, (250, 200, 60), 'flat', False),
             (0.8, 1.4, 0.6, 0.4, 0.08, 0.5, (120, 120, 130), 'flat', False)]
    sp, _ = render_iso(parts, 60, (300, 260), (150, 140))
    return sp

@functools.lru_cache(None)
def tower(cracked=True):
    parts = []
    for z in range(5):
        parts.append((0, 0, z, 1.6, 1.6, 1, (240, 70, 70) if z % 2 else (250, 110, 90), 'blk'))
    sp, _ = render_iso(parts, 22, (110, 170), (55, 140))
    if cracked:
        d = ImageDraw.Draw(sp)
        d.line([(50, 40), (62, 70), (48, 95), (66, 130)], fill=OUT, width=4)
    return sp

@functools.lru_cache(None)
def chart_icon():
    im = Image.new('RGBA', (110, 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, h in enumerate([30, 52, 40, 78]):
        d.rounded_rectangle((12 + i * 23, 95 - h, 30 + i * 23, 95), 4, fill=(60, 200, 255), outline=OUT, width=3)
    d.line([(14, 70), (40, 48), (60, 58), (98, 18)], fill=GOLD, width=7)
    return im

@functools.lru_cache(None)
def phone():
    w, h = 330, 640
    S = 2
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), 50 * S, fill=(24, 26, 36), outline=OUT, width=6 * S)
    g = vgrad((w - 36) * S, (h - 60) * S, (40, 60, 120), (20, 24, 50))
    m = Image.new('L', g.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, g.width - 1, g.height - 1), 34 * S, fill=255)
    im.paste(g, (18 * S, 30 * S), m)
    d.rounded_rectangle((w * S / 2 - 50 * S, 12 * S, w * S / 2 + 50 * S, 24 * S), 6 * S, fill=(10, 10, 14))
    im = im.resize((w, h), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    f = font('lucky', 40)
    d.text((w / 2, 100), 'BOUTIQUE', font=f, anchor='mm', fill=WHITE, stroke_width=3, stroke_fill=OUT)
    paste(im, coin(110), w / 2, 230)
    d.text((w / 2, 340), '800 R$', font=font('lucky', 64), anchor='mm', fill=GOLD, stroke_width=4, stroke_fill=OUT)
    bt = panel(230, 74, top=(90, 240, 110), bot=(30, 180, 60), r=18, ow=4, lip=8)
    paste(im, bt, w / 2, 440)
    ImageDraw.Draw(im).text((w / 2, 436), '9,99 $', font=font('lucky', 46), anchor='mm', fill=WHITE, stroke_width=3, stroke_fill=(10, 90, 30))
    return im

@functools.lru_cache(None)
def blurred_bg():
    b = bg_frame(0).filter(ImageFilter.GaussianBlur(14))
    dark = Image.new('RGBA', b.size, (8, 12, 30, 150))
    b.alpha_composite(dark)
    return b

@functools.lru_cache(None)
def logo():
    lg = Image.open(os.path.join(ASSETS, 'logo.webp')).convert('RGBA').resize((78, 78), Image.LANCZOS)
    m = Image.new('L', (78, 78), 0); ImageDraw.Draw(m).ellipse((0, 0, 77, 77), fill=255)
    lg.putalpha(Image.fromarray(np.minimum(np.array(lg.getchannel('A')), np.array(m))))
    return lg

@functools.lru_cache(None)
def ov_frames(name):
    d = os.path.join(OV, name)
    return [Image.open(os.path.join(d, f)).convert('RGBA') for f in sorted(os.listdir(d))]

def quest_row(n, title, icon, col):
    w, h = 1000, 132
    im = Image.new('RGBA', (w, h + 14), (0, 0, 0, 0))
    im.alpha_composite(panel(w, h, top=(52, 60, 92), bot=(34, 40, 66), r=22, ow=5, lip=10), (0, 0))
    ic = panel(108, 108, top=shade(col, 1.15), bot=shade(col, 0.85), r=18, ow=4, lip=6)
    im.alpha_composite(ic, (14, 9))
    paste(im, icon, 68, 62, scale=min(1.0, 92 / max(icon.width, icon.height)))
    d = ImageDraw.Draw(im)
    d.text((148, 40), f'QUÊTE {n}', font=font('fred', 30, 700), anchor='lm', fill=GOLD)
    d.text((146, 92), title, font=font('lucky', 54), anchor='lm', fill=WHITE, stroke_width=4, stroke_fill=OUT)
    pb = panel(150, 52, top=(70, 76, 100), bot=(50, 56, 80), r=26, ow=4, lip=5, shine=False)
    im.alpha_composite(pb, (w - 180, 38))
    d.text((w - 105, 63), '0 / 1', font=font('fred', 32, 700), anchor='mm', fill=WHITE)
    return im

# ---------------- dessin de base ----------------
def caption(fr, t, t0, segs, y=985, size=70, t1=None):
    if t < t0 or (t1 is not None and t > t1 + 0.25): return
    s, a = pop(t, t0, 0.3)
    if t1 is not None and t > t1:
        a *= 1 - prog(t, t1, 0.25)
    paste(fr, rich(tuple(segs), 'lucky', size), 1080, y, scale=0.85 + 0.15 * s, alpha=a)

def top_title(fr, t, t0, segs, y=95, size=66, t1=None):
    caption(fr, t, t0, segs, y=y, size=size, t1=t1)

def overlays(fr, seg, t):
    # avatar Redpoull (coin) ou réaction du pack
    cur = None
    for tf, name in REACT[seg]:
        t0 = tf()
        if t0 <= t < t0 + 66 / 30:
            cur = ov_frames(name)[min(65, int((t - t0) * 30))]
    if cur is None:
        fl = ov_frames('05_avatar_parle_coin_boucle')
        cur = fl[int(t * 30) % len(fl)]
    _paste_clip(fr, cur, -4, 730)
    fr.alpha_composite(logo(), (W - 78 - 30, 28))

# ---------------- SEGMENT A : accroche ----------------
def frame_A(t):
    fr = bg_frame(t)
    t4 = T['h4'] - 0.05
    if t < t4 + 0.02:
        # --- jardin record ---
        tg = T['h2'] - 0.12                      # le jardin n'arrive qu'après « JUIN 2025 » (seul à l'écran)
        gs, ga = pop(t, tg, 0.55)
        if ga <= 0: ga = 0.0
        gy = 610 + (1 - ga) * 260
        cr = crowd()
        n_vis = 0
        tc0, tc1 = T['h2'] + 0.3, T['h3'] + D('h3')
        island_y = gy
        for (x, y, v, r) in cr:
            if y >= 800: continue
            tp = lerp(tc0, tc1, r)
            s, a = pop(t, tp, 0.25)
            if a > 0: paste(fr, mini_avatar(v), x, y - 40, scale=(0.55 + (y - 700) / 360 * 0.7) * s, alpha=a)
        # jardin plus petit et décalé : ni le compteur, ni « JOUEURS EN MÊME TEMPS », ni le panneau Fortnite ne le touchent
        if t >= tg: paste(fr, garden(), 900 + 8 * math.sin(t * 0.4), island_y + 70, scale=0.82 + 0.008 * (t - tg), alpha=min(1.0, ga * 1.4))
        for (x, y, v, r) in cr:
            if y < 800: continue
            tp = lerp(tc0, tc1, r)
            s, a = pop(t, tp, 0.25)
            if a > 0: paste(fr, mini_avatar(v), x, y - 40, scale=(0.55 + (y - 700) / 360 * 0.7) * s, alpha=a)
        paste(fr, pill('RECONSTITUTION · JEU DE JARDIN'), 230, 62, alpha=prog(t, tg + 0.25, 0.3))
        # JUIN 2025 : SEUL au centre de l'écran, puis il s'efface avant l'arrivée du jardin (rien ne se superpose)
        s, a = pop(t, T['h1'] - 0.12, 0.35)
        ko = e_out(prog(t, tg - 0.22, 0.24))
        if a > 0 and ko < 1:
            sc = 1.25 * s * (1 + 0.35 * ko)
            a = a * (1 - ko)
            paste(fr, panel(560, 160, top=(255, 232, 100), bot=(250, 165, 20), r=30, lip=14), 960, 486, scale=sc, alpha=a)
            paste(fr, txt('JUIN 2025', WHITE, 'lucky', 104), 960, 480, scale=sc, alpha=a)
        # ancien record Fortnite
        tr = cue('h2', 'fortnite', 0.8) - 0.35
        s, a = pop(t, tr, 0.35)
        if a > 0:
            px, py = 1595, 470
            paste(fr, glass(440, 300), px, py, scale=s, alpha=a)
            paste(fr, txt('ANCIEN RECORD', (190, 200, 220), 'fred', 34, wght=700, sw=0, shadow=False), px, py - 100, scale=s, alpha=a)
            paste(fr, txt('FORTNITE', WHITE, 'lucky', 70), px, py - 30, scale=s, alpha=a)
            ts = T['h3'] + 1.85
            ss, sa = pop(t, ts, 0.22)
            # une fois battu : le chiffre passe en gris et se fait barrer ; le tampon va SOUS le panneau (rien ne se chevauche)
            gcol = mix(WHITE, (150, 158, 175), sa)
            paste(fr, txt('15,3 M', gcol, 'lucky', 92), px, py + 60, scale=s, alpha=a)
            if sa > 0:
                bar_w = int(250 * e_out(prog(t, ts, 0.25)))
                if bar_w > 4:
                    paste(fr, panel(bar_w, 18, top=(255, 80, 80), bot=(210, 30, 40), r=8, ow=3, lip=0, shine=False), px - 125 + bar_w / 2, py + 62, alpha=sa, rot=-4)
            paste(fr, txt('JOUEURS EN MÊME TEMPS', (190, 200, 220), 'fred', 24, wght=650, sw=0, shadow=False), px, py + 122, scale=s, alpha=a)
            if sa > 0:
                paste(fr, panel(330, 96, top=(255, 90, 90), bot=(200, 30, 40), r=16, lip=8), px, py + 236, scale=lerp(1.7, 1.0, ss), alpha=sa, rot=-6)
                paste(fr, txt('BATTU !', WHITE, 'lucky', 74), px, py + 230, scale=lerp(1.7, 1.0, ss), alpha=sa, rot=-6)
        # compteur 21,6 M
        t0 = T['h3'] + 0.05
        s, a = pop(t, t0, 0.3)
        if a > 0:
            v = 21_600_000 * e_out(prog(t, t0 + 0.1, 1.65))
            num = f'{int(v):,}'.replace(',', ' ')
            cx, cy = 900, 262
            paste(fr, panel(760, 170, top=(70, 80, 120), bot=(36, 42, 70), r=34, lip=14), cx, cy + 6, scale=s, alpha=a)
            paste(fr, mini_avatar(0), cx - 300, cy - 4, scale=0.95 * s, alpha=a)
            dx, dy = shake_offset(t, t0 + 1.75)
            paste(fr, rich(((num, WHITE),), 'lucky', 110, grad=((255, 245, 150), (255, 170, 20))), cx + 50 + dx, cy - 2 + dy, scale=s, alpha=a)
            paste(fr, txt('JOUEURS EN MÊME TEMPS', WHITE, 'lucky', 44), cx, cy + 118, scale=s, alpha=a * prog(t, t0 + 1.7, 0.3))
    # --- l'ado de 16 ans ---
    if T['h4'] - 0.3 <= t < T['h7'] - 0.2:
        rm, head = room()
        s, a = pop(t, T['h4'] - 0.02, 0.45)
        cx, cy = 1130, 650
        zoom = (1.0 + 0.02 * (t - T['h4'])) * 1.1
        paste(fr, rm, cx, cy + (1 - s) * 80, scale=zoom, alpha=a)
        hx = cx + (head[0] - rm.width / 2) * zoom
        hy = cy + (head[1] - rm.height / 2) * zoom
        tn = cue('h4', 'seize', 0.75) - 0.1
        ns, na = pop(t, tn, 0.3)
        if na > 0:
            paste(fr, txt('16 ANS', WHITE, 'lucky', 58), hx, hy - 52, scale=ns, alpha=na)
            paste(fr, txt('CRÉATEUR', GREEN, 'fred', 30, wght=700), hx, hy - 112, scale=ns, alpha=na)
        caption(fr, t, tn, (('UN ADO DE ', WHITE), ('16 ANS', GREEN)), t1=T['h5'] - 0.1)
        paste(fr, pill('RECONSTITUTION'), 168, 62)
        # pluie de pièces
        if t >= T['h5']:
            rnd = random.Random(5)
            for i in range(46):
                x0 = rnd.uniform(380, 1880); sp = rnd.uniform(380, 620); st = T['h5'] + rnd.uniform(0, 3.2)
                y = -80 + (t - st) * sp
                if t < st or y > 1150: continue
                sc = rnd.uniform(0.45, 0.8)
                squash = abs(math.cos((t - st) * rnd.uniform(4, 8) + i))
                c = coin(110)
                c2 = c.resize((max(4, int(c.width * squash)), c.height), Image.BILINEAR)
                paste(fr, c2, x0, y, scale=sc)
            caption(fr, t, cue('h5', 'riche', 0.85) - 0.3, (("N'IMPORTE QUI PEUT DEVENIR ", WHITE), ('RICHE ?', GOLD)), size=64, t1=T['h6'] - 0.2)
        # « une seule question »
        if t >= T['h6'] - 0.1:
            k = prog(t, T['h6'] - 0.1, 0.35)
            fr.alpha_composite(Image.new('RGBA', (W, H), (6, 10, 26, int(205 * k))))
            s, a = pop(t, T['h6'] + 0.05, 0.35)
            paste(fr, txt('UNE SEULE QUESTION...', WHITE, 'lucky', 118), 1080, 520, scale=s * (1 + 0.04 * (t - T['h6'])), alpha=a)
    # --- 10 $ → ? ---
    if t >= T['h7'] - 0.2:
        s, a = pop(t, T['h7'] - 0.15, 0.4)
        punch = 1 + 0.32 * e_back(prog(t, T['h8'], 0.25)) if t >= T['h8'] else 1
        bx, by = 860, 560
        for i in range(7):
            ang = t * 1.4 + i * 2 * math.pi / 7
            cx2, cy2 = bx + 380 * math.cos(ang), by + 150 * math.sin(ang)
            if math.sin(ang) < 0: paste(fr, coin(90), cx2, cy2, scale=0.75 * s, alpha=a)
        paste(fr, bill(560), bx, by + 6 * math.sin(t * 2), scale=s, alpha=a, rot=-4)
        for i in range(7):
            ang = t * 1.4 + i * 2 * math.pi / 7
            cx2, cy2 = bx + 380 * math.cos(ang), by + 150 * math.sin(ang)
            if math.sin(ang) >= 0: paste(fr, coin(90), cx2, cy2, scale=0.95 * s, alpha=a)
        qs, qa = pop(t, T['h7'] + 0.35, 0.4)
        paste(fr, txt('?', GREEN, 'lucky', 460), 1500, 520 + 14 * math.sin(t * 3), scale=qs * punch, alpha=qa, rot=8 * math.sin(t * 2.2))
        top_title(fr, t, T['h7'] + 0.1, (('10 $ ', GREEN), ('DÉPENSÉS EN ROBUX', WHITE)))
        caption(fr, t, cue('h7', 'poche', 0.6) - 0.4, (('COMBIEN POUR LE ', WHITE), ('CRÉATEUR ?', GREEN)))
        if t >= T['h8']:
            k = 1 - prog(t, T['h8'], 0.5)
            fr.alpha_composite(Image.new('RGBA', (W, H), (255, 40, 40, int(70 * k))))
    block_wipe(fr, t, T['h4'] - 0.05, 0.5)
    block_wipe(fr, t, T['h7'] - 0.2, 0.45, col=GOLD)
    return fr

def sfx_A():
    ev = [(0.02, 'whoosh', {}), (T['h1'] - 0.12, 'pop', {}), (T['h2'] - 0.34, 'whoosh', {'d': 0.35, 'peak': -14}),
          (cue('h2', 'fortnite', 0.8) - 0.35, 'pop', {}), (T['h3'] + 0.05, 'pop', {}), (T['h3'] + 1.8, 'impact', {}),
          (T['h3'] + 1.85, 'stamp', {}), (T['h4'] - 0.3, 'whoosh', {}), (cue('h4', 'seize', 0.75) - 0.1, 'pop', {}),
          (T['h6'] - 0.05, 'whoosh', {'d': 0.4, 'peak': -14}), (T['h6'] + 0.1, 'riser', {'d': max(0.8, T['h7'] - T['h6'] - 0.1)}),
          (T['h7'] - 0.45, 'whoosh', {}), (T['h7'] + 0.35, 'pop', {'f0': 400, 'f1': 900}), (T['h8'], 'impact', {'peak': -7})]
    for k in range(int(1.6 * 15)):
        ev.append((T['h3'] + 0.15 + k / 15, 'tick', {}))
    rnd = random.Random(9)
    for k in range(9):
        ev.append((T['h5'] + 0.2 + k * 0.33 + rnd.uniform(0, 0.1), 'coin', {'peak': -15}))
    return ev

# ---------------- SEGMENT B : programme + chapitre + calcul ----------------
QUESTS = [(1, 'LE VRAI CALCUL', 'coin', GOLD), (2, 'LA BOURSE CACHÉE', 'chart', (60, 170, 255)), (3, 'LA CHUTE DE 2026', 'tower', RED)]

@functools.lru_cache(None)
@functools.lru_cache(None)
def quest_locked(n):
    """Ligne de quête encore verrouillée : le panneau n'est jamais vide."""
    from kit import icon as _icon
    w, h = 1000, 132
    im = Image.new('RGBA', (w, h + 14), (0, 0, 0, 0))
    im.alpha_composite(panel(w, h, top=(44, 48, 66), bot=(30, 33, 48), r=22, ow=5, lip=10), (0, 0))
    im.alpha_composite(panel(108, 108, top=(96, 100, 120), bot=(70, 74, 92), r=18, ow=4, lip=6), (14, 9))
    paste(im, _icon('lock', 84), 68, 62)
    d = ImageDraw.Draw(im)
    d.text((148, 40), f'QUÊTE {n + 1}', font=font('fred', 30, 700), anchor='lm', fill=(150, 156, 176))
    d.text((146, 92), '? ? ?', font=font('lucky', 54), anchor='lm', fill=(150, 156, 176), stroke_width=4, stroke_fill=OUT)
    return im

def quest_img(n):
    _, title, ic, col = QUESTS[n]
    icon = coin(100) if ic == 'coin' else chart_icon() if ic == 'chart' else tower()
    return quest_row(n + 1, title, icon, col)

def frame_B(t):
    tc = T['chap']
    if T['slate'] <= t < T['slate'] + 1.7:
        fr = Image.new('RGBA', (W, H), (6, 8, 16, 255))
        a = min(prog(t, T['slate'], 0.2), 1 - prog(t, T['slate'] + 1.4, 0.3))
        paste(fr, txt("APERÇU · ON SAUTE À 3:03 — LE CALCUL", (170, 180, 200), 'fred', 40, wght=600, sw=0, shadow=False), W / 2, H / 2, alpha=a)
        return fr
    if tc <= t < T['slate']:
        fr = blurred_bg().copy()
        ps, pa = pop(t, tc + 0.15, 0.3)
        paste(fr, pill('PARTIE 1', size=34), W / 2, 330, scale=ps, alpha=pa)
        s, a = pop(t, tc + 0.35, 0.4)
        paste(fr, rich((("L'ARGENT", WHITE),), 'lucky', 240, extrude=18, extrude_col=GREEN_D), W / 2, 500, scale=s * (1 + 0.02 * (t - tc)), alpha=a)
        bl = prog(t, tc + 0.6, 2.0)
        paste(fr, txt('CHARGEMENT DU MONDE...', (210, 220, 240), 'fred', 32, wght=650, sw=0, shadow=False), W / 2, 690, alpha=prog(t, tc + 0.5, 0.3))
        g = glass(800, 54, r=27)
        bar = g.copy(); d = ImageDraw.Draw(bar)
        if bl > 0:
            d.rounded_rectangle((7, 7, 7 + int(786 * bl), 47), 20, fill=GREEN)
        paste(fr, bar, W / 2, 750, alpha=prog(t, tc + 0.5, 0.3))
        rnd = random.Random(3)
        for i in range(18):
            x = rnd.uniform(200, 1800); sp = rnd.uniform(60, 140); ph = rnd.uniform(0, 10)
            y = 1150 - ((t - tc) * sp + ph * 80) % 1250
            paste(fr, coin(60), x, y, scale=rnd.uniform(0.5, 0.9), alpha=0.8)
        block_wipe(fr, t, tc, 0.5)
        return fr
    fr = bg_frame(t + 40)
    if t < tc:
        # --- les 3 quêtes ---
        s, a = pop(t, 0.05, 0.4)
        paste(fr, glass(1160, 640), 1100, 540, scale=s, alpha=a)
        paste(fr, txt('QUÊTES', WHITE, 'lucky', 64), 1100, 290, scale=s, alpha=a)
        paste(fr, txt('REDPOULL · ENQUÊTE ROBLOX', GOLD, 'fred', 26, wght=700, sw=0, shadow=False), 1100, 340, scale=s, alpha=a)
        for n, key in enumerate(['p2', 'p3', 'p4']):
            k = e_back(prog(t, T[key] + 0.1, 0.45))
            if k < 1:                      # quête verrouillée, posée dès l'ouverture du panneau
                ls, la = pop(t, 0.3 + 0.12 * n, 0.3)
                paste(fr, quest_locked(n), 1100, 440 + n * 160, scale=ls, alpha=la * (1 - k))
            if k <= 0: continue
            row = quest_img(n)
            x = lerp(2300, 1100, k)
            y = 440 + n * 160
            paste(fr, row, x, y)
        if t >= T['p5']:
            for i in range(9):
                u = prog(t, T['p5'] + i * 0.07, 1.1)
                if 0 < u < 1:
                    paste(fr, coin(80), lerp(-100, 2020, u), 900 - 18 * math.sin(u * math.pi), scale=0.62)
            caption(fr, t, T['p5'], (('ON SUIT ', WHITE), ("L'ARGENT", GOLD)))
        return fr
    # ---------------- calcul ----------------
    if t < T['c3'] - 0.1:
        nb, head = noob()
        s, a = pop(t, T['c1'] - 0.1, 0.4)
        ax = lerp(1080, 760, e_inout(prog(t, T['c2'], 0.5)))
        paste(fr, nb, ax, 600, scale=1.2 * s, alpha=a)
        hx, hy = ax + (head[0] - nb.width / 2) * 1.2, 600 + (head[1] - nb.height / 2) * 1.2
        ls, la = pop(t, T['c1'] + 0.1, 0.3)
        paste(fr, txt('UN JOUEUR', WHITE, 'lucky', 60), hx, hy - 70, scale=ls, alpha=la)
        if t >= T['c2']:
            k = e_back(prog(t, T['c2'] + 0.1, 0.5))
            paste(fr, phone(), lerp(2200, 1390, k), 560 + 8 * math.sin(t * 2))
            u = prog(t, cue('c2', 'appli', 0.55) - 0.3, 0.8)
            if 0 < u < 1:
                bx = lerp(ax + 60, 1390, e_inout(u)); by = lerp(520, 520, u) - 220 * math.sin(u * math.pi)
                paste(fr, bill(560), bx, by, scale=lerp(0.55, 0.15, u), rot=-20 * u)
            caption(fr, t, T['c2'] + 0.3, (('10 $ ', GREEN), ("DANS L'APPLI ROBLOX", WHITE)))
        paste(fr, pill('RECONSTITUTION'), 168, 62)
    elif t < T['c4'] - 0.1:
        s, a = pop(t, T['c3'] - 0.05, 0.35)
        for i in range(6):
            paste(fr, coin(150), 760, 700 - i * 34, scale=s, alpha=a)
        ns, na = pop(t, cue('c3', 'huit', 0.6) - 0.15, 0.35)
        paste(fr, rich((('800 R$', WHITE),), 'lucky', 210, grad=((255, 245, 150), (255, 160, 15))), 1240, 520, scale=ns, alpha=na)
        paste(fr, txt('POUR 9,99 $ DANS L\'APPLI', WHITE, 'lucky', 52), 1240, 690, scale=ns, alpha=na)
        paste(fr, txt('Source : boutique Roblox (application), décembre 2026', (220, 230, 245), 'fred', 24, wght=600, sw=3), 1560, 1040, alpha=na)
    elif t < T['c5'] - 0.1:
        s, a = pop(t, T['c4'] - 0.05, 0.35)
        cx, cy = 1100, 520
        paste(fr, glass(860, 500), cx, cy, scale=s, alpha=a)
        paste(fr, txt('ACHETER CET OBJET ?', WHITE, 'fred', 48, wght=700, sw=3), cx, cy - 190, scale=s, alpha=a)
        paste(fr, chest(), cx - 240, cy - 20, scale=s * 0.95, alpha=a)
        paste(fr, txt('COFFRE LÉGENDAIRE', WHITE, 'lucky', 46), cx + 140, cy - 70, scale=s, alpha=a)
        paste(fr, coin(70), cx + 40, cy + 6, scale=s, alpha=a)
        paste(fr, txt('800', GOLD, 'lucky', 70), cx + 150, cy + 6, scale=s, alpha=a)
        tclick = T['c4'] + min(1.6, D('c4') * 0.7)
        press = 0.92 if tclick <= t < tclick + 0.12 else 1.0
        paste(fr, panel(300, 86, top=(90, 240, 110), bot=(30, 180, 60), r=20, lip=10), cx + 150, cy + 150, scale=s * press, alpha=a)
        paste(fr, txt('ACHETER', WHITE, 'lucky', 50), cx + 150, cy + 145, scale=s * press, alpha=a)
        paste(fr, panel(240, 86, top=(150, 156, 170), bot=(110, 116, 130), r=20, lip=10), cx - 160, cy + 150, scale=s, alpha=a)
        paste(fr, txt('ANNULER', WHITE, 'lucky', 42), cx - 160, cy + 145, scale=s, alpha=a)
        u = e_inout(prog(t, T['c4'] + 0.3, max(0.3, tclick - T['c4'] - 0.35)))
        paste(fr, cursor(80), lerp(1700, cx + 180, u), lerp(950, cy + 175, u))
        if t >= tclick + 0.1:
            ts, ta = pop(t, tclick + 0.1, 0.3)
            paste(fr, panel(520, 90, top=(90, 240, 110), bot=(30, 180, 60), r=24, lip=10), cx, cy - 330, scale=ts, alpha=ta)
            paste(fr, txt('ACHAT RÉUSSI !', WHITE, 'lucky', 54), cx + 20, cy - 335, scale=ts, alpha=ta)
            paste(fr, check_icon(56), cx - 205, cy - 334, scale=ts, alpha=ta)
        paste(fr, pill('RECONSTITUTION'), 168, 62)
    elif t < T['c7'] - 0.1:
        # barre 800 R$ → 30 % Roblox
        top_title(fr, t, T['c5'] - 0.05, (('OÙ VONT LES ', WHITE), ('800 R$', GOLD), (' ?', WHITE)), y=200, size=72)
        bx0, bw, by, bh = 420, 1300, 520, 150
        s, a = pop(t, T['c5'] - 0.05, 0.35)
        tsplit = cue('c5', 'trente', 0.55) - 0.1
        k = e_back(prog(t, tsplit, 0.5))
        lw = int(bw * 0.7)
        if t < tsplit:
            paste(fr, panel(bw, bh, top=(255, 230, 90), bot=(245, 160, 20), r=26, lip=14), bx0 + bw / 2, by, scale=s, alpha=a)
            paste(fr, txt('800 R$', WHITE, 'lucky', 90), bx0 + bw / 2, by - 6, scale=s, alpha=a)
        else:
            gcol = mix((255, 210, 60), (60, 230, 90), min(1, k))
            paste(fr, panel(lw, bh, top=shade(gcol, 1.1), bot=shade(gcol, 0.8), r=26, lip=14), bx0 + lw / 2, by)
            rx = bx0 + lw + (bw - lw) / 2 + 90 * k
            paste(fr, panel(bw - lw, bh, top=(255, 100, 100), bot=(200, 30, 40), r=26, lip=14), rx, by + 70 * k, rot=-7 * k)
            paste(fr, txt('30 %', WHITE, 'lucky', 70), rx, by - 22 + 70 * k, rot=-7 * k)
            paste(fr, txt('240 R$', (255, 225, 225), 'lucky', 40), rx + 4, by + 38 + 70 * k, alpha=min(1, k), rot=-7 * k)
            paste(fr, txt('ROBLOX', RED, 'lucky', 58), rx, by - 150 + 70 * k, alpha=min(1, k))
            paste(fr, txt('70 %', WHITE, 'lucky', 74), bx0 + lw / 2, by - 6)
            paste(fr, txt('CRÉATEUR', GREEN, 'lucky', 58), bx0 + lw / 2, by - 140, alpha=min(1, k))
            if t >= T['c6'] - 0.05:
                ns, na = pop(t, cue('c6', 'soixante', 0.5) - 0.2, 0.35)
                paste(fr, rich((('560 R$', WHITE),), 'lucky', 150, grad=((180, 255, 170), (30, 200, 60))), bx0 + lw / 2, by + 220, scale=ns, alpha=na)
                paste(fr, creator_av(), bx0 - 40, by + 200, scale=0.8 * ns, alpha=na)
        caption(fr, t, T['c6'] + 0.2, (('IL RESTE ', WHITE), ('560 R$', GREEN), (' AU CRÉATEUR', WHITE)))
    elif t < T['c8'] - 0.1:
        s, a = pop(t, T['c7'] - 0.05, 0.35)
        paste(fr, rich((('560 R$', WHITE),), 'lucky', 160, grad=((255, 245, 150), (255, 160, 15))), 640, 500, scale=s, alpha=a)
        ns, na = pop(t, T['c7'] + 0.5, 0.3)
        paste(fr, txt('=', WHITE, 'lucky', 200), 1080, 500, scale=ns, alpha=na)
        if na > 0:
            paste(fr, panel(220, 26, top=(255, 90, 90), bot=(200, 30, 40), r=12, lip=4, ow=4), 1080, 500, scale=ns, alpha=na, rot=58)
        rs, ra = pop(t, T['c7'] + 0.9, 0.3)
        paste(fr, txt('560 $', WHITE, 'lucky', 160), 1500, 500, scale=rs, alpha=ra)
        cs, ca = pop(t, cue('c7', 'dollars', 0.8) - 0.2, 0.25)
        if ca > 0:
            paste(fr, panel(420, 22, top=(255, 90, 90), bot=(200, 30, 40), r=10, lip=4, ow=4), 1500, 500, scale=cs, rot=12)
        caption(fr, t, T['c7'] + 0.3, (('CE NE SONT PAS ', WHITE), ('DES VRAIS DOLLARS', RED)))
    elif t < T['c9'] - 0.1:
        s, a = pop(t, T['c8'] - 0.05, 0.4)
        cx, cy = 1100, 470
        paste(fr, panel(900, 420, top=(60, 70, 110), bot=(30, 36, 64), r=34, lip=16), cx, cy, scale=s, alpha=a)
        paste(fr, panel(520, 110, top=(90, 240, 110), bot=(30, 180, 60), r=26, lip=10), cx, cy - 190, scale=s, alpha=a)
        paste(fr, txt('DEVEX', WHITE, 'lucky', 84), cx, cy - 196, scale=s, alpha=a)
        u = (t * 0.9) % 1.0
        paste(fr, coin(150), cx - 260, cy + 20, scale=s, alpha=a)
        paste(fr, arrow(180, 100, GREEN), cx, cy + 20, scale=s * (1 + 0.06 * math.sin(t * 8)), alpha=a)
        paste(fr, bill(300, '$'), cx + 260, cy + 20, scale=s, alpha=a)
        paste(fr, txt('PROGRAMME OFFICIEL DE ROBLOX', (210, 220, 240), 'fred', 34, wght=700, sw=3), cx, cy + 150, scale=s, alpha=a)
        caption(fr, t, cue('c8', 'réel', 0.45) - 0.3, (('CONVERTIR SES ROBUX EN ', WHITE), ('ARGENT RÉEL', GREEN)))
    elif t < T['c10'] - 0.1:
        paste(fr, pill('TAUX OFFICIEL DEVEX'), 196, 62)
        s1, a1 = pop(t, T['c9'] + 0.1, 0.3)
        s2, a2 = pop(t, cue('c9', 'zéro', 0.6) - 0.1, 0.35)
        paste(fr, rich((('1 R$', WHITE),), 'lucky', 170, grad=((255, 245, 150), (255, 160, 15))), 640, 520, scale=s1, alpha=a1)
        paste(fr, txt('=', WHITE, 'lucky', 170), 900, 520, scale=s1, alpha=a1)
        paste(fr, rich((('0,0038 $', WHITE),), 'lucky', 170, grad=((180, 255, 170), (30, 200, 60))), 1360, 520, scale=s2, alpha=a2)
        paste(fr, txt('Source : Roblox Creator Hub · taux standard depuis le 5 septembre 2025', (225, 232, 245), 'fred', 24, wght=600, sw=3), 1340, 1040, alpha=a2)
    elif t < prix_t():
        # le calcul en 3 temps, tac tac tac, calé sur les mots ; le prix tombe sur « ça donne »
        s1, a1 = pop(t, T['c10'] - 0.05, 0.28)
        s2, a2 = pop(t, cue('c10', 'fois') - 0.05, 0.28)
        s3, a3 = pop(t, cue('c10', 'zéro') - 0.05, 0.28)
        s4, a4 = pop(t, cue('c10', 'ça') - 0.05, 0.25)
        paste(fr, rich((('560 R$', WHITE),), 'lucky', 140, grad=((255, 245, 150), (255, 160, 15))), 560, 470, scale=s1, alpha=a1)
        paste(fr, txt('×', WHITE, 'lucky', 140), 940, 470, scale=s2, alpha=a2)
        paste(fr, rich((('0,0038 $', WHITE),), 'lucky', 140, grad=((180, 255, 170), (30, 200, 60))), 1360, 470, scale=s3, alpha=a3)
        paste(fr, txt('=', WHITE, 'lucky', 170), 960, 700, scale=s4, alpha=a4)
    elif t < T['c12'] - 0.1:
        dx, dy = shake_offset(t, prix_t(), 0.3, 20)
        s, a = pop(t, prix_t() - 0.02, 0.32)
        fr.alpha_composite(Image.new('RGBA', (W, H), (4, 6, 16, 120)))
        paste(fr, rich((('2,13 $', WHITE),), 'lucky', 330, grad=((255, 130, 120), (205, 20, 30))), 1080 + dx, 500 + dy, scale=s, alpha=a)
        paste(fr, txt('POUR LE CRÉATEUR', WHITE, 'lucky', 70), 1080, 740, scale=s, alpha=a)
        fl = 1 - prog(t, prix_t() - 0.02, 0.25)
        if fl > 0: fr.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(150 * fl))))
    else:
        s, a = pop(t, T['c12'] - 0.05, 0.35)
        paste(fr, bill(500), 640, 440, scale=s, alpha=a, rot=-3)
        paste(fr, txt('DÉPENSÉS PAR LE JOUEUR', WHITE, 'lucky', 46), 640, 640, scale=s, alpha=a)
        as_, aa = pop(t, T['c12'] + 0.4, 0.3)
        paste(fr, arrow(200, 110, WHITE), 1080, 440, scale=as_, alpha=aa)
        rs, ra = pop(t, cue('c12', 'deux', 0.4) - 0.1, 0.35)
        paste(fr, rich((('2,13 $', WHITE),), 'lucky', 210, grad=((255, 130, 120), (205, 20, 30))), 1490, 430, scale=rs, alpha=ra)
        paste(fr, txt('POUR LE CRÉATEUR', WHITE, 'lucky', 46), 1490, 640, scale=rs, alpha=ra)
        # barre de proportion 21 %
        bs, ba = pop(t, cue('c12', 'personne', 0.7) - 0.2, 0.4)
        if ba > 0:
            paste(fr, glass(1180, 92, r=46), 1080, 820, alpha=ba)
            bar = Image.new('RGBA', (1160, 72), (0, 0, 0, 0))
            dd = ImageDraw.Draw(bar)
            fillw = int(1160 * 0.213 * e_out(prog(t, cue('c12', 'personne', 0.7), 0.7)))
            if fillw > 30: dd.rounded_rectangle((0, 0, fillw, 71), 36, fill=RED, outline=OUT, width=4)
            paste(fr, bar, 1080, 820, alpha=ba)
            paste(fr, txt('21 %', WHITE, 'lucky', 50), 1080 - 580 + max(fillw, 60) + 70, 818, alpha=ba)
            paste(fr, txt('SUR 10 $', (220, 228, 240), 'lucky', 44), 1520, 818, alpha=ba)
    return fr

def sfx_B():
    ev = [(0.05, 'whoosh', {}), (T['p2'] + 0.1, 'pop', {}), (T['p3'] + 0.1, 'pop', {}), (T['p4'] + 0.1, 'pop', {}),
          (T['p5'], 'whoosh', {'d': 0.6}), (T['chap'] - 0.3, 'whoosh', {}), (T['chap'] + 0.35, 'impact', {'peak': -8}),
          (T['c1'] - 0.1, 'pop', {}), (T['c2'] + 0.1, 'whoosh', {'d': 0.35, 'peak': -13}), (cue('c2', 'appli', 0.55) + 0.4, 'coin', {}),
          (T['c3'] - 0.05, 'coin', {}), (cue('c3', 'huit', 0.6) - 0.15, 'impact', {'peak': -9}),
          (T['c4'] - 0.05, 'pop', {}), (T['c4'] + min(1.6, D('c4') * 0.7), 'click', {}), (T['c4'] + min(1.6, D('c4') * 0.7) + 0.1, 'coin', {}),
          (T['c5'] - 0.05, 'pop', {}), (cue('c5', 'trente', 0.55) - 0.1, 'stamp', {}), (cue('c6', 'soixante', 0.5) - 0.2, 'pop', {}),
          (T['c7'] - 0.05, 'pop', {}), (cue('c7', 'dollars', 0.8) - 0.2, 'stamp', {'peak': -9}),
          (T['c8'] - 0.05, 'whoosh', {'d': 0.4}), (T['c9'] + 0.1, 'pop', {}), (cue('c9', 'zéro', 0.6) - 0.1, 'impact', {'peak': -10}),
          (T['c10'] - 0.05, 'pop', {}), (cue('c10', 'fois') - 0.05, 'pop', {}), (cue('c10', 'zéro') - 0.05, 'pop', {}),
          (cue('c10', 'ça') - 0.05, 'pop', {}),
          (prix_t() - 0.02, 'impact', {'peak': -6}), (prix_t() - 0.02, 'flash', {}),
          (T['c12'] - 0.05, 'whoosh', {'d': 0.35, 'peak': -14}), (cue('c12', 'deux', 0.4) - 0.1, 'pop', {})]
    return ev

FRAME = {'A': frame_A, 'B': frame_B}
SFX = {'A': sfx_A, 'B': sfx_B}

def render(seg, t):
    fr = FRAME[seg](t)
    if not (seg == 'B' and T['slate'] <= t < T['slate'] + 1.7):
        overlays(fr, seg, t)
    return fr.convert('RGB')

# ---------------- audio ----------------
@functools.lru_cache(None)
def load_src(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(sfx.SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32)

def build_audio(seg, out):
    n = int(END[seg] * sfx.SR) + sfx.SR
    voice = np.zeros(n, np.float32); fx = np.zeros(n, np.float32)
    g = 10 ** (VOICE_GAIN_DB / 20)
    for i in ORDER[seg]:
        src = load_src(TIM[i]['src'])
        a, b = int(TIM[i]['ss'] * sfx.SR), int(TIM[i]['to'] * sfx.SR)
        clip = src[a:b].copy()
        f = min(len(clip), int(0.012 * sfx.SR))
        if f > 1:
            clip[:f] *= np.linspace(0, 1, f); clip[-f:] *= np.linspace(1, 0, f)
        p = int(T[i] * sfx.SR)
        voice[p:p + len(clip)] += clip[: max(0, n - p)] * g
    for (tt, name, kw) in SFX[seg]():
        s = sfx.get(name, **kw)
        p = int(max(0, tt) * sfx.SR)
        fx[p:p + len(s)] += s[: max(0, n - p)]
    for tf, name in REACT[seg]:
        r = load_src(os.path.join(OV, name + '.wav')) * 0.7
        p = int(tf() * sfx.SR)
        fx[p:p + len(r)] += r[: max(0, n - p)]
    mixd = voice + fx
    mixd = mixd[: int(END[seg] * sfx.SR)]
    st = np.repeat(mixd[:, None], 2, axis=1).astype(np.float32)
    print('crête voix %.1f dBFS · crête effets %.1f dBFS' % (20 * np.log10(np.abs(voice).max() + 1e-9), 20 * np.log10(np.abs(fx).max() + 1e-9)))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sfx.SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', out],
                   input=st.tobytes(), check=True)

def video(seg, f0, f1, out):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for k in range(f0, f1):
        p.stdin.write(render(seg, k / FPS).tobytes())
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'info':
        print(json.dumps({k: round(v, 2) for k, v in T.items()}, indent=0)); print('END', END)
    elif cmd == 'stills':
        seg, ts, od = sys.argv[2], sys.argv[3], sys.argv[4]
        os.makedirs(od, exist_ok=True)
        for x in ts.split(','):
            render(seg, float(x)).save(f'{od}/{seg}_{float(x):06.2f}.jpg', quality=85)
    elif cmd == 'video':
        video(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
    elif cmd == 'audio':
        build_audio(sys.argv[2], sys.argv[3])
