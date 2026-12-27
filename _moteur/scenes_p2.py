# scenes_p2.py — PARTIE 2 « LA CHUTE » : scènes de 06_01 à 09_12 (fond de nuit)
from PIL import ImageFilter
import os, math, random, functools
os.environ.setdefault('TIMING', '/tmp/claude-0/s/493166595728/scratchpad/prev/timing_real.json')
from PIL import Image, ImageDraw, ImageOps, ImageChops
from kit import *
from frise import TS, TE, D, BEATS, cue as _cue
from scn import sc, ev
import preview as PV
from scenes_p1 import X0, pmg, chip, sub_button

MISS = []
def c(k, frag, off=0.0):
    """comme frise.cue, mais note les mots introuvables (pour les corriger)"""
    for w, _ in BEATS[k]['words']:
        if w.startswith(frag): return _cue(k, frag, off)
    MISS.append((k, frag))
    return TS[k] + off

# ---------------------------------------------------------------- aides
@functools.lru_cache(None)
def mini(v, grey=False):
    sp = PV.mini_avatar(v % 6)
    if not grey: return sp
    g = ImageOps.grayscale(sp.convert('RGB')).point(lambda x: int(x * 0.55 + 40))
    return Image.merge('RGBA', (g, g, g, sp.getchannel('A')))

def greyed(im, k=1.0):
    g = ImageOps.grayscale(im.convert('RGB')).convert('RGB')
    out = Image.blend(im.convert('RGB'), g, k).convert('RGBA')
    if im.mode == 'RGBA': out.putalpha(im.getchannel('A'))
    return out

@functools.lru_cache(None)
def logo_big(size=240):
    lg = Image.open(os.path.join(PV.ASSETS, 'logo.webp')).convert('RGBA').resize((size, size), Image.LANCZOS)
    m = Image.new('L', (size, size), 0); ImageDraw.Draw(m).ellipse((0, 0, size - 1, size - 1), fill=255)
    lg.putalpha(ImageChops.multiply(lg.getchannel('A'), m))
    return lg

@functools.lru_cache(None)
def sparkle(size=50, col=(200, 230, 255)):
    S = 3; n = size * S
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c_, r1, r2 = n / 2, n / 2 - 2, n * 0.12
    pts = []
    for i in range(8):
        a = i * math.pi / 4 - math.pi / 2
        r = r1 if i % 2 == 0 else r2
        pts.append((c_ + r * math.cos(a), c_ + r * math.sin(a)))
    d.polygon(pts, fill=col)
    return im.resize((size, size), Image.LANCZOS)

@functools.lru_cache(None)
def badge(name, size=140, col=(70, 80, 110)):
    im = panel(size + 50, size + 40, top=shade(col, 1.15), bot=shade(col, 0.85), r=28, ow=5, lip=8)
    paste(im, icon(name, size), im.width / 2, im.height / 2 - 4)
    return im

def spot(fr, s, t0, x, a=1.0):
    k = prog(s, t0, 0.4) * a
    if k <= 0: return
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon([(x - 90, 0), (x + 90, 0), (x + 360, 980), (x - 360, 980)], fill=(255, 250, 200, int(60 * k)))
    fr.alpha_composite(lay)

def alert(fr, s, t0, text, size=130, col=RED_D):
    """phrase choc sur fond sombre (comme « MAIS ATTENDS... »)"""
    dark(fr, 0.8 * prog(s, t0 - 0.05, 0.12))
    sc_, a = pop(s, t0, 0.25)
    dx, dy = shake_offset(s, t0, 0.25, 16)
    paste(fr, rich(((text, WHITE),), 'lucky', size, extrude=12, extrude_col=col), W / 2 + dx, 500 + dy, scale=sc_, alpha=a, rot=-3)

STEP = {1: '07_03', 2: '07_06', 3: '07_13', 4: '07_18'}
STEP_LAB = {1: 'LE SUCCÈS', 2: 'LE PIÈGE DU MINIMUM', 3: 'LE PIRATAGE', 4: 'LE JEU'}
for _n, _k in STEP.items():
    def _mk(n=_n, k=_k):
        @sc(k)
        def _(fr, s): chap_num(fr, s, TS[k], n, 4, STEP_LAB[n])
        ev('impact', TS[k], -14); ev('whoosh', TS[k] - 0.12, -20)
    _mk()

def two_av(fr, s, t0, left, right, y=640, xl=560, xr=1520, k=50):
    for n, (kind, x) in enumerate(((left, xl), (right, xr))):
        ps, pa = pop(s, t0 + 0.12 * n, 0.35)
        paste(fr, person(kind, k) if isinstance(kind, str) else kind, x, y + 6 * math.sin(s * 3 + n), scale=ps, alpha=pa)

@functools.lru_cache(None)
def toggle(on):
    w, h = 170, 84
    col = (60, 210, 90) if on else (150, 156, 170)
    im = panel(w, h, top=shade(col, 1.1), bot=shade(col, 0.85), r=h // 2, ow=5, lip=0, shine=False)
    paste(im, panel(64, 64, top=WHITE, bot=(220, 225, 235), r=32, ow=4, lip=0, shine=False), w - 46 if on else 46, h / 2)
    return im

@functools.lru_cache(None)
def settings_panel():
    w, h = 1080, 610
    im = Image.new('RGBA', (w, h + 16), (0, 0, 0, 0))
    im.alpha_composite(panel(w, h, top=(245, 247, 252), bot=(225, 230, 242), r=30, ow=6, lip=12, shine=False), (0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, w - 7, 116), 24, fill=(60, 170, 255))
    paste(im, icon('gear', 84), 74, 61)
    d.text((w / 2 + 30, 61), 'RÉGLAGES PARENTAUX', font=font('lucky', 56), anchor='mm', fill=WHITE, stroke_width=4, stroke_fill=OUT)
    for i, r in enumerate(['Limite de dépenses', 'Achats sur iPhone', 'Achats sur Android']):
        y = 215 + i * 135
        d.text((60, y), r, font=font('fred', 52, 700), anchor='lm', fill=(30, 36, 60))
        if i < 2: d.line([(40, y + 67), (w - 40, y + 67)], fill=(200, 206, 222), width=3)
    return im

@functools.lru_cache(None)
def notif(text, w=560):
    im = panel(w, 104, top=(250, 250, 252), bot=(228, 232, 242), r=24, ow=5, lip=6, shine=False)
    d = ImageDraw.Draw(im)
    paste(im, coin(70), 58, 50)
    d.text((112, 50), text, font=font('fred', 40, 700), anchor='lm', fill=(30, 36, 60))
    return im

@functools.lru_cache(maxsize=8)
def _round_mask(w, h, r):
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); return m

def thumb(name, lt, w, h, r=16):
    im = clip_img(name, lt).resize((w, h), Image.BILINEAR).convert('RGBA')
    im.putalpha(_round_mask(w, h, r))
    return im

def bg_clip(fr, name, lt, dim=0.55, a=1.0, blur=7):
    # fond vidéo flouté + assombri : ce qu'on pose devant ne se « colle » jamais aux personnages du fond
    full_clip(fr, name, lt, a=a)
    if blur: fr.paste(fr.filter(ImageFilter.GaussianBlur(blur)))
    dark(fr, dim * a)

def tvp(fr, s, name, lt, x, y, w, t0, grey=0.0, zoom=1.0):
    ps, pa = pop(s, t0, 0.3)
    if pa <= 0: return
    im = tv(name, lt, w, zoom=zoom)
    if grey > 0: im = greyed(im, grey)
    paste(fr, im, x, y, scale=ps, alpha=pa)

# ======================================================== 06 : l'autre côté
@sc('06_01')
def _(fr, s):
    t0 = TS['06_01']
    u = prog(s, t0, 1.0)
    sq = abs(math.cos(e_out(u) * math.pi * 3))
    cn = coin(320); cn = cn.resize((max(6, int(cn.width * sq)), cn.height), Image.BILINEAR)
    ps, pa = pop(s, t0, 0.3)
    paste(fr, cn, X0, 450, scale=ps, alpha=pa)
    title(fr, s, t0 + 0.15, (('MAINTENANT, ', WHITE), ("L'AUTRE CÔTÉ", GOLD)), y=800, size=90)
ev('whoosh', TS['06_01'] - 0.1, -15); ev('coin', TS['06_01'] + 0.2, -14)

@sc('06_02')
def _(fr, s):
    t0 = TS['06_02']
    n = int(e_out(prog(s, t0 + 0.1, 3.6)) * 84)
    for i in range(n):
        col, row = i % 14, i // 14
        paste(fr, mini(i), 520 + col * 78 + (row % 2) * 39, 520 + row * 64, scale=0.78)
    tq = c('06_02', 'quarante', -0.25)
    counter(fr, s, tq, c('06_02', 'créateurs', 0.1), 42000, 0, '+ DE ', '', None, x=X0, y=230, size=150)
    paste(fr, txt('CRÉATEURS AU DEVEX', WHITE, 'lucky', 60), X0, 365, alpha=prog(s, c('06_02', 'créateurs', -0.2), 0.3))
    src(fr, 'Source : Roblox, RDC 2026', a=prog(s, tq, 0.4))
ev('riser', TS['06_02'] + 0.2, -22, d=1.0); ev('impact', c('06_02', 'créateurs', 0.1), -14)

@sc('06_03')
def _(fr, s):
    t0, t4, t5 = TS['06_03'], TS['06_04'], TS['06_05']
    tp = c('06_03', 'pile', -0.25)
    tm = c('06_03', 'mille', -0.25)
    if s < t5:
        title(fr, s, t0 + 0.05, (('LE CRÉATEUR ', WHITE), ('MÉDIAN', GOLD)), y=140, size=76)
        for i in range(9):
            ps, pa = pop(s, t0 + 0.05 * i, 0.3)
            hl = i == 4 and s > tp
            g = s > tp and i != 4
            paste(fr, mini(i, grey=g), 560 + i * 120, 470, scale=(2.1 if hl else 1.5) * ps, alpha=pa)
        arrow_to(fr, s, tp, 1040, 285, rot=-90, col=GOLD, w=150, h=90)
        tag(fr, s, tp + 0.1, 'PILE AU MILIEU', 1040, 640, col=GOLD, size=46)
        counter(fr, s, tm, c('06_03', 'dollars', 0.1), 1500, 0, '≈ ', ' $', None, x=X0, y=820, size=140)
        paste(fr, txt("SUR TOUTE L'ANNÉE", WHITE, 'lucky', 60), X0, 950, scale=pop(s, t4, 0.3)[0], alpha=pop(s, t4, 0.3)[1])
    else:
        dark(fr, 0.55)
        big(fr, s, t5, '1 500 $', x=X0, y=440, size=230)
        tag(fr, s, t5 + 0.1, 'EN UN AN', X0, 640, col=WHITE, size=70)
        tag(fr, s, t5 + 0.6, 'SOIT ≈ 4 $ PAR JOUR', X0, 760, col=GOLD, size=58)
    src(fr, 'Source : Roblox, RDC 2026 (gains médians DevEx)', a=prog(s, tm, 0.4))
ev('pop', TS['06_03'], -16); ev('tick', c('06_03', 'pile', -0.25), -12); ev('coin', c('06_03', 'mille', -0.2), -13)
ev('pop', TS['06_04'], -16); ev('impact', TS['06_05'], -11)

@sc('06_06')
def _(fr, s):
    t0, t7 = TS['06_06'], TS['06_07']
    tmin = c('06_06', 'minimum', -0.35)
    title(fr, s, t0 + 0.05, (('ET ENCORE...', WHITE),), y=140, size=72, t1=tmin - 0.3)
    title(fr, s, tmin, (('MINIMUM POUR RETIRER : ', WHITE), ('30 000 R$', GOLD)), y=140, size=62)
    k = e_out(prog(s, tmin, 0.5))
    if k > 0:
        paste(fr, panel(int(1360 * k) + 20, 22, top=GOLD, bot=(220, 150, 20), r=10, ow=4, lip=0, shine=False), 400 + 680 * k, 470)
    for i, x in enumerate((640, 900, 1160, 1420)):
        ps, pa = pop(s, t0 + 0.4 + 0.1 * i, 0.3)
        paste(fr, mini(i), x, 380, scale=1.3 * ps, alpha=pa)
        if s > tmin + 0.3: paste(fr, check_icon(46), x + 50, 300, alpha=pa)
    for i in range(36):
        col, row = i % 12, i // 12
        ps, pa = pop(s, t7 - 0.25 + 0.015 * i, 0.25)
        paste(fr, mini(i + 2, grey=True), 470 + col * 92 + (row % 2) * 46, 610 + row * 92, scale=0.95 * ps, alpha=pa)
    tag(fr, s, t7 + 0.1, 'EN DESSOUS', 1730, 640, col=SOFT, size=46)
    stamp(fr, s, c('06_07', 'centime', -0.3), '0 $', 1730, 800, rot=-6, size=110)
ev('pop', TS['06_06'] + 0.4, -16); ev('whoosh', c('06_06', 'minimum', -0.35), -18)
ev('pop', TS['06_07'] - 0.2, -16); ev('stamp', c('06_07', 'centime', -0.3), -11)

@sc('06_08')
def _(fr, s):
    t0 = TS['06_08']
    pmg(fr, prog(s, t0, 0.3))
    dark(fr, 0.35 * prog(s, t0, 0.4))
    te = c('06_08', 'emil', -0.3)
    spot(fr, s, te - 0.2, X0)
    ps, pa = pop(s, te, 0.35)
    paste(fr, person('enfant', 64), X0, 610, scale=ps, alpha=pa)
    title(fr, s, t0 + 0.1, (("L'HISTOIRE D'", WHITE), ('EMIL', GOLD)), y=140, size=84)
    tag(fr, s, TS['06_09'], '11 ANS', X0 + 360, 430, col=GOLD, size=100)
    src(fr, 'Reconstitution · d’après People Make Games', a=pa)
ev('whoosh', TS['06_08'], -18); ev('pop', c('06_08', 'emil', -0.3), -14); ev('stamp', TS['06_09'], -13)

@sc('06_10')
def _(fr, s):
    t0 = TS['06_10']
    ps, pa = pop(s, t0, 0.3)
    paste(fr, person('enfant', 50), 470, 650, scale=ps, alpha=pa)
    tp = c('06_10', 'parents', -0.25)
    for n, x in enumerate((690, 870)):
        s2, a2 = pop(s, tp + 0.1 * n, 0.3)
        paste(fr, person('parent', 44, shirt=[(150, 70, 220), (230, 90, 60)][n]), x, 610, scale=s2, alpha=a2)
    tag(fr, s, tp + 0.2, 'SES PARENTS', 780, 880, col=WHITE, size=50)
    for n, (t, ic, ti, col, x) in enumerate(((c('06_10', 'stage', -0.25), 'cal', "STAGE\nD'ÉTÉ", GOLD, 1300),
                                           (c('06_10', 'coder', -0.25), 'studio', 'APPRENDRE\nÀ CODER', (60, 170, 255), 1680))):
        s3, a3 = pop(s, t, 0.35)
        paste(fr, icard(ic, ti, None, col, 340, 390, 160, 42), x, 560, scale=s3, alpha=a3)
    arrow_to(fr, s, c('06_10', 'stage', 0.0), 1080, 560, col=WHITE, w=150, h=90)
    ctx(fr, 'RECONSTITUTION')
ev('pop', TS['06_10'], -16); ev('pop', c('06_10', 'parents', -0.25), -16); ev('pop', c('06_10', 'stage', -0.25), -15); ev('pop', c('06_10', 'coder', -0.25), -15)

@sc('06_11')
def _(fr, s):
    t0, t2 = TS['06_11'], TS['06_12']
    tf = c('06_12', 'flop', -0.25)
    g = prog(s, tf, 0.4)
    tvp(fr, s, 'clip:obby', s - t0, X0, 470, 940, t0, grey=g * 0.85)
    cap(fr, s, t0 + 0.1, (('SON JEU, ', WHITE), ('TOUT SEUL', GREEN)), y=930, size=68, t1=tf - 0.1)
    stamp(fr, s, tf, 'FLOP', X0 + 380, 300, col=(255, 90, 90), rot=-10, size=130)
    cap(fr, s, tf + 0.2, (('PERSONNE NE ', WHITE), ('VIENT', RED)), y=930, size=68)
ev('whoosh', TS['06_11'] - 0.1, -18); ev('buzz', c('06_12', 'flop', -0.25), -12)

@sc('06_13')
def _(fr, s):
    t0 = TS['06_13']
    ps, pa = pop(s, t0, 0.3)
    paste(fr, person('enfant', 56), 760, 640, scale=ps, alpha=pa)
    s2, a2 = pop(s, t0 + 0.35, 0.3)
    paste(fr, icon('bulb', 200), 760, 300 + 8 * math.sin(s * 5), scale=s2, alpha=a2)
    paste(fr, bubble('Je vais vous expliquer…', size=50), 1300, 420, scale=s2, alpha=a2)
    cap(fr, s, t0 + 0.2, (('UN TRUC ', WHITE), ('TRÈS JUSTE', GOLD)), y=930, size=68)
ev('pop', TS['06_13'] + 0.35, -15)

BOX_L, BOX_R = (330, 340, 920, 740), (1120, 340, 1710, 740)
TILES = ['clip:arene', 'clip:tour', 'clip:cafe', 'clip:chambre', 'bank:arene', 'clip:champ']   # 6 jeux différents filmés par la chaîne
@sc('06_14')
def _(fr, s):
    t0, t6 = TS['06_14'], TS['06_16']
    chart_frame(fr, s, t0, BOX_L, xl='TEMPS', yl='JOUEURS')
    title(fr, s, t0, (('UN GROS JEU', GREEN),), y=200, size=64, x=625)
    linechart(fr, s, t0 + 0.2, D('06_14') + D('06_15') - 0.4, [0.15, 0.75, 0.5, 0.82, 0.6, 0.9, 0.7, 0.96], BOX_L, col=GREEN)
    tag(fr, s, c('06_15', 'remonte', -0.2), 'ENCORE ET ENCORE', 625, 880, col=GREEN, size=46)
    if s > t6 - 0.2:
        chart_frame(fr, s, t6 - 0.2, BOX_R, xl='TEMPS', yl='JOUEURS')
        title(fr, s, t6, (('UN PETIT JEU', RED),), y=200, size=64, x=1415)
        linechart(fr, s, t6 + 0.1, D('06_16') + D('06_17') + D('06_18') - 0.3, [0.05, 0.6, 0.25, 0.1, 0.07, 0.06, 0.06, 0.05], BOX_R, col=RED)
        tag(fr, s, TS['06_17'], 'IL RETOMBE...', 1415, 880, col=WHITE, size=46)
        tag(fr, s, TS['06_18'], 'ET IL RESTE EN BAS', 1415, 880, col=RED, size=46)
ev('whoosh', TS['06_14'], -19); ev('whoosh', TS['06_16'] - 0.2, -19); ev('buzz', TS['06_18'], -16)

@sc('06_19')
def _(fr, s): bigq(fr, s, TS['06_19'], (('POURQUOI ', WHITE), ('?', GOLD)), size=170)
ev('impact', TS['06_19'], -13)

@sc('06_20')
def _(fr, s):
    t0 = TS['06_20']
    k = e_back(prog(s, t0, 0.45))
    y = lerp(1300, 520, k)
    if k > 0:
        paste(fr, browser(1180, 680, 'Accueil · Roblox', 'RECOMMANDÉS', (), None, (60, 170, 255)), X0, y)
        tb = c('06_20', 'beaucoup', -0.3)
        for i in range(6):
            cx, cy = X0 - 370 + (i % 3) * 370, y - 15 + (i // 3) * 200
            ps, pa = pop(s, t0 + 0.4 + 0.08 * i, 0.3)
            colr = [(255, 90, 90), (60, 170, 255), GOLD, GREEN, (170, 110, 255), (255, 150, 60)][i]
            paste(fr, panel(330, 170, top=shade(colr, 1.1), bot=shade(colr, 0.8), r=22, ow=5, lip=6), cx, cy, scale=ps, alpha=pa)
            if pa > 0.5: paste(fr, thumb(TILES[i], s - t0, 300, 140), cx, cy - 4, scale=ps, alpha=pa)
            if s > tb:
                bs, ba = pop(s, tb + 0.05 * i, 0.25)
                paste(fr, panel(200, 54, top=(60, 210, 90), bot=(30, 160, 60), r=18, ow=4, lip=0, shine=False), cx + 50, cy + 52, scale=bs, alpha=ba)
                paste(fr, icon('people', 46), cx - 20, cy + 52, scale=bs, alpha=ba)
                paste(fr, txt('TRÈS JOUÉ', WHITE, 'lucky', 30), cx + 70, cy + 52, scale=bs, alpha=ba)
    tl = c('06_20', 'joueurs', 0.1)
    s3, a3 = pop(s, tl, 0.3)
    paste(fr, greyed(panel(300, 150, top=(200, 205, 215), bot=(160, 165, 180), r=22, ow=5, lip=6)), 1730, 960, scale=s3, alpha=a3)
    paste(fr, txt('PETIT JEU', (90, 96, 110), 'lucky', 40, sw=0), 1730, 955, scale=s3, alpha=a3)
    tag(fr, s, tl + 0.2, 'PAS DE PLACE', 1730, 850, col=RED, size=40)
ev('whoosh', TS['06_20'], -17); ev('pop', c('06_20', 'beaucoup', -0.3), -15); ev('buzz', c('06_20', 'joueurs', 0.1), -17)

@sc('06_21')
def _(fr, s):
    t0, t3 = TS['06_21'], TS['06_23']
    title(fr, s, t0, (('POUR SE ', WHITE), ('FAIRE VOIR', GOLD)), y=150, size=74)
    cards(fr, s, [(c('06_21', 'youtubeurs', -0.3), 'play', 'LES YOUTUBEURS', None, (255, 70, 70)),
                  (TS['06_22'] - 0.1, 'mega', 'LA PUB', None, GOLD)], y=560, w=440, h=440, gap=60)
    if s > t3:
        ps, pa = pop(s, c('06_23', 'robux', -0.3), 0.35)
        paste(fr, coin(180), 1190 + 190, 380, scale=ps, alpha=pa)
        tag(fr, s, c('06_23', 'robux', -0.2), 'PAYÉE EN ROBUX', 1190, 880, col=GOLD, size=56)
ev('pop', c('06_21', 'youtubeurs', -0.3), -15); ev('pop', TS['06_22'] - 0.1, -15); ev('coin', c('06_23', 'robux', -0.3), -12)

@sc('06_24')
def _(fr, s):
    t0, t5 = TS['06_24'], TS['06_25']
    ps, pa = pop(s, t0, 0.3)
    paste(fr, person('createur', 46), 560, 620, scale=ps, alpha=pa)
    paste(fr, txt('LA PUB', WHITE, 'lucky', 50), 560, 860, scale=ps, alpha=pa)
    s2, a2 = pop(s, t0 + 0.15, 0.3)
    paste(fr, icon('bank', 260), 1520, 560, scale=s2, alpha=a2)
    paste(fr, txt('ROBLOX', RED, 'lucky', 64), 1520, 800, scale=s2, alpha=a2)
    for r in range(3):
        coin_flow(fr, s, t0 + 0.3 + r * 0.9, (620, 520), (1500, 520), n=6, dur=0.8, step=0.1, arc=180, size=90)
    title(fr, s, t0 + 0.05, (('ET CES ROBUX...', WHITE),), y=150, size=76, t1=t5 - 0.1)
    title(fr, s, t5, (('RETOURNENT ', WHITE), ('CHEZ ROBLOX', RED)), y=150, size=76)
    s3, a3 = pop(s, t5, 0.3)
    paste(fr, icon('loop', 170), X0, 330, scale=s3, alpha=a3, rot=-(s - t5) * 120)
ev('coin', TS['06_24'] + 0.4, -15); ev('coin', TS['06_24'] + 1.3, -15); ev('impact', TS['06_25'], -14)

@sc('06_26')
def _(fr, s): alert(fr, s, TS['06_26'], 'ÇA DEVIENT BIZARRE...', size=120)
ev('glitch', TS['06_26'] - 0.05, -12)

@sc('06_27')
def _(fr, s):
    t0, t8, t9 = TS['06_27'], TS['06_28'], TS['06_29']
    lt = s - t0
    te = c('06_27', 'édition', -0.3)
    tvp(fr, s, 'clip:boutique', lt, 660, 470, 820, t0)
    cap(fr, s, t0 + 0.1, (("LA BOUTIQUE D'AVATARS", WHITE),), y=800, size=56, x=660)
    s2, a2 = pop(s, te, 0.35)
    paste(fr, icard('hat', 'ÉDITION\nLIMITÉE', None, GOLD, 400, 440, 200, 52), 1500, 480, scale=s2, alpha=a2)
    if s > t8:
        f = progress(fr, s, c('06_28', 'nombre', -0.2), 0.04, x=1500, y=850, w=520, h=64, col=GOLD, lab='STOCK', t_fill=2.0, frac0=1.0)
        s3, a3 = pop(s, c('06_28', 'temps', -0.2), 0.3)
        paste(fr, icon('clock', 120), 1830, 850, scale=s3, alpha=a3, rot=-(s * 90) % 360 if a3 else 0)
ev('whoosh', TS['06_27'] - 0.1, -18); ev('stamp', c('06_27', 'édition', -0.3), -13); ev('tick', c('06_28', 'temps', -0.2), -12)

@sc('06_29')
def _(fr, s):
    t0, t30 = TS['06_29'], TS['06_30']
    if s < t30:
        two_av(fr, s, t0, person('joueur', 50, hat='sparkle'), 'ado', y=620, xl=520, xr=1560)
        tr = c('06_29', 'racheter', -0.25)
        u = e_inout(prog(s, tr, 0.9))
        if s > tr:
            paste(fr, icon('hat', 150), lerp(560, 1500, u), 420 - 140 * math.sin(u * math.pi))
            coin_flow(fr, s, tr + 0.1, (1500, 560), (600, 560), n=6, dur=0.8, step=0.1, arc=-140, size=80)
        title(fr, s, t0 + 0.1, (('LA SEULE FAÇON : ', WHITE), ('RACHETER', GOLD)), y=150, size=72)
        tag(fr, s, tr + 0.4, 'ENTRE JOUEURS', X0, 860, col=WHITE, size=56)
    else:
        box = (520, 300, 1560, 780)
        chart_frame(fr, s, t30 - 0.05, box, xl='TEMPS', yl='PRIX')
        p = linechart(fr, s, t30, 1.1, [0.03, 0.04, 0.05, 0.07, 0.1, 0.16, 0.28, 0.5, 0.98], box, col=(255, 90, 90))
        title(fr, s, t30, (('LES PRIX ', WHITE), ('EXPLOSENT', RED)), y=150, size=84)
        if p and s > t30 + 0.9: paste(fr, icon('rocket', 160), p[0] + 60, p[1] - 40, scale=pop(s, t30 + 0.9, 0.3)[0], rot=-35)
ev('whoosh', c('06_29', 'racheter', -0.25), -17); ev('coin', c('06_29', 'racheter', 0.1), -15)
ev('riser', TS['06_30'] - 0.1, -18, d=1.0); ev('impact', TS['06_30'] + 1.0, -12)

@sc('06_31')
def _(fr, s):
    t0 = TS['06_31']
    pmg(fr, prog(s, t0, 0.3))
    date_plate(fr, s, t0 + 0.05, '2021', y=150)
    tch = c('06_31', 'chapeau', -0.3)
    ps, pa = pop(s, tch, 0.35)
    spot(fr, s, tch - 0.2, 600, 0.8)
    paste(fr, person('joueur', 62, hat='sparkle'), 600, 640, scale=ps, alpha=pa)
    if pa > 0:
        rnd = random.Random(7)
        for i in range(10):
            ph = (s * 1.6 + rnd.random()) % 1
            paste(fr, sparkle(46), 600 + rnd.uniform(-170, 170), 330 + rnd.uniform(-70, 80) - ph * 30, alpha=pa * math.sin(ph * math.pi), rot=ph * 90)
    tag(fr, s, c('06_31', 'bleu', -0.2), 'UN CHAPEAU BLEU À PAILLETTES', 600, 960, col=(140, 200, 255), size=44)
    counter(fr, s, c('06_31', 'quinze', -0.3), c('06_31', 'dollars', 0.1), 15000, 0, '', ' $', 'REVENDU EN MOYENNE', x=1400, y=520, size=170)
ev('pop', c('06_31', 'chapeau', -0.3), -14); ev('riser', c('06_31', 'quinze', -0.9), -20, d=0.8); ev('impact', c('06_31', 'dollars', 0.1), -11)

@sc('06_32')
def _(fr, s):
    t0, t3 = TS['06_32'], TS['06_33']
    dark(fr, 0.6)
    big(fr, s, t0, '15 000 $', x=X0, y=430, size=240)
    s2, a2 = pop(s, t3, 0.3)
    paste(fr, icon('hat', 200), X0, 700, scale=s2, alpha=a2, rot=8 * math.sin(s * 6))
    paste(fr, txt('POUR UN CHAPEAU VIRTUEL', WHITE, 'lucky', 70), X0, 880, scale=s2, alpha=a2)
ev('impact', TS['06_32'], -10); ev('pop', TS['06_33'], -14)

@sc('06_34')
def _(fr, s):
    t0 = TS['06_34']
    title(fr, s, t0 + 0.05, (('LE DÉTAIL ', WHITE), ('QUI COMPTE', GOLD)), y=140, size=72)
    pmg(fr, prog(s, c('06_34', 'selon', -0.2), 0.3))
    tp = c('06_34', 'prend', -0.3)
    two_av(fr, s, t0 + 0.2, 'joueur', 'ado', y=700, xl=520, xr=1560, k=44)
    tag(fr, s, t0 + 0.3, 'VENDEUR', 520, 920, col=WHITE, size=46)
    tag(fr, s, t0 + 0.4, 'ACHETEUR', 1560, 920, col=WHITE, size=46)
    s2, a2 = pop(s, tp, 0.3)
    paste(fr, icon('bank', 190), X0, 420, scale=s2, alpha=a2)
    paste(fr, txt('ROBLOX', RED, 'lucky', 50), X0, 560, scale=s2, alpha=a2)
    for r in range(4):
        t = tp + 0.2 + r * 1.0
        coin_flow(fr, s, t, (1500, 660), (600, 660), n=5, dur=0.8, step=0.1, arc=-80, size=70)
        coin_flow(fr, s, t + 0.3, (1100, 700), (X0, 450), n=2, dur=0.6, step=0.12, arc=40, size=70)
    big(fr, s, c('06_34', 'trente', -0.2), '30 %', x=X0 + 330, y=400, size=130, grad=REDG)
    tag(fr, s, c('06_34', 'revente', -0.2), 'À CHAQUE REVENTE', X0, 870, col=GOLD, size=52)
ev('pop', c('06_34', 'prend', -0.3), -15); ev('impact', c('06_34', 'trente', -0.2), -12); ev('coin', c('06_34', 'revente', 0), -14)

@sc('06_35')
def _(fr, s):
    t0 = TS['06_35']
    title(fr, s, t0, (('PLUS LES PRIX SONT FOUS...', WHITE),), y=150, size=70)
    k = e_out(prog(s, t0 + 0.3, 2.2))
    for n, (lab, col, x) in enumerate((('PRIX', GOLD, 780), ('PART DE ROBLOX', RED, 1300))):
        h = int(80 + 520 * k)
        paste(fr, panel(240, h, top=shade(col, 1.1), bot=shade(col, 0.8), r=24, ow=5, lip=8), x, 860 - h / 2)
        paste(fr, txt(lab, WHITE, 'lucky', 50), x, 920)
        arrow_to(fr, s, t0 + 0.5, x, 860 - h - 70, rot=90, col=col, w=120, h=80)
    cap(fr, s, c('06_35', 'roblox', -0.2), (('PLUS ROBLOX ', WHITE), ('GAGNE', RED)), y=1010, size=56, x=1040)
ev('riser', TS['06_35'] + 0.2, -20, d=1.6)

@sc('06_36')
def _(fr, s):
    t0, t7 = TS['06_36'], TS['06_37']
    ps, pa = pop(s, t0, 0.3)
    paste(fr, icard('hat', 'OBJET LIMITÉ', None, (60, 150, 255), 360, 400, 170, 44), 470, 540, scale=ps, alpha=pa)
    box = (820, 330, 1720, 760)
    chart_frame(fr, s, t0 + 0.1, box, xl='TEMPS', yl='PRIX')
    pts = [0.1, 0.18, 0.14, 0.3, 0.26, 0.45, 0.38, 0.6, 0.52, 0.74, 0.66, 0.9]
    linechart(fr, s, c('06_36', 'courbe', -0.2), 2.0, pts, box, col=GOLD)
    to = c('06_36', 'origine', -0.3)
    s2, a2 = pop(s, to, 0.3)
    paste(fr, panel(30, 30, top=WHITE, bot=WHITE, r=15, ow=5, lip=0, shine=False), box[0], box[3] - 43, scale=s2, alpha=a2)
    paste(fr, txt("PRIX D'ORIGINE", WHITE, 'lucky', 40), box[0] + 140, box[3] - 100, scale=s2, alpha=a2)
    tag(fr, s, c('06_36', 'historique', -0.2), 'SON HISTORIQUE', 1270, 880, col=GOLD, size=50)
    if s > t7:
        rnd = random.Random(3)
        for i in range(12):
            x = box[0] + 40 + i * 72; v = pts[i]
            up = i == 0 or pts[i] >= pts[i - 1]
            hh = 40 + rnd.uniform(10, 50)
            y = box[3] - (box[3] - box[1]) * v
            sc_, a_ = pop(s, t7 + 0.04 * i, 0.2)
            col = (60, 210, 90) if up else (255, 80, 80)
            paste(fr, panel(36, int(hh), top=col, bot=shade(col, 0.8), r=6, ow=3, lip=0, shine=False), x, y, scale=sc_, alpha=a_ * 0.95)
        title(fr, s, t7, (('COMME UNE ', WHITE), ('ACTION EN BOURSE', GREEN)), y=150, size=70)
ev('whoosh', TS['06_36'], -18); ev('pop', c('06_36', 'origine', -0.3), -15); ev('tick', TS['06_37'], -12)

@sc('06_38')
def _(fr, s):
    t0 = TS['06_38']
    bg_clip(fr, 'bank:maison', s - t0, dim=0.6, a=prog(s, t0, 0.3))
    title(fr, s, t0 + 0.05, (("SAUF QU'ICI...", WHITE),), y=150, size=74, t1=c('06_38', 'enfants', -0.4))
    title(fr, s, c('06_38', 'enfants', -0.3), (('BEAUCOUP DE JOUEURS SONT ', WHITE), ('DES ENFANTS', GOLD)), y=150, size=62)
    for i in range(7):
        ps, pa = pop(s, t0 + 0.2 + 0.08 * i, 0.3)
        shirt = [(60, 200, 120), (255, 90, 90), (60, 150, 255), (250, 200, 40), (170, 110, 255), (255, 150, 60), (60, 200, 200)][i]
        paste(fr, person('enfant', 40, shirt=shirt), 520 + i * 180, 620 + 15 * math.sin(s * 3 + i), scale=ps, alpha=pa)
ev('pop', TS['06_38'] + 0.2, -16); ev('impact', c('06_38', 'enfants', -0.3), -15)

@functools.lru_cache(None)
def warn_box(w=1000):
    h = 300
    im = panel(w, h, top=(255, 225, 80), bot=(245, 180, 30), r=30, ow=6, lip=12)
    d = ImageDraw.Draw(im)
    for i in range(-2, w // 40 + 2):
        d.polygon([(i * 40, 0), (i * 40 + 20, 0), (i * 40 - 10, 34), (i * 40 - 30, 34)], fill=(30, 30, 40))
    paste(im, icon('warn', 140), 110, 170)
    d.text((w / 2 + 70, 140), 'ATTENTION :', font=font('lucky', 60), anchor='mm', fill=(30, 30, 40))
    d.text((w / 2 + 70, 215), "RISQUE DE PERDRE DE L'ARGENT", font=font('lucky', 46), anchor='mm', fill=(30, 30, 40))
    return im

@sc('06_39')
def _(fr, s):
    t0 = TS['06_39']
    s1, a1 = pop(s, t0, 0.3)
    paste(fr, icon('chart', 170), 520, 330, scale=s1, alpha=a1)
    paste(fr, txt('TRADING POUR ADULTES', WHITE, 'lucky', 56), 1040, 330, scale=s1, alpha=a1)
    paste(fr, txt('OBLIGATION :', GOLD, 'lucky', 50), X0, 470, alpha=prog(s, c('06_39', 'obligation', -0.2), 0.3))
    s2, a2 = pop(s, c('06_39', 'prévenir', -0.3), 0.35)
    paste(fr, warn_box(), X0, 700, scale=s2, alpha=a2)
ev('pop', TS['06_39'], -16); ev('stamp', c('06_39', 'prévenir', -0.3), -13)

@sc('06_40')
def _(fr, s):
    t0 = TS['06_40']
    pmg(fr, prog(s, t0, 0.3))
    date_plate(fr, s, c('06_40', 'deux', -0.2), '2021', x=1620, y=150)
    k = e_back(prog(s, t0 + 0.1, 0.45))
    y = lerp(1300, 560, k)
    if k > 0:
        paste(fr, browser(1100, 640, "Boutique d'avatars", 'OBJETS LIMITÉS', (), None, (170, 110, 255)), X0, y)
        for i, ic in enumerate(('hat', 'crown', 'sword')):
            paste(fr, icard(ic, ['CHAPEAU', 'COURONNE', 'ÉPÉE'][i], None, [GOLD, (60, 150, 255), (255, 90, 90)][i], 290, 290, 120, 38), X0 - 330 + i * 330, y + 10)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        x0, x1, yy = X0 - 480, X0 + 480, y + 220
        for xx in range(int(x0), int(x1), 40): d.line([(xx, yy - 40), (xx + 22, yy - 40)], fill=(150, 156, 175, 255), width=5)
        for xx in range(int(x0), int(x1), 40): d.line([(xx, yy + 40), (xx + 22, yy + 40)], fill=(150, 156, 175, 255), width=5)
        fr.alpha_composite(lay)
    ta = c('06_40', 'aucun', -0.25)
    s2, a2 = pop(s, ta, 0.3)
    paste(fr, icon('warn', 110), X0 - 360, y + 220, scale=s2, alpha=a2 * 0.6)
    cross(fr, s, ta + 0.15, X0 - 360, y + 220, 160, rot=-30)
    stamp(fr, s, ta + 0.2, 'AUCUN AVERTISSEMENT', X0 + 90, y + 220, col=(255, 80, 80), rot=-4, size=66)
ev('whoosh', TS['06_40'] + 0.1, -17); ev('stamp', c('06_40', 'aucun', 0.0), -10)

@sc('06_41')
def _(fr, s):
    t0 = TS['06_41']
    tag(fr, s, c('06_41', 'treize', -0.25), '13 ANS', X0, 230, col=GOLD, size=110)
    tt = c('06_41', 'tombe', -0.2)
    u = prog(s, tt, 0.8)
    ps, pa = pop(s, t0 + 0.1, 0.3)
    paste(fr, person('ado', 44), X0, lerp(470, 760, e_inout(u)), scale=ps * lerp(1, 0.6, u), alpha=pa, rot=u * 200)
    tc = c('06_41', 'casino', -0.3)
    for i in range(7):
        s2, a2 = pop(s, tc + 0.05 * i, 0.25)
        paste(fr, chip([(220, 40, 50), (40, 40, 50), (40, 160, 70)][i % 3], 150), X0 - 330 + i * 110, 880 - (i % 2) * 30, scale=s2, alpha=a2)
    cap(fr, s, tc, (('CE ', WHITE), ('CASINO', RED)), y=150, size=70, x=X0 + 520)
    dark(fr, prog(s, TE['06_41'] - 0.5, 0.5), col=(0, 0, 0))
ev('whoosh', c('06_41', 'tombe', -0.2), -16); ev('impact', c('06_41', 'casino', -0.3), -14); ev('riser', TE['06_41'] - 1.2, -18, d=1.0)

# ======================================================== 07 : l'histoire de Jack
@sc('07_01')
def _(fr, s):
    t0, t2 = TS['07_01'], TS['07_02']
    pmg(fr, prog(s, t0, 0.3))
    s1, a1 = pop(s, t0 + 0.1, 0.35)
    paste(fr, icon('file', 280), X0, 480, scale=s1 * (1 - prog(s, t2, 0.3)), alpha=a1 * (1 - prog(s, t2, 0.3)), rot=-4)
    cap(fr, s, t0 + 0.2, (('UNE HISTOIRE ', WHITE), ('VRAIE', GOLD)), y=800, size=72, t1=t2 - 0.1)
    tj = c('07_02', 'jack', -0.3)
    spot(fr, s, tj - 0.2, X0)
    ps, pa = pop(s, tj, 0.35)
    paste(fr, person('ado', 64), X0, 600, scale=ps, alpha=pa)
    title(fr, s, tj, (("L'HISTOIRE DE ", WHITE), ('JACK', GOLD)), y=150, size=84)
    ta = c('07_02', 'australien', -0.3)
    s3, a3 = pop(s, ta, 0.3)
    paste(fr, icon('pin', 120), X0 + 300, 470, scale=s3, alpha=a3)
    paste(fr, txt('AUSTRALIE', WHITE, 'lucky', 60), X0 + 470, 600, scale=s3, alpha=a3)
    tag(fr, s, ta, 'UN ADO', X0 - 380, 470, col=GOLD, size=60)
    src(fr, 'Reconstitution · d’après People Make Games', a=pa)
ev('whoosh', TS['07_01'], -18); ev('pop', c('07_02', 'jack', -0.3), -13); ev('pop', c('07_02', 'australien', -0.3), -15)

@sc('07_04', off=0.45)
def _(fr, s):
    t0 = TS['07_04']; lt = s - t0
    ps, pa = pop(s, t0 + 0.45, 0.3)
    paste(fr, person('ado', 46), 470, 640, scale=ps, alpha=pa)
    tag(fr, s, t0 + 0.5, '13 ANS', 470, 330, col=GOLD, size=70)
    tvp(fr, s, 'clip:tour', lt, 1230, 470, 900, t0 + 0.55)
    ts = c('07_04', 'succès', -0.3)
    s2, a2 = pop(s, ts, 0.3)
    paste(fr, icon('trophy', 170), 1680, 220, scale=s2, alpha=a2, rot=-8)
    cap(fr, s, c('07_04', 'jeu', -0.2), (('SON JEU DEVIENT ', WHITE), ('UN PETIT SUCCÈS', GREEN)), y=930, size=62, x=1150)
ev('whoosh', TS['07_04'] + 0.4, -18); ev('ding', c('07_04', 'succès', -0.3), -13)

@sc('07_05')
def _(fr, s):
    t0 = TS['07_05']
    for i in range(9):
        ps, pa = pop(s, t0 + 0.05 * i, 0.25)
        paste(fr, coin(170), X0 + (i % 3 - 1) * 60, 760 - i * 34, scale=ps, alpha=pa)
    counter(fr, s, c('07_05', 'deux', -0.2), c('07_05', 'robux', 0.1), 200000, 0, '', ' R$', 'GAGNÉS', x=X0, y=300, size=160)
    coins_rain(fr, s, t0, n=24, seed=8, dur=2.0)
ev('coin', TS['07_05'], -12); ev('impact', c('07_05', 'robux', 0.1), -12)

@sc('07_07', off=-0.1)
def _(fr, s):
    t0 = TS['07_07']
    td = c('07_07', 'dépense', -0.3)
    for n, (lab, col, x) in enumerate((('RETIRER', (120, 126, 140), 700), ('DÉPENSER', (60, 210, 90), 1380))):
        ps, pa = pop(s, t0 + 0.1 * n, 0.3)
        pr = 0.92 if (n == 1 and td + 0.3 <= s < td + 0.42) else 1.0
        paste(fr, panel(520, 150, top=shade(col, 1.1), bot=shade(col, 0.82), r=34, lip=12), x, 520, scale=ps * pr, alpha=pa)
        paste(fr, txt(lab, WHITE, 'lucky', 72), x, 512, scale=ps * pr, alpha=pa)
    cross(fr, s, c('07_07', 'retirer', 0.1), 700, 520, 480, rot=-8)
    u = e_inout(prog(s, td - 0.3, 0.6))
    if s > t0: paste(fr, cursor(100), lerp(1000, 1420, u), lerp(900, 560, u))
    title(fr, s, t0, (('AU LIEU DE LES ', WHITE), ('RETIRER...', GOLD)), y=180, size=72)
ev('pop', TS['07_07'], -16); ev('stamp', c('07_07', 'retirer', 0.1), -15); ev('click', c('07_07', 'dépense', 0.0), -10)

@sc('07_08')
def _(fr, s):
    t0 = TS['07_08']
    cards(fr, s, [(c('07_08', 'visages', -0.3), 'people', 'DES VISAGES', None, (255, 150, 60)),
                  (c('07_08', 'chapeau', -0.3), 'hat', 'UN CHAPEAU', None, (60, 150, 255)),
                  (c('07_08', 'gros', -0.3), 'crown', 'OBJET DE\nCOLLECTION', None, GOLD)], y=600, w=400, h=430, gap=40, isz=180, tsize=44)
    f = 1 - 0.18 * e_out(prog(s, c('07_08', 'visages', -0.2), 0.5)) - 0.15 * e_out(prog(s, c('07_08', 'chapeau', -0.2), 0.5)) - 0.27 * e_out(prog(s, c('07_08', 'gros', -0.2), 0.5))
    progress(fr, s, t0, f, x=X0, y=210, w=1000, h=70, col=GOLD, frac0=f, t_fill=0.01)
    paste(fr, txt('SES ROBUX', WHITE, 'lucky', 48), 400, 210, alpha=prog(s, t0, 0.3))
ev('pop', c('07_08', 'visages', -0.3), -15); ev('pop', c('07_08', 'chapeau', -0.3), -15); ev('pop', c('07_08', 'gros', -0.3), -14)

@sc('07_09')
def _(fr, s):
    t0, t10 = TS['07_09'], TS['07_10']
    date_plate(fr, s, t0 + 0.05, "À L'ÉPOQUE", y=150)
    tc = c('07_09', 'cent', -0.3)
    k = e_inout(prog(s, c('07_10', 'dépensant', -0.2), 1.2))
    f = lerp(0.62, 0.4, k)
    col = (255, 80, 80) if f < 0.5 else GOLD
    progress(fr, s, t0 + 0.2, f, x=X0, y=520, w=1200, h=100, col=col, mark=0.5, mark_lab=None, frac0=f, t_fill=0.01)
    s2, a2 = pop(s, tc, 0.3)
    paste(fr, txt('100 000 R$', WHITE, 'lucky', 64), X0, 360, scale=s2, alpha=a2)
    paste(fr, txt('MINIMUM POUR RETIRER', GOLD, 'lucky', 48), X0, 700, scale=s2, alpha=a2)
    s3, a3 = pop(s, c('07_10', 'minimum', -0.3), 0.3)
    paste(fr, icon('lock', 150), X0 + 720, 520, scale=s3, alpha=a3)
    cap(fr, s, c('07_10', 'minimum', -0.2), (('JACK PASSE ', WHITE), ('SOUS LE MINIMUM', RED)), y=900, size=68)
ev('pop', TS['07_09'], -16); ev('tick', c('07_09', 'cent', -0.3), -12); ev('buzz', c('07_10', 'minimum', -0.3), -12)

@sc('07_11')
def _(fr, s):
    t0, t12 = TS['07_11'], TS['07_12']
    if s < t12:
        dark(fr, 0.25 + 0.4 * prog(s, TE['07_11'], 0.9))
        counter(fr, s, c('07_11', 'environ', -0.2), c('07_11', 'australiens', 0.1), 1000, 0, '≈ ', ' $', 'AUSTRALIENS', x=X0, y=430, size=190)
        tag(fr, s, t0 + 0.1, 'CE QUI AURAIT PU ÊTRE', X0, 220, col=WHITE, size=54)
    else:
        dark(fr, 0.65)
        flash(fr, s, t12, 0.2)
        big(fr, s, t12, '0 $', x=X0, y=460, size=300, grad=REDG)
        tag(fr, s, t12 + 0.3, 'ZÉRO', X0, 730, col=WHITE, size=80)
ev('coin', c('07_11', 'environ', -0.2), -14); ev('impact', TS['07_12'], -8); ev('flash', TS['07_12'], -14)

@sc('07_14', off=0.25)
def _(fr, s):
    t0, t5, t6 = TS['07_14'], TS['07_15'], TS['07_16']
    if s < t6:
        two_av(fr, s, t0 + 0.25, 'createur', 'ado', y=620, xl=560, xr=1520)
        tag(fr, s, c('07_14', 'ami', -0.2), 'UN « AMI » ?', 560, 330, col=GOLD, size=60)
        te = c('07_14', 'envoie', -0.2)
        u = e_inout(prog(s, te, 0.8))
        virus = s > t5 + 0.1
        if s > te:
            x, y = lerp(640, 1440, u), 560 - 160 * math.sin(u * math.pi)
            if virus:
                dx, dy = shake_offset(s, t5 + 0.1, 0.4, 14)
                paste(fr, icon('virus', 200), x + dx, y + dy)
            else:
                paste(fr, icon('file', 170), x, y, rot=-u * 10)
        if virus:
            flash(fr, s, t5 + 0.1, 0.2, 120)
            stamp(fr, s, t5 + 0.15, 'PIÉGÉ', 1440, 330, col=(255, 80, 80), rot=-8, size=100)
        cap(fr, s, te, (('IL LUI ENVOIE ', WHITE), ('UN FICHIER', GOLD)), y=920, size=64, t1=t5)
    else:
        k = e_back(prog(s, t6, 0.35))
        paste(fr, panel(700, 460, top=(58, 66, 100), bot=(34, 40, 66), r=34, ow=6, lip=12), X0, 520, scale=k)
        paste(fr, person('ado', 34), X0 - 180, 520, scale=k)
        paste(fr, txt('COMPTE', WHITE, 'lucky', 54), X0 + 140, 440, scale=k)
        paste(fr, txt('DE JACK', GOLD, 'lucky', 54), X0 + 140, 510, scale=k)
        tp = c('07_16', 'piraté', -0.2)
        stamp(fr, s, tp, 'PIRATÉ', X0 + 140, 620, col=(255, 80, 80), rot=-6, size=70)
        tr = c('07_16', 'revendus', -0.4)
        for i, ic in enumerate(('hat', 'crown', 'people')):
            u = prog(s, tr + 0.15 * i, 0.9)
            if u > 0:
                paste(fr, icon(ic, 130), lerp(X0 + 200, 1780, e_inout(u)), lerp(520, 200 + i * 220, e_inout(u)), alpha=1 - 0.3 * u, rot=u * 30)
        cap(fr, s, tr, (('SES OBJETS ', WHITE), ('REVENDUS', RED)), y=900, size=68)
ev('whoosh', c('07_14', 'envoie', -0.2), -17); ev('glitch', TS['07_15'] + 0.1, -11); ev('stamp', TS['07_15'] + 0.15, -12)
ev('pop', TS['07_16'], -15); ev('stamp', c('07_16', 'piraté', -0.2), -12); ev('whoosh', c('07_16', 'revendus', -0.4), -17)

@sc('07_17')
def _(fr, s):
    t0 = TS['07_17']
    ctx(fr, 'SELON JACK, DANS L’ENQUÊTE DE PEOPLE MAKE GAMES')
    title(fr, s, t0 + 0.05, (('SELON JACK...', GOLD),), y=150, size=74)
    s1, a1 = pop(s, t0 + 0.2, 0.3)
    paste(fr, icon('bank', 220), 520, 560, scale=s1, alpha=a1)
    paste(fr, txt('ROBLOX', RED, 'lucky', 56), 520, 760, scale=s1, alpha=a1)
    for i, t in enumerate((c('07_17', 'répondu', -0.2), c('07_17', 'reprises', -0.3), c('07_17', 'rien', -0.3))):
        k = e_back(prog(s, t, 0.35))
        if k > 0: paste(fr, bubble('On ne peut rien faire.', size=50), 1160 + i * 40, 330 + i * 190, scale=k, rot=2 - 2 * i)
    tag(fr, s, c('07_17', 'aurait', -0.1), 'RÉPONSE RAPPORTÉE PAR JACK', 1200, 960, col=SOFT, size=38)
ev('pop', c('07_17', 'répondu', -0.2), -15); ev('pop', c('07_17', 'reprises', -0.3), -15); ev('pop', c('07_17', 'rien', -0.3), -15)

@sc('07_19', off=-0.1)
def _(fr, s):
    t0, t20, t21 = TS['07_19'], TS['07_20'], TS['07_21']
    lt = s - t0
    gone = s > c('07_21', 'supprimé', -0.3)
    if s < t20 + 0.05 or not gone:
        tvp(fr, s, 'clip:cafe', lt, X0, 460, 940, t0 - 0.1, grey=prog(s, t20, 0.2) * 0.9)   # son jeu : le salon de coiffure filmé par la chaîne
    cap(fr, s, t0, (('IL LUI RESTE ', WHITE), ('SON JEU ?', GOLD)), y=920, size=68, t1=t20)
    stamp(fr, s, t20, 'NON', X0 + 380, 280, col=(255, 80, 80), rot=-10, size=140)
    if gone:
        k = e_back(prog(s, c('07_21', 'supprimé', -0.3), 0.3))
        paste(fr, panel(940, 560, top=(70, 76, 96), bot=(40, 44, 60), r=40, ow=7, lip=14), X0, 470, scale=k)
        paste(fr, icon('ban', 200), X0, 420, scale=k)
        paste(fr, txt('JEU SUPPRIMÉ', WHITE, 'lucky', 80), X0, 610, scale=k)
ev('whoosh', TS['07_19'] - 0.1, -18); ev('stamp', TS['07_20'], -9); ev('glitch', c('07_21', 'supprimé', -0.3), -12)

@sc('07_21', off=1.6)
def _(fr, s):
    t0, t22 = TS['07_21'], TS['07_22']
    s1, a1 = pop(s, t0 + 1.6, 0.3)
    paste(fr, panel(460, 300, top=(70, 76, 96), bot=(40, 44, 60), r=30, ow=6, lip=10), 500, 430, scale=s1, alpha=a1)
    paste(fr, icon('ban', 120), 500, 400, scale=s1, alpha=a1)
    paste(fr, txt('JEU SUPPRIMÉ', WHITE, 'lucky', 44), 500, 510, scale=s1, alpha=a1)
    tb = c('07_21', 'bibliothèque', -0.3)
    k = e_back(prog(s, tb, 0.4))
    if k > 0:
        paste(fr, panel(780, 520, top=(245, 247, 252), bot=(225, 230, 242), r=30, ow=6, lip=12, shine=False), 1330, lerp(1300, 520, k))
        paste(fr, txt('BIBLIOTHÈQUE', (30, 36, 60), 'lucky', 60, sw=0), 1330, lerp(1300, 330, k))
        paste(fr, txt('OFFICIELLE DE ROBLOX', (60, 170, 255), 'lucky', 46, sw=0), 1330, lerp(1300, 395, k))
        for i in range(3):
            paste(fr, tile(130, [GOLD, (255, 90, 90), (60, 170, 255)][i]), 1150 + i * 180, lerp(1300, 560, k))
        arrow_to(fr, s, tb + 0.4, 850, 520, rot=180, col=RED, w=200, h=100)
    tp = c('07_22', 'quelqu', -0.3)
    s2, a2 = pop(s, tp, 0.35)
    paste(fr, person('pirate', 40), 1830, 700, scale=s2, alpha=a2)
    stamp(fr, s, c('07_22', 'droit', -0.3), 'SANS EN AVOIR LE DROIT', 1250, 900, col=(255, 80, 80), rot=-4, size=62)
ev('whoosh', c('07_21', 'bibliothèque', -0.3), -17); ev('pop', c('07_22', 'quelqu', -0.3), -15); ev('stamp', c('07_22', 'droit', -0.3), -11)

@sc('07_23')
def _(fr, s):
    t0 = TS['07_23']
    ps, pa = pop(s, t0, 0.3)
    paste(fr, rich((('UN SUCCÈS', GREEN), ('  +  ', WHITE), ('200 000 R$', GOLD)), 'lucky', 70), X0, 220, scale=ps, alpha=pa)
    ta = c('07_23', 'arrivée', -0.3)
    tag(fr, s, ta, "À L'ARRIVÉE :", X0, 350, col=WHITE, size=58)
    cards(fr, s, [(c('07_23', 'zéro', -0.3), 'dollar', '0 $', None, (255, 80, 80)),
                  (c('07_23', 'objets', -0.4), 'hat', "PLUS D'OBJETS", None, (255, 80, 80)),
                  (c('07_23', 'jeu', -0.3), 'ban', 'PLUS DE JEU', None, (255, 80, 80))], y=670, w=380, h=400, gap=40, isz=170, tsize=44)
ev('pop', TS['07_23'], -15); ev('stamp', c('07_23', 'zéro', -0.3), -12); ev('stamp', c('07_23', 'objets', -0.4), -13); ev('stamp', c('07_23', 'jeu', -0.3), -12)

@sc('07_24')
def _(fr, s):
    t0 = TS['07_24']
    pmg(fr, prog(s, t0, 0.3))
    u = e_inout(prog(s, c('07_24', 'passé', -0.2), 1.6))
    paste(fr, person('ado', 44), lerp(520, 1180, u), 640 - 20 * abs(math.sin(s * 9)) * (0 < u < 1))
    s1, a1 = pop(s, t0 + 0.1, 0.3)
    paste(fr, coin(160), 400, 330, scale=s1, alpha=a1 * (1 - 0.6 * u))
    cross(fr, s, c('07_24', 'passé', 0.2), 400, 330, 200, rot=-30)
    s2, a2 = pop(s, c('07_24', 'autre', -0.3), 0.35)
    paste(fr, icard('gear', 'UN AUTRE\nLOGICIEL', None, (60, 170, 255), 380, 420, 170, 44), 1560, 560, scale=s2, alpha=a2)
ev('whoosh', c('07_24', 'passé', -0.2), -18); ev('pop', c('07_24', 'autre', -0.3), -14)

@sc('07_25')
def _(fr, s):
    t0 = TS['07_25']
    tb = c('07_25', 'bas', -0.3)
    s1, a1 = pop(s, t0 + 0.1, 0.3)
    paste(fr, panel(560, 150, top=(60, 170, 255), bot=(30, 110, 210), r=26, lip=10), 760, 420, scale=s1, alpha=a1, rot=-3)
    paste(fr, txt('DEVEX', WHITE, 'lucky', 72), 760, 412, scale=s1, alpha=a1, rot=-3)
    arrow_to(fr, s, t0 + 0.2, 1130, 420, rot=0, col=(60, 170, 255), w=200, h=110)
    tag(fr, s, tb, 'TAUX TRÈS BAS', 760, 560, col=RED, size=56)
    tc = c('07_25', 'chemin', -0.4)
    s2, a2 = pop(s, tc, 0.35)
    paste(fr, panel(560, 150, top=(70, 70, 86), bot=(40, 40, 52), r=26, lip=10), 1300, 760, scale=s2, alpha=a2, rot=4)
    paste(fr, txt('UN AUTRE CHEMIN', WHITE, 'lucky', 54), 1300, 752, scale=s2, alpha=a2, rot=4)
    arrow_to(fr, s, tc + 0.2, 1680, 800, rot=-20, col=(150, 150, 170), w=200, h=110)
    paste(fr, txt('?', GOLD, 'lucky', 160), 1800, 600 + 10 * math.sin(s * 4), alpha=a2)
ev('pop', TS['07_25'] + 0.1, -16); ev('buzz', c('07_25', 'bas', -0.3), -16); ev('whoosh', c('07_25', 'chemin', -0.4), -16)

@sc('07_26')
def _(fr, s):
    t0 = TS['07_26']
    pmg(fr, prog(s, t0, 0.3))
    dark(fr, 0.45 * prog(s, t0, 0.5), col=(0, 0, 0))
    tm = min(c('07_26', 'marché', -0.3), t0 + 0.25)
    title(fr, s, tm, (('UN ', WHITE), ('MARCHÉ NOIR', RED)), y=150, size=90)
    ts_ = min(c('07_26', 'sites', -0.3), t0 + 0.7)
    s1, a1 = pop(s, ts_, 0.3)
    paste(fr, icard('globe', 'DES SITES\nNON OFFICIELS', None, (90, 96, 120), 360, 400, 160, 40), 1680, 560, scale=s1, alpha=a1)
    tr = c('07_26', 'revendent', -0.3)
    two_av(fr, s, tr - 0.1, 'pirate', 'pirate', y=640, xl=560, xr=1180, k=44)
    for r in range(3):
        coin_flow(fr, s, tr + 0.2 + r * 1.0, (620, 560), (1120, 560), n=4, dur=0.7, step=0.1, arc=140, size=80)
        u = prog(s, tr + 0.6 + r * 1.0, 0.7)
        if 0 < u < 1: paste(fr, icon('hat', 110), lerp(1120, 620, e_inout(u)), 600 + 140 * math.sin(u * math.pi))
    te = c('07_26', 'éviter', -0.3)
    s2, a2 = pop(s, te, 0.3)
    paste(fr, icon('bank', 170), 870, 330, scale=s2, alpha=a2 * 0.75)
    cross(fr, s, te + 0.15, 870, 330, 240, rot=-30)
    tag(fr, s, te + 0.2, 'SANS PASSER PAR ROBLOX', 870, 900, col=GOLD, size=50)
ev('impact', min(c('07_26', 'marché', -0.3), TS['07_26'] + 0.25), -12); ev('pop', min(c('07_26', 'sites', -0.3), TS['07_26'] + 0.7), -15); ev('coin', c('07_26', 'revendent', 0), -15); ev('stamp', c('07_26', 'éviter', -0.15), -14)

@sc('07_27')
def _(fr, s):
    t0 = TS['07_27']
    dark(fr, 0.5)
    stamp(fr, s, c('07_27', 'aucun', -0.25), 'AUCUN NOM', X0, 380, col=(90, 96, 120), rot=-6, size=120)
    s2, a2 = pop(s, c('07_27', 'déconseille', -0.3), 0.3)
    paste(fr, icon('ban', 170), X0 - 300, 680, scale=s2, alpha=a2)
    paste(fr, txt("N'Y VA PAS", RED, 'lucky', 100), X0 + 110, 680, scale=s2, alpha=a2)
ev('stamp', c('07_27', 'aucun', -0.25), -11); ev('buzz', c('07_27', 'déconseille', -0.3), -14)

@sc('07_28')
def _(fr, s):
    t0 = TS['07_28']
    title(fr, s, t0, (('3 BONNES RAISONS ', WHITE), ("DE NE PAS Y ALLER", RED)), y=150, size=64)
    cards(fr, s, [(c('07_28', 'interdit', -0.3), 'law', 'INTERDIT', 'RÈGLES DE ROBLOX', (255, 80, 80)),
                  (c('07_28', 'banni', -0.3), 'ban', 'COMPTE BANNI', None, (255, 80, 80)),
                  (c('07_28', 'arnaqueurs', -0.3), 'virus', 'ARNAQUES\nET VIRUS', None, (255, 80, 80))], y=600, w=400, h=440, gap=40, isz=180, tsize=46)
ev('stamp', c('07_28', 'interdit', -0.3), -13); ev('stamp', c('07_28', 'banni', -0.3), -13); ev('stamp', c('07_28', 'arnaqueurs', -0.3), -13)

@sc('07_29')
def _(fr, s):
    t0 = TS['07_29']
    title(fr, s, t0, (('LEUR EXISTENCE ', WHITE), ('EN DIT LONG', GOLD)), y=150, size=70, t1=c('07_29', 'quand', -0.2))
    title(fr, s, c('07_29', 'quand', -0.1), (('MONNAIE RACHETÉE ', WHITE), ('TROP BAS', RED)), y=150, size=70)
    s1, a1 = pop(s, t0 + 0.1, 0.3)
    paste(fr, panel(150, 520, top=(150, 156, 175), bot=(100, 106, 125), r=20, ow=6, lip=10), X0, 600, scale=s1, alpha=a1)
    paste(fr, txt('RÈGLES', WHITE, 'lucky', 44), X0, 600, scale=s1, alpha=a1, rot=90)
    tc = c('07_29', 'contourner', -0.4)
    u = prog(s, tc, 1.4)
    if s > t0:
        if u <= 0:
            paste(fr, coin(150), 520, 640 + 8 * math.sin(s * 5))
        else:
            a = math.pi * e_inout(u)
            paste(fr, coin(150), X0 - 520 * math.cos(a), 640 - 420 * math.sin(a))
    tag(fr, s, tc + 0.4, 'ON CONTOURNE LE SYSTÈME', X0, 950, col=GOLD, size=56)
ev('pop', TS['07_29'] + 0.1, -16); ev('whoosh', c('07_29', 'contourner', -0.4), -15)

# ======================================================== 08 : les parents, la machine se grippe
@sc('08_01')
def _(fr, s):
    t0, t2 = TS['08_01'], TS['08_02']
    bg_clip(fr, 'bank:ecole', s - t0, dim=0.62, a=prog(s, t0, 0.3))
    ps, pa = pop(s, t0, 0.3)
    fade = 1 - prog(s, t2 - 0.1, 0.3)
    paste(fr, person('createur', 50), 700, 620, scale=ps, alpha=pa * (0.4 + 0.6 * fade))
    title(fr, s, t0 + 0.1, (('PARFOIS, CE NE SONT PAS ', WHITE), ('LES CRÉATEURS', GREEN)), y=150, size=64, t1=t2 - 0.1)
    s2, a2 = pop(s, t2, 0.3)
    paste(fr, person('parent', 44), 1330, 620, scale=s2, alpha=a2)
    paste(fr, person('parent', 40, shirt=(230, 90, 60)), 1560, 640, scale=s2, alpha=a2)
    title(fr, s, t2, (('CE SONT ', WHITE), ('LES PARENTS', GOLD)), y=150, size=84)
ev('pop', TS['08_01'], -16); ev('impact', TS['08_02'], -13)

@sc('08_03')
def _(fr, s):
    t0 = TS['08_03']
    ctx(fr, 'SELON CTV NEWS')
    date_plate(fr, s, t0 + 0.05, 'NOVEMBRE 2026', y=170)
    th = c('08_03', 'halifax', -0.3)
    s1, a1 = pop(s, th, 0.35)
    paste(fr, icon('globe', 300), X0 - 250, 580, scale=s1, alpha=a1, rot=(s - th) * 20)
    paste(fr, icon('pin', 170), X0 - 200, 440, scale=pop(s, th + 0.2, 0.3)[0], alpha=a1)
    paste(fr, txt('HALIFAX', WHITE, 'lucky', 90), X0 + 260, 540, scale=s1, alpha=a1)
    paste(fr, txt('CANADA', GOLD, 'lucky', 64), X0 + 260, 640, scale=s1, alpha=pop(s, c('08_03', 'canada', -0.2), 0.3)[1])
ev('pop', TS['08_03'], -16); ev('whoosh', c('08_03', 'halifax', -0.3), -16)

@sc('08_04')
def _(fr, s):
    t0 = TS['08_04']
    ctx(fr, 'SELON CTV NEWS')
    dark(fr, 0.3)
    s1, a1 = pop(s, t0 + 0.1, 0.35)
    paste(fr, icon('tablet', 420), 600, 540, scale=s1, alpha=a1)
    if a1 > 0:
        paste(fr, txt('BOUTIQUE', WHITE, 'lucky', 40), 600, 440, scale=s1, alpha=a1)
        paste(fr, coin(130), 600, 560, scale=s1 * (1 + 0.06 * math.sin(s * 8)), alpha=a1)
    tag(fr, s, c('08_04', 'neuf', -0.2), 'UN GARÇON DE 9 ANS', 600, 250, col=GOLD, size=56)
    tn = c('08_04', 'dépense', -0.2)
    for i in range(12):
        tt = tn + 0.45 * i
        if s < tt: continue
        k = e_back(prog(s, tt, 0.25))
        row = i % 6
        paste(fr, notif('Achat confirmé'), 1320 + (i // 6) * 40, 300 + row * 115 + (i // 6) * 20, scale=k)
    counter(fr, s, c('08_04', 'environ', -0.2), c('08_04', 'canadiens', 0.1), 28000, 0, '≈ ', ' $', 'CANADIENS', x=600, y=900, size=110, lab_size=44)
    tag(fr, s, c('08_04', 'été', -0.2), "TOUT L'ÉTÉ", 1480, 200, col=WHITE, size=52)
    tag(fr, s, c('08_04', 'familial', -0.2), 'TABLETTE FAMILIALE + PAIEMENT ENREGISTRÉ', 1300, 1000, col=SOFT, size=38)
ev('pop', TS['08_04'] + 0.1, -15)

def _ding_events():
    tn = c('08_04', 'dépense', -0.2)
    for i in range(12): ev('ding', tn + 0.45 * i, -20 - (i % 3))
_ding_events()

@sc('08_05')
def _(fr, s):
    t0 = TS['08_05']
    title(fr, s, t0, (('SUR CES ', WHITE), ('28 000 $', GOLD)), y=180, size=74)
    hbars(fr, s, [(t0 + 0.3, 'TOTAL', 28000, GOLD), (c('08_05', 'environ', -0.2), 'ROBLOX', 20000, (255, 80, 80))],
          x0=560, y0=470, bw=950, bh=120, gap=90, unit='$', vmax=28000)
    tag(fr, s, c('08_05', 'roblox', 0.0), '≈ 70 % POUR ROBLOX', X0, 900, col=WHITE, size=54)
ev('whoosh', TS['08_05'], -18); ev('impact', c('08_05', 'environ', 0.4), -13)

@sc('08_06')
def _(fr, s):
    t0 = TS['08_06']
    title(fr, s, t0, (('LES AUTRES ÉDITEURS : ', WHITE), ('REMBOURSÉ', GREEN)), y=170, size=68)
    tr = c('08_06', 'rembourser', -0.3)
    for i in range(4):
        ps, pa = pop(s, t0 + 0.2 + 0.12 * i, 0.3)
        x = 520 + i * 300
        paste(fr, panel(250, 250, top=(70, 80, 110), bot=(40, 46, 70), r=26, ow=5, lip=8), x, 520, scale=ps, alpha=pa)
        paste(fr, icon('play', 120), x, 500, scale=ps, alpha=pa)
        s2, a2 = pop(s, tr + 0.08 * i, 0.25)
        paste(fr, check_icon(90), x + 90, 420, scale=s2, alpha=a2)
    ps, pa = pop(s, tr + 0.5, 0.3)
    paste(fr, panel(250, 250, top=(255, 90, 90), bot=(200, 40, 50), r=26, ow=5, lip=8), 1720, 520, scale=ps, alpha=pa)
    paste(fr, txt('ROBLOX', WHITE, 'lucky', 50), 1720, 520, scale=ps, alpha=pa)
    paste(fr, txt('?', GOLD, 'lucky', 120), 1810, 400, scale=ps, alpha=pa)
ev('pop', TS['08_06'] + 0.2, -16); ev('ding', c('08_06', 'rembourser', -0.3), -14)

@sc('08_07')
def _(fr, s):
    t0 = TS['08_07']
    ctx(fr, 'SELON CTV NEWS · RÉSUMÉ EN FRANÇAIS')
    k = e_back(prog(s, t0 + 0.1, 0.45))
    tv_ = min(c('08_07', 'vendeur', -0.5), t0 + 1.4)
    up = e_inout(prog(s, tv_ - 0.4, 0.5))
    if k > 0:
        card = press('CTV NEWS', 'NOV. 2026', ('Réponse de Roblox à la famille :', 'achats faits via un tiers,', 'voir avec le vendeur.'))
        paste(fr, card, X0, lerp(1300, lerp(520, 330, up), k), scale=lerp(1, 0.72, up))
    if s > tv_ - 0.1:
        s1, a1 = pop(s, tv_ - 0.1, 0.3)
        paste(fr, icon('bank', 170), 700, 800, scale=s1, alpha=a1)
        paste(fr, txt('ROBLOX', RED, 'lucky', 48), 700, 940, scale=s1, alpha=a1)
        arrow_to(fr, s, tv_ + 0.1, X0, 800, col=WHITE, w=240, h=120)
        s2, a2 = pop(s, min(c('08_07', 'apple', -0.3), t0 + 1.9), 0.3)
        paste(fr, icon('tablet', 180), 1380, 800, scale=s2, alpha=a2)
        paste(fr, txt('LE VENDEUR (APPLE)', WHITE, 'lucky', 46), 1380, 950, scale=s2, alpha=a2)
ev('whoosh', TS['08_07'] + 0.1, -17); ev('pop', min(c('08_07', 'vendeur', -0.5), TS['08_07'] + 1.4) - 0.1, -15); ev('pop', min(c('08_07', 'apple', -0.3), TS['08_07'] + 1.9), -15)

@sc('08_08')
def _(fr, s):
    t0 = TS['08_08']
    s1, a1 = pop(s, t0 + 0.05, 0.3)
    paste(fr, icon('clock', 150), 520, 300, scale=s1, alpha=a1)
    paste(fr, txt("À L'HEURE OÙ ON ENREGISTRE", WHITE, 'lucky', 52), 1080, 300, scale=s1, alpha=a1)
    s2, a2 = pop(s, min(c('08_08', 'remboursement', -0.3), t0 + 0.3), 0.35)
    paste(fr, panel(1180, 300, top=(58, 66, 100), bot=(34, 40, 66), r=34, ow=6, lip=12), X0, 620, scale=s2, alpha=a2)
    paste(fr, txt('REMBOURSEMENT PAR ROBLOX', WHITE, 'lucky', 58), X0, 560, scale=s2, alpha=a2)
    stamp(fr, s, c('08_08', 'annoncé', -0.3), 'AUCUN ANNONCÉ', X0, 670, col=(255, 80, 80), rot=-3, size=66)
ev('pop', TS['08_08'], -16); ev('stamp', c('08_08', 'annoncé', -0.3), -12)

@sc('08_09')
def _(fr, s):
    t0, t10 = TS['08_09'], TS['08_10']
    ctx(fr, 'CONSEIL')
    title(fr, s, t0 + 0.05, (('TU AS DES ', WHITE), ('PETITS FRÈRES OU SŒURS ?', GOLD)), y=140, size=60)
    k = e_back(prog(s, c('08_09', 'parents', -0.3), 0.45))
    if k > 0:
        y = lerp(1300, 580, k)
        paste(fr, settings_panel(), X0, y)
        for i, (t, on) in enumerate(((c('08_09', 'limite', -0.2), True), (c('08_09', 'bloquer', -0.1), True), (c('08_09', 'android', -0.2), True))):
            st = s > t + 0.2
            paste(fr, toggle(st), X0 + 400, y - 305 + 215 + i * 135)
            if st and i > 0: paste(fr, txt('BLOQUÉ', (220, 40, 50), 'lucky', 40, sw=0, shadow=False), X0 + 200, y - 305 + 215 + i * 135)
            if st and i == 0: paste(fr, txt('ACTIVÉE', (30, 160, 60), 'lucky', 40, sw=0, shadow=False), X0 + 200, y - 305 + 215)
    if s > t10:
        s3, a3 = pop(s, t10, 0.3)
        paste(fr, icon('clock', 160), 1700, 880, scale=s3, alpha=a3)
        stamp(fr, s, t10 + 0.1, '2 MINUTES', 1460, 960, col=(60, 210, 90), rot=-5, size=64)
ev('pop', c('08_09', 'parents', -0.3), -15)
for _w in ('limite', 'bloquer', 'android'): ev('click', c('08_09', _w, 0.0), -11)
ev('stamp', TS['08_10'] + 0.1, -12)

@sc('08_11')
def _(fr, s):
    t0 = TS['08_11']
    date_plate(fr, s, c('08_11', 'deux', -0.2), '2026', y=170)
    tg = c('08_11', 'grippe', -0.2)
    jam = prog(s, tg, 0.2)
    r = (s - t0) * 140 * (1 - jam) + (tg - t0) * 140 * jam
    dx, dy = shake_offset(s, tg, 0.4, 14)
    s1, a1 = pop(s, t0, 0.3)
    paste(fr, icon('gear', 330), X0 - 170 + dx, 560 + dy, scale=s1, alpha=a1, rot=r)
    paste(fr, icon('gear', 250), X0 + 150 + dx, 440 + dy, scale=s1, alpha=a1, rot=-r * 1.3 + 15)
    if s > tg:
        rnd = random.Random(int(s * 10))
        for i in range(6):
            paste(fr, sparkle(56, GOLD), X0 + rnd.uniform(-120, 120), 500 + rnd.uniform(-80, 80), alpha=max(0, 1 - prog(s, tg, 1.2)))
    cap(fr, s, tg, (('LA MACHINE ', WHITE), ('SE GRIPPE', RED)), y=880, size=80)
ev('pop', TS['08_11'], -16); ev('scratch', c('08_11', 'grippe', -0.2), -12); ev('impact', c('08_11', 'grippe', -0.1), -14)

@sc('08_12')
def _(fr, s):
    t0 = TS['08_12']
    title(fr, s, t0, (('JOUEURS PAR JOUR ', WHITE), ('DE JUILLET À SEPTEMBRE', GOLD)), y=170, size=58)
    hbars(fr, s, [(c('08_12', 'cinquante', -0.8), '2025', 151, (60, 170, 255)), (c('08_12', 'trente', -0.5), '2026', 138, (255, 80, 80))],
          x0=600, y0=460, bw=980, bh=130, gap=100, unit='M', vmax=160)
    src(fr, 'Source : Roblox, résultats du 3e trimestre 2026', a=prog(s, t0, 0.4))
ev('whoosh', TS['08_12'], -18); ev('pop', c('08_12', 'cinquante', -0.8), -15); ev('buzz', c('08_12', 'trente', -0.5), -15)

@sc('08_13')
def _(fr, s):
    t0 = TS['08_13']
    cols = [(TS['08_13'], '−9 %', 'JOUEURS\nPAR JOUR'), (c('08_14', 'douze', -0.3), '−12 %', 'ACHATS\nDE ROBUX'), (c('08_15', 'seize', -0.3), '−16 %', 'JOUEURS\nQUI PAIENT')]
    for i, (t, v, lab) in enumerate(cols):
        ps, pa = pop(s, t, 0.3)
        if pa <= 0: continue
        x = 600 + i * 450
        dx, dy = shake_offset(s, t + 0.05)
        paste(fr, panel(400, 520, top=(58, 66, 100), bot=(34, 40, 66), r=34, ow=6, lip=12), x, 560, scale=ps, alpha=pa)
        paste(fr, icon('down', 130), x, 380, scale=ps, alpha=pa)
        paste(fr, rich(((v, WHITE),), 'lucky', 120, grad=REDG), x + dx, 560 + dy, scale=ps, alpha=pa)
        for j, ln in enumerate(lab.split('\n')):
            paste(fr, txt(ln, WHITE, 'lucky', 44), x, 690 + j * 52, scale=ps, alpha=pa)
    src(fr, 'Source : Roblox, résultats du 3e trimestre 2026', a=1.0)
ev('impact', TS['08_13'], -11); ev('impact', c('08_14', 'douze', -0.3), -12); ev('impact', c('08_15', 'seize', -0.3), -12)

@sc('08_16')
def _(fr, s):
    t0 = TS['08_16']
    ctx(fr, 'SELON ROBLOX')
    title(fr, s, t0, (('LES EXPLICATIONS ', WHITE), ('DE ROBLOX', GOLD)), y=150, size=70)
    cards(fr, s, [(c('08_16', 'vérifications', -0.3), 'idcard', "VÉRIFICATIONS\nD'ÂGE", None, (60, 170, 255)),
                  (c('08_16', 'parce', -0.2), 'trophy', '2025 : ANNÉE\nDE FOLIE', 'DIFFICILE À BATTRE', GOLD)], y=600, w=460, h=460, gap=80, isz=190, tsize=46)
ev('pop', c('08_16', 'vérifications', -0.3), -15); ev('pop', c('08_16', 'parce', -0.2), -15)

@sc('08_17')
def _(fr, s):
    t0 = TS['08_17']
    box = (520, 320, 1600, 780)
    chart_frame(fr, s, t0, box, xl='FIN 2026', yl='CROISSANCE')
    p = linechart(fr, s, t0 + 0.1, 1.2, [0.85, 0.9, 0.7, 0.55], (520, 320, 1240, 780), col=(60, 170, 255), dot=False)
    if s > t0 + 1.2:
        k = prog(s, t0 + 1.3, 1.0)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        x0, y0 = 1240, 780 - 460 * 0.55
        x1, y1 = lerp(x0, 1600, k), lerp(y0, 780 - 460 * 0.3, k)
        n = 10
        for i in range(n):
            a, b = i / n, (i + 0.55) / n
            if a > 1: break
            d.line([(lerp(x0, x1, a), lerp(y0, y1, a)), (lerp(x0, x1, min(b, 1)), lerp(y0, y1, min(b, 1)))], fill=(255, 80, 80, 255), width=14)
        fr.alpha_composite(lay)
        tag(fr, s, t0 + 1.5, 'PRÉVISION', 1420, 300, col=RED, size=54)
    title(fr, s, t0, (('ENCORE ', WHITE), ('UNE BAISSE', RED)), y=150, size=74)
ev('whoosh', TS['08_17'], -18); ev('buzz', TS['08_17'] + 1.4, -16)

@sc('08_18')
def _(fr, s):
    t0 = TS['08_18']
    dark(fr, 0.45)
    title(fr, s, t0, (('UN NOUVEAU ', WHITE), ('CONCURRENT', GOLD)), y=230, size=80)
    tg = c('08_18', 'gta', -0.25)
    big(fr, s, tg, 'GTA 6', x=X0, y=560, size=280, grad=((255, 170, 240), (160, 60, 255)))
ev('pop', TS['08_18'], -15); ev('riser', c('08_18', 'gta', -0.9), -18, d=0.7); ev('impact', c('08_18', 'gta', -0.2), -10)

@sc('08_19')
def _(fr, s):
    t0 = TS['08_19']
    ctx(fr, 'SELON ROBLOX')
    s1, a1 = pop(s, t0 + 0.05, 0.35)
    paste(fr, icon('loupe', 300), 700, 540, scale=s1, alpha=a1, rot=10 * math.sin(s * 2))
    for i in range(3):
        paste(fr, txt('?', GOLD, 'lucky', 120 + 30 * i), 920 + i * 120, 330 + 15 * math.sin(s * 4 + i), alpha=a1 * prog(s, t0 + 0.3 + 0.15 * i, 0.3))
    cap(fr, s, c('08_19', 'difficile', -0.3), (('UN EFFET ', WHITE), ('DIFFICILE À MESURER', GOLD)), y=880, size=70)
ev('pop', TS['08_19'], -16)

# ======================================================== 09 : conclusion
@sc('09_01')
def _(fr, s):
    t0 = TS['09_01']
    s1, a1 = pop(s, t0 + 0.05, 0.35)
    paste(fr, icon('bank', 260), X0, 480, scale=s1, alpha=a1)
    title(fr, s, t0 + 0.2, (('LE VRAI ', WHITE), ('BUSINESS DE ROBLOX', GOLD)), y=780, size=84)
    coins_rain(fr, s, t0 + 0.3, n=20, seed=12, dur=2.5)
ev('whoosh', TS['09_01'], -16); ev('coin', TS['09_01'] + 0.3, -15)

@sc('09_02')
def _(fr, s):
    t2, t3, t4 = TS['09_02'], TS['09_03'], TS['09_04']
    s1, a1 = pop(s, t2, 0.3)
    paste(fr, person('enfant', 44), 430, 640, scale=s1, alpha=a1)
    paste(fr, badge('studio', 120, (40, 140, 70)), 430, 370, scale=s1, alpha=a1)
    paste(fr, txt('CRÉENT LES JEUX', GREEN, 'lucky', 46), 430, 870, scale=s1, alpha=a1)
    s2, a2 = pop(s, t3, 0.3)
    paste(fr, person('enfant', 44, shirt=(255, 90, 90)), 1650, 640, scale=s2, alpha=a2)
    paste(fr, badge('cart', 120, (170, 50, 60)), 1650, 370, scale=s2, alpha=a2)
    paste(fr, txt('PAIENT', RED, 'lucky', 46), 1650, 870, scale=s2, alpha=a2)
    title(fr, s, t2, (('DES ', WHITE), ('ENFANTS', GOLD)), y=150, size=74, t1=t4 - 0.1)
    if s > t4 - 0.2:
        sm, am = pop(s, c('09_04', 'monnaie', -0.3), 0.35)
        paste(fr, coin(260), X0, 560, scale=sm, alpha=am, rot=8 * math.sin(s * 3))
        sb, ab = pop(s, c('09_04', 'roblox', -0.3), 0.3)
        paste(fr, icon('bank', 150), X0, 250, scale=sb, alpha=ab)
        paste(fr, txt('ROBLOX FIXE LES DEUX PRIX', WHITE, 'lucky', 46), X0, 360, scale=sb, alpha=ab)
        ta = c('09_04', 'achat', -0.3)
        arrow_to(fr, s, ta, 1350, 560, rot=180, col=GOLD, w=240, h=110)
        tag(fr, s, ta + 0.1, 'ACHAT ≈ 1,25 ct', 1350, 700, col=GOLD, size=40)
        tr = c('09_04', 'rachat', -0.3)
        arrow_to(fr, s, tr, 730, 560, rot=180, col=GREEN, w=240, h=110)
        tag(fr, s, tr + 0.1, 'RACHAT ≈ 0,38 ct', 730, 700, col=GREEN, size=40)
        src(fr, 'Prix d’un Robux, en centimes de dollar', a=prog(s, ta, 0.4))
ev('pop', TS['09_02'], -15); ev('pop', TS['09_03'], -15); ev('coin', c('09_04', 'monnaie', -0.3), -13)
ev('whoosh', c('09_04', 'achat', -0.3), -17); ev('whoosh', c('09_04', 'rachat', -0.3), -17)

@sc('09_05')
def _(fr, s):
    t0, t6 = TS['09_05'], TS['09_06']
    bigq(fr, s, t0, (('IL NE FAUT PAS ', WHITE), ('CRÉER SUR ROBLOX ?', GOLD)), size=86)
    stamp(fr, s, t6, 'NON', X0, 760, col=(60, 210, 90), rot=-8, size=150)
ev('impact', TS['09_05'], -15); ev('stamp', TS['09_06'], -9)

@sc('09_07')
def _(fr, s):
    t0 = TS['09_07']; lt = s - t0
    seq = ['bank:construction', 'clip:obby', 'bank:arene', 'clip:village']
    n = min(len(seq) - 1, int(lt / 0.65))
    full_clip(fr, seq[n], lt - n * 0.65 + 0.3)
    dark(fr, 0.2)
    cap(fr, s, t0 + 0.1, (('APPRENDRE À FAIRE DES JEUX, ', WHITE), ("C'EST GÉNIAL", GREEN)), y=930, size=64)
ev('whoosh', TS['09_07'] - 0.1, -16)
for _i in (1, 2, 3): ev('flash', TS['09_07'] + 0.65 * _i, -21)

@sc('09_08')
def _(fr, s):
    t0 = TS['09_08']
    cards(fr, s, [(c('09_08', 'règles', -0.3), 'board', 'LES VRAIES\nRÈGLES', None, (60, 210, 90)),
                  (c('09_08', 'promesse', -0.3), 'file', 'UNE PROMESSE', None, (255, 80, 80))], y=560, w=440, h=460, gap=120, isz=200, tsize=48)
    s1, a1 = pop(s, c('09_08', 'règles', 0.1), 0.25)
    paste(fr, check_icon(120), 730 + 160, 360, scale=s1, alpha=a1)
    s2, a2 = pop(s, c('09_08', 'promesse', 0.2), 0.25)
    paste(fr, check_icon(120, ok=False), 1290 + 160, 360, scale=s2, alpha=a2)
    title(fr, s, t0, (('LE BON ', WHITE), ('RÉFLEXE', GREEN)), y=150, size=76)
ev('ding', c('09_08', 'règles', 0.1), -15); ev('buzz', c('09_08', 'promesse', 0.2), -15)

@sc('09_09')
def _(fr, s):
    t0 = TS['09_09']
    title(fr, s, t0, (('RETIENS ', WHITE), ('JUSTE ÇA', GOLD)), y=150, size=80)
    s1, a1 = pop(s, c('09_09', 'dix', -0.3), 0.35)
    paste(fr, bill(560, '10 $'), 620, 540, scale=s1, alpha=a1, rot=-4)
    paste(fr, txt('DÉPENSÉS EN ROBUX', WHITE, 'lucky', 46), 620, 760, scale=s1, alpha=a1)
    td = c('09_09', 'deux', -0.3)
    arrow_to(fr, s, td - 0.2, 1080, 540, col=WHITE, w=240, h=120)
    big(fr, s, td, '≈ 2 $', x=1520, y=520, size=200, grad=GOLDG)
    tag(fr, s, c('09_09', 'créateur', -0.3), 'POUR LE CRÉATEUR', 1520, 720, col=GREEN, size=56)
    if s > td: coin_flow(fr, s, td, (720, 540), (1500, 540), n=2, dur=0.7, step=0.15, arc=120, size=100)
ev('pop', c('09_09', 'dix', -0.3), -14); ev('impact', c('09_09', 'deux', -0.3), -10); ev('coin', c('09_09', 'créateur', -0.3), -14)

@sc('09_10')
def _(fr, s):
    t0, t1 = TS['09_10'], TS['09_11']
    if s < t1:
        bigq(fr, s, t0, (('ET TOI ?', GOLD),), size=150, y=420)
        tag(fr, s, t0 + 0.4, 'COMBIEN EN ROBUX ?', X0, 650, col=WHITE, size=80)
    else:
        dark(fr, 0.5)
        s1, a1 = pop(s, t1, 0.3)
        paste(fr, icon('comment', 200), 560, 460, scale=s1, alpha=a1)
        paste(fr, panel(980, 150, top=(250, 250, 252), bot=(230, 234, 244), r=30, ow=6, lip=8, shine=False), 1180, 640, scale=s1, alpha=a1)
        ty = "J'ai dépensé..."
        n = int(prog(s, t1 + 0.2, 1.0) * len(ty))
        cur = '|' if int(s * 3) % 2 else ''
        paste(fr, txt(ty[:n] + cur, (30, 36, 60), 'fred', 56, wght=700, sw=0, shadow=False), 1180, 640, alpha=a1)
        cap(fr, s, t1, (('DIS-LE EN ', WHITE), ('COMMENTAIRE', GOLD)), y=380, size=78, x=1180)
ev('impact', TS['09_10'], -14); ev('pop', TS['09_11'], -15)
for _i in range(6): ev('tick', TS['09_11'] + 0.2 + _i * 0.16, -22)

@sc('09_12')
def _(fr, s):
    t0 = TS['09_12']
    s1, a1 = pop(s, t0, 0.4)
    paste(fr, logo_big(240), X0, 300, scale=s1, alpha=a1)
    paste(fr, txt('REDPOULL', WHITE, 'lucky', 90), X0, 490, scale=s1, alpha=a1)
    paste(fr, txt('PROCHAINE ENQUÊTE :', WHITE, 'lucky', 46), X0, 575, alpha=a1 * prog(s, c('09_12', 'prochaine', -0.2), 0.3))
    paste(fr, txt("L'ARGENT DERRIÈRE CE QUE TOUT LE MONDE CONNAÎT", GOLD, 'lucky', 44), X0, 635, alpha=a1 * prog(s, c('09_12', 'argent', -0.2), 0.3))
    ta = c('09_12', 'abonne', -0.3)
    tclick = ta + 0.55
    done = s > tclick + 0.05
    bs, ba = pop(s, ta - 0.4, 0.35)
    press_ = 0.9 if tclick <= s < tclick + 0.12 else 1.0
    paste(fr, sub_button(done), X0, 800, scale=bs * press_, alpha=ba)
    u = e_inout(prog(s, ta - 0.3, 0.8))
    if ba > 0: paste(fr, cursor(90), lerp(1700, X0 + 80, u), lerp(1040, 830, u))
    if done:
        bs2, ba2 = pop(s, tclick + 0.15, 0.3)
        paste(fr, icon('cloche', 130), X0 + 370, 800, scale=bs2, alpha=ba2, rot=15 * math.sin(s * 16) * (1 - prog(s, tclick + 0.15, 1.2)))
ev('pop', TS['09_12'], -15); ev('click', c('09_12', 'abonne', 0.25), -10); ev('ding', c('09_12', 'abonne', 0.4), -14)

if __name__ == '__main__':
    print('mots introuvables :', MISS)
