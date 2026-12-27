# scenes_p1.py — PARTIE 1 « L'ARGENT » : scènes de 02_21 à 02_32 puis de 03_14 à 05_14
import os, math, random, functools
os.environ.setdefault('TIMING', '/tmp/claude-0/s/493166595728/scratchpad/prev/timing_real.json')
from PIL import Image, ImageDraw
from kit import *
from frise import TS, TE, cue as c, D
from scn import sc, ev
import preview as PV

X0 = 1040   # centre utile (l'avatar Redpoull occupe le coin bas gauche)

def pmg(fr, a=1.0): ctx(fr, 'SELON PEOPLE MAKE GAMES', a)

def tot(t, t0, d=0.35):
    """Plus de plan vide : l'élément principal arrive au plus tard d secondes après le début de la scène."""
    return min(t, t0 + d)

@functools.lru_cache(None)
def _carte_q(w, h): return icard('question', '?', None, (110, 118, 140), w, h, 170, 60)

def cartes_cachees(fr, s, t_show, items, y=520, w=420, h=420, gap=40):
    """Cartes « ? » posées dès le début, retournées une à une au moment où la voix les nomme."""
    n = len(items); totw = n * w + (n - 1) * gap
    for i, tt in enumerate(items):
        if s >= tt + 0.05: continue
        ps, pa = pop(s, t_show + 0.08 * i, 0.3)
        x = W / 2 - totw / 2 + w / 2 + i * (w + gap)
        paste(fr, _carte_q(w, h), x, y, scale=ps, alpha=pa)

@functools.lru_cache(None)
def page_base(addr, head, col=(40, 120, 255)):
    return browser(1120, 640, addr, head, (), None, col)

def page(fr, s, t0, addr, head, lines, x=X0, y=560, col=(40, 120, 255), sc_=None):
    k = e_back(prog(s, t0, 0.45))
    if k <= 0: return
    yy = lerp(1300, y, k)
    paste(fr, page_base(addr, head, col), x, yy)
    for n, (tl, ln, lc) in enumerate(lines):
        ls, la = pop(s, tl, 0.3)
        if la > 0: paste(fr, txt(ln, lc, 'fred', 52, wght=700, sw=0, shadow=False), x, yy - 320 + 260 + n * 80, scale=ls, alpha=la)

# ======================================================== 02_21 → 02_32 : la promesse
@sc('02_21')
def _(fr, s):
    t0 = TS['02_21']
    s1, a1 = pop(s, t0, 0.35)
    for i in range(7):
        paste(fr, coin(170), X0, 700 - i * 38, scale=s1, alpha=a1)
    tq = c('02_21', 'qui', -0.1)
    title(fr, s, t0 + 0.1, (('LA QUESTION :', WHITE),), y=150, size=70, t1=tq - 0.25)
    title(fr, s, tq, (('QUI RÉCUPÈRE ', WHITE), ("L'ARGENT ?", GOLD)), y=150, size=84)
    for n, (sp, lab, col, x) in enumerate([(icon('bank', 210), 'ROBLOX', RED, 520), (person('createur', 46), 'LE CRÉATEUR', GREEN, 1560)]):
        ps, pa = pop(s, t0 + 0.25 + 0.15 * n, 0.35)
        paste(fr, sp, x, 600, scale=ps, alpha=pa)
        paste(fr, txt(lab, col, 'lucky', 56), x, 820, scale=ps, alpha=pa)
        qs, qa = pop(s, tq + 0.2 + 0.12 * n, 0.3)
        paste(fr, txt('?', GOLD, 'lucky', 160), x + 120, 400 + 10 * math.sin(s * 4 + n), scale=qs, alpha=qa, rot=10)
ev('pop', TS['02_21'], -14); ev('pop', c('02_21', 'qui', 0.1), -15)

@sc('02_22')
def _(fr, s):
    t0 = TS['02_22']
    pmg(fr, prog(s, t0, 0.3))
    date_plate(fr, s, t0 + 0.2, '2021', y=150)
    ts = tot(c('02_22', 'site', -0.2), t0, 0.35)
    lines = [(c('02_22', 'crée', -0.1), "Crée n'importe quoi,", (30, 36, 60)),
             (c('02_22', 'touche', -0.1), 'touche des millions de joueurs,', (30, 36, 60)),
             (c('02_22', 'gagne', -0.1), "et gagne beaucoup d'argent !", (20, 150, 50))]
    page(fr, s, ts, 'Site officiel de Roblox · 2021', 'CRÉER SUR ROBLOX', lines, y=600)
    if s > ts: paste(fr, label('Reconstitution d’après l’enquête de People Make Games', SOFT, 26), X0, 1000, alpha=prog(s, ts + 0.5, 0.4))
    tg = c('02_22', 'gagne', -0.1)
    if s > tg: coins_rain(fr, s, tg, n=26, seed=4, dur=2.5)
ev('whoosh', tot(c('02_22', 'site', -0.2), TS['02_22'], 0.35) - 0.1, -18); ev('pop', c('02_22', 'crée', -0.1), -16); ev('pop', c('02_22', 'touche', -0.1), -16)
ev('coin', c('02_22', 'gagne', -0.1), -13)

@sc('02_23')
def _(fr, s):
    t0 = TS['02_23']
    title(fr, s, t0 + 0.05, (('TUTORIELS ', WHITE), ('OFFICIELS', GOLD)), y=150)
    cards(fr, s, [(t0 + 0.2, 'play', 'MONÉTISATION', 'TUTORIEL', (255, 90, 90)),
                  (t0 + 0.45, 'robux', 'VENDRE\nDES OBJETS', 'TUTORIEL', GOLD),
                  (c('02_23', 'monétisation', -0.1), 'dollar', 'GAGNER\nDE L’ARGENT', 'TUTORIEL', (60, 200, 90))], y=580, w=400, h=440)
ev('pop', TS['02_23'] + 0.2, -16); ev('pop', TS['02_23'] + 0.45, -16); ev('coin', c('02_23', 'monétisation', -0.1), -14)

@sc('02_24')
def _(fr, s):
    t0 = TS['02_24']; lt = s - t0
    s1, a1 = pop(s, t0, 0.3)
    paste(fr, tv('bank:gratte_ciel', lt, 940), X0 + 120, 500, scale=s1, alpha=a1)
    paste(fr, icon('trophy', 220), 470, 470, scale=s1, alpha=a1, rot=-6 + 3 * math.sin(s * 3))
    stamp(fr, s, c('02_24', 'réussi', -0.25), 'SUCCÈS !', X0 + 420, 170, col=(60, 210, 90), rot=7, size=70)
    cap(fr, s, c('02_24', 'jeunes', -0.1), (('DE JEUNES CRÉATEURS ', WHITE), ('QUI ONT RÉUSSI', GREEN)), y=960, size=62)
ev('whoosh', TS['02_24'] - 0.1, -20); ev('stamp', c('02_24', 'réussi', -0.25), -12)

@sc('02_25')
def _(fr, s):
    t0 = TS['02_25']
    title(fr, s, t0 + 0.05, (('LE SITE ', WHITE), ('ÉDUCATIF', (90, 190, 255)), (' DE ROBLOX', WHITE)), y=150, size=74)
    s1, a1 = pop(s, t0 + 0.15, 0.35)
    paste(fr, icon('board', 360), 560, 520, scale=s1, alpha=a1)
    paste(fr, txt('POUR LES ENSEIGNANTS', GOLD, 'lucky', 46), 560, 760, scale=s1, alpha=a1 * prog(s, c('02_25', 'enseignants', -0.2), 0.3))
    tc = tot(c('02_25', 'cours', -0.2), t0, 0.45)
    lines = [(c('02_25', 'gagner', -0.2), 'Leçon :', (30, 36, 60)), (c('02_25', 'gagner', 0.1), "gagner de l'argent", (20, 150, 50)),
             (c('02_25', 'gagner', 0.4), 'sur Roblox', (30, 36, 60))]
    k = e_back(prog(s, tc, 0.45))
    if k > 0:
        yy = lerp(1300, 560, k)
        paste(fr, browser(760, 560, 'Site éducatif de Roblox', 'UN COURS', (), None, (60, 170, 90)), 1400, yy)
        for n, (tl, ln, lc) in enumerate(lines):
            ls, la = pop(s, tl, 0.3)
            if la > 0: paste(fr, txt(ln, lc, 'fred', 50, wght=700, sw=0, shadow=False), 1400, yy - 280 + 270 + n * 76, scale=ls, alpha=la)
    if s > tc: paste(fr, label('Reconstitution', SOFT, 26), 1400, 1000, alpha=prog(s, tc + 0.5, 0.4))
ev('pop', TS['02_25'] + 0.15, -15); ev('whoosh', tot(c('02_25', 'cours', -0.2), TS['02_25'], 0.45) - 0.1, -19); ev('coin', c('02_25', 'gagner', 0.1), -13)

@sc('02_26')
def _(fr, s):
    t0 = TS['02_26']
    kid = person('enfant', 64)
    s1, a1 = pop(s, t0, 0.35)
    paste(fr, kid, 700, 620, scale=s1, alpha=a1)
    tag(fr, s, c('02_26', 'dix', -0.15), '10 ANS', 700, 300, col=WHITE, size=66)
    tt = c('02_26', 'toi', -0.2)
    k = e_back(prog(s, tt, 0.45))
    if k > 0:
        for n, (x, y, r) in enumerate([(930, 520, 22), (1000, 430, 34)]):
            paste(fr, panel(r * 2, r * 2, top=WHITE, bot=(225, 230, 245), r=r, ow=4, lip=0, shine=False), x, y, scale=k)
        paste(fr, panel(720, 420, top=WHITE, bot=(225, 230, 245), r=120, ow=6, lip=0, shine=False), 1420, 360, scale=k)
        paste(fr, icon('crown', 150), 1300, 300, scale=k, rot=-8)
        for i in range(5): paste(fr, coin(90), 1440 + (i % 3) * 80, 330 + (i // 3) * 70, scale=k * 0.9)
        paste(fr, txt('RICHE !', GOLD, 'lucky', 70), 1420, 480, scale=k)
    cap(fr, s, tt, (('TOI AUSSI, ', WHITE), ('TU PEUX DEVENIR RICHE', GOLD)), y=960, size=66)
    if s > tt: coins_rain(fr, s, tt + 0.3, n=18, seed=8, dur=2, x0=1000)
    ctx(fr, 'RECONSTITUTION')
ev('pop', TS['02_26'], -15); ev('pop', c('02_26', 'dix', -0.15), -15); ev('coin', c('02_26', 'toi', -0.2), -12)

def attends(fr, s, t0, text="MAIS ATTENDS..."):
    dark(fr, 0.82 * prog(s, t0 - 0.05, 0.12))
    sc_, a = pop(s, t0, 0.25)
    dx, dy = shake_offset(s, t0, 0.25, 16)
    paste(fr, rich(((text, WHITE),), 'lucky', 150, extrude=12, extrude_col=RED_D), W / 2 + dx, 500 + dy, scale=sc_, alpha=a, rot=-3)
    paste(fr, icon('ban', 120), W / 2 - 520, 360, scale=sc_, alpha=a)

@sc('02_27')
def _(fr, s): attends(fr, s, TS['02_27'])
ev('scratch', TS['02_27'] - 0.05, -10)

def page404(fr, s, t0, y=560):
    k = e_back(prog(s, t0, 0.35))
    if k <= 0: return
    paste(fr, browser(1120, 640, 'Site officiel de Roblox', 'ERREUR 404', (), None, (120, 128, 150)), X0, lerp(1300, y, k))
    paste(fr, txt('Cette page n’existe plus.', (30, 36, 60), 'fred', 56, wght=700, sw=0, shadow=False), X0, lerp(1300, y, k) + 10)
    paste(fr, icon('question', 110), X0, lerp(1300, y, k) + 150)

@sc('02_28')
def _(fr, s):
    t0 = TS['02_28']; tr = c('02_28', 'retirée', -0.15)
    pmg(fr)
    date_plate(fr, s, t0 + 0.1, 'QUELQUES SEMAINES PLUS TARD', y=150, size=52)
    if s < tr:
        lines = [(t0, "Crée n'importe quoi,", (30, 36, 60)), (t0, 'touche des millions de joueurs,', (30, 36, 60)),
                 (t0, "et gagne beaucoup d'argent !", (20, 150, 50))]
        page(fr, s, t0 + 0.2, 'Site officiel de Roblox · 2021', 'CRÉER SUR ROBLOX', lines, y=600)
        if s > tr - 0.3: flash(fr, s, tr - 0.3, 0.3, 80)
    else:
        page404(fr, s, tr, y=600)
        g = 1 - prog(s, tr, 0.35)
        if g > 0: dark(fr, 0.4 * g, (255, 255, 255))

@sc('02_29')
def _(fr, s):
    page404(fr, s, TS['02_28'] - 5, y=600)
    pmg(fr)
    stamp(fr, s, TS['02_29'] + 0.05, 'SANS ANNONCE', X0 + 300, 330, col=(255, 90, 90), rot=-9, size=76)
ev('glitch', c('02_28', 'retirée', -0.15), -14); ev('stamp', TS['02_29'] + 0.05, -10)

@sc('02_30')
def _(fr, s):
    t0 = TS['02_30']; t1 = TS['02_31']
    dark(fr, 0.75 * prog(s, t0 - 0.05, 0.25))
    s1, a1 = pop(s, t0, 0.35)
    paste(fr, txt('POURQUOI LA RETIRER...', WHITE, 'lucky', 104), W / 2, 420, scale=s1, alpha=a1)
    s2, a2 = pop(s, t1, 0.35)
    paste(fr, rich((('...SI LA PROMESSE ', WHITE), ('ÉTAIT VRAIE ?', GOLD)), 'lucky', 96), W / 2, 590, scale=s2, alpha=a2)
ev('whoosh', TS['02_30'] - 0.1, -18); ev('impact', TS['02_31'] + 0.05, -14)

@sc('02_32')
def _(fr, s):
    t0 = TS['02_32']
    s1, a1 = pop(s, t0, 0.35)
    paste(fr, icon('calc', 340), X0, 470, scale=s1, alpha=a1, rot=4 * math.sin(s * 3))
    rnd = random.Random(2)
    for i in range(12):
        u = prog(s, t0 + 0.1 + i * 0.07, 1.0)
        if 0 < u < 1:
            ang = rnd.uniform(0, 2 * math.pi)
            paste(fr, txt(rnd.choice(['+', '×', '=', '%', '$', 'R$']), WHITE, 'lucky', 70), X0 + 420 * u * math.cos(ang), 470 + 300 * u * math.sin(ang), alpha=1 - u)
    title(fr, s, tot(c('02_32', 'calcul', -0.2), t0, 0.25), (('IL FAUT FAIRE ', WHITE), ('LE CALCUL', GREEN)), y=850, size=88)
ev('pop', TS['02_32'], -14); ev('riser', TS['02_32'] + 0.2, -20, d=1.6)

# ======================================================== 03_14 → 03_32 : autrement dit
@sc('03_14')
def _(fr, s):
    t0 = TS['03_14']
    k = prog(s, t0, 1.4)
    sq = abs(math.cos(k * math.pi * 3))
    cn = coin(300); cn = cn.resize((max(8, int(cn.width * (0.15 + 0.85 * sq))), cn.height), Image.BILINEAR)
    s1, a1 = pop(s, t0, 0.3)
    paste(fr, cn, X0, 460, scale=s1, alpha=a1)
    title(fr, s, t0 + 0.1, (('REGARDE LE TRUC ', WHITE), ('AUTREMENT', GOLD)), y=800, size=90)
ev('whoosh', TS['03_14'], -17)

@sc('03_15')
def _(fr, s):
    t0, t1 = TS['03_15'], TS['03_16']
    title(fr, s, t0, (('1 ROBUX', GOLD), (' : ACHETÉ, PUIS REVENDU', WHITE)), y=130, size=66)
    for n, (tt, who, lab, price, grad, x) in enumerate([(t0, PV.noob()[0], 'LE JOUEUR ACHÈTE', '1,25 CT', GREENG, 590),
                                                       (t1, PV.creator_av(), 'LE CRÉATEUR REVEND', '0,38 CT', REDG, 1480)]):
        ps, pa = pop(s, tt, 0.35)
        if pa <= 0: continue
        paste(fr, glass(700, 700), x, 560, alpha=pa)
        paste(fr, who, x - 170, 560, scale=(0.62 if n == 0 else 0.85) * ps, alpha=pa)
        paste(fr, coin(150), x + 150, 470, scale=ps, alpha=pa)
        paste(fr, txt(lab, WHITE, 'lucky', 44), x, 260, scale=ps, alpha=pa)
        ws, wa = pop(s, c(['03_15', '03_16'][n], 'virgule', -0.3), 0.3)
        paste(fr, rich((('≈ ' + price, WHITE),), 'lucky', 104, grad=grad), x + 60, 780, scale=ws, alpha=wa)
        paste(fr, label('de dollar', SOFT, 34), x + 60, 860, alpha=wa)
    if s > t1 + 0.4:
        arrow_to(fr, s, t1 + 0.4, 1035, 560, col=WHITE)
    paste(fr, label('Pack de 800 R$ à 9,99 $ dans l’appli · taux DevEx 0,0038 $', SOFT, 26), X0, 1000, alpha=prog(s, t1 + 0.6, 0.4))
ev('pop', TS['03_15'], -15); ev('coin', c('03_15', 'virgule', -0.3), -13); ev('pop', TS['03_16'], -15); ev('buzz', c('03_16', 'virgule', -0.3), -16)

@functools.lru_cache(None)
def chip(col, size=150):
    S = 3; sz = size * S
    im = Image.new('RGBA', (sz, int(sz * 0.7)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((4, sz * 0.12, sz - 4, sz * 0.66), fill=shade(col, 0.6), outline=OUT, width=4 * S)
    d.rectangle((4 + 2 * S, sz * 0.3, sz - 4 - 2 * S, sz * 0.39), fill=shade(col, 0.6))
    d.ellipse((4, 4, sz - 4, sz * 0.54), fill=col, outline=OUT, width=4 * S)
    for i in range(6):
        a = i * math.pi / 3
        cx, cy = sz / 2 + 0.38 * sz * math.cos(a), sz * 0.29 + 0.2 * sz * math.sin(a)
        d.ellipse((cx - 9 * S, cy - 6 * S, cx + 9 * S, cy + 6 * S), fill=WHITE)
    d.ellipse((sz * 0.3, sz * 0.15, sz * 0.7, sz * 0.43), fill=shade(col, 1.2), outline=WHITE, width=2 * S)
    return im.resize((size, int(size * 0.7)), Image.LANCZOS)

@sc('03_17')
def _(fr, s):
    t0, t1 = TS['03_17'], TS['03_18']
    title(fr, s, t0, (('COMME UN ', WHITE), ('CASINO', RED)), y=130, size=84)
    ps, pa = pop(s, t0 + 0.1, 0.35)
    paste(fr, panel(1300, 560, top=(40, 150, 80), bot=(20, 100, 55), r=60, lip=18), X0, 600, scale=ps, alpha=pa)
    paste(fr, person('patron', 44), X0 + 420, 470, scale=ps, alpha=pa)
    # achat : jetons à 1 €
    for i in range(6):
        paste(fr, chip((255, 80, 80)), 640, 690 - i * 26, scale=ps, alpha=pa)
    ws, wa = pop(s, c('03_17', 'euro', -0.3), 0.3)
    paste(fr, rich((('1 €', WHITE),), 'lucky', 120, grad=GREENG), 640, 420, scale=ws, alpha=wa)
    paste(fr, label('LE JETON', WHITE, 34), 640, 500, alpha=wa)
    # rachat : 30 centimes
    if s > t1:
        u = e_inout(prog(s, t1, 0.6))
        paste(fr, chip((255, 80, 80)), lerp(640, X0 + 260, u), 560 - 120 * math.sin(u * math.pi), scale=0.9)
        rs, ra = pop(s, c('03_18', 'trente', -0.2), 0.3)
        dx, dy = shake_offset(s, c('03_18', 'trente', -0.2))
        paste(fr, rich((('0,30 €', WHITE),), 'lucky', 120, grad=REDG), X0 + 260 + dx, 760 + dy, scale=rs, alpha=ra)
        paste(fr, label('LE RACHAT', WHITE, 34), X0 + 260, 850, alpha=ra)
ev('pop', TS['03_17'] + 0.1, -15); ev('coin', c('03_17', 'euro', -0.3), -13); ev('whoosh', TS['03_18'], -18); ev('buzz', c('03_18', 'trente', -0.2), -13)

@sc('03_19')
def _(fr, s):
    t0 = TS['03_19']
    ctx(fr, 'POUR ÊTRE JUSTE', dot=GOLD)
    cards(fr, s, [(tot(c('03_19', 'site', -0.2), t0, 0.15), 'globe', 'SITE WEB', None, (90, 170, 255)),
                  (tot(c('03_19', 'packs', -0.2), t0, 0.4), 'robux', 'GROS PACKS', None, GOLD)], y=430, w=380, h=380, isz=170)
    cap(fr, s, c('03_19', 'plus', -0.2), (('UN PEU PLUS DE ROBUX ', WHITE), ('POUR LE MÊME PRIX', GREEN)), y=720, size=56)
    tm = c('03_19', 'monte', -0.2)
    if s > tm:
        s1, a1 = pop(s, tm, 0.3)
        paste(fr, txt('2,13 $', (200, 205, 220), 'lucky', 96), X0 - 300, 880, scale=s1, alpha=a1)
        cross(fr, s, tm + 0.3, X0 - 300, 880, 300)
        arrow_to(fr, s, tm + 0.3, X0, 880, col=GREEN, w=170, h=96)
        s2, a2 = pop(s, c('03_19', 'soixante', -0.3), 0.3)
        paste(fr, rich((('≈ 2,70 $', WHITE),), 'lucky', 120, grad=GREENG), X0 + 340, 880, scale=s2, alpha=a2)
ev('pop', c('03_19', 'site', -0.2), -16); ev('pop', c('03_19', 'packs', -0.2), -16); ev('pop', c('03_19', 'soixante', -0.3), -14)

@sc('03_20')
def _(fr, s):
    t0 = TS['03_20']
    date_plate(fr, s, t0 + 0.05, 'DEPUIS JUIN 2026', y=150)
    s1, a1 = pop(s, tot(c('03_20', 'adultes', -0.2), t0), 0.35)
    paste(fr, icon('idcard', 330), 640, 540, scale=s1, alpha=a1)
    paste(fr, check_icon(110), 760, 650, scale=s1, alpha=a1)
    paste(fr, txt('ADULTES AMÉRICAINS', WHITE, 'lucky', 64), 1340, 470, scale=s1, alpha=a1)
    paste(fr, txt('VÉRIFIÉS', GREEN, 'lucky', 80), 1340, 560, scale=s1, alpha=a1)
    s2, a2 = pop(s, c('03_20', 'mieux', -0.3), 0.3)
    paste(fr, panel(520, 100, top=(90, 240, 110), bot=(30, 180, 60), r=24, lip=10), 1340, 700, scale=s2, alpha=a2)
    paste(fr, txt('UN PEU MIEUX PAYÉ', WHITE, 'lucky', 50), 1340, 694, scale=s2, alpha=a2)
    paste(fr, label('Seulement certaines ventes', SOFT, 32), 1340, 790, alpha=a2)
ev('pop', tot(c('03_20', 'adultes', -0.2), TS['03_20']), -15); ev('coin', c('03_20', 'mieux', -0.3), -14)

@sc('03_21')
def _(fr, s):
    t0 = TS['03_21']; td = c('03_21', 'deux', -0.2)
    title(fr, s, t0 + 0.1, (('POUR LE PUBLIC ', WHITE), ('PLUTÔT JEUNE', (90, 190, 255))), y=150, size=72)
    for i in range(10):
        ps, pa = pop(s, t0 + 0.3 + i * 0.05, 0.3)
        col_ok = s > td and i < 3
        sp = coin(130) if not col_ok else coin(130)
        a = pa * (1.0 if (s < td or i < 3) else 0.35)
        paste(fr, sp, 400 + i * 135, 470 - (30 if col_ok else 0), scale=ps * (1.1 if col_ok else 1), alpha=a)
    s2, a2 = pop(s, td, 0.35)
    paste(fr, rich((('2 À 3 $', WHITE), (' SUR 10 $', WHITE)), 'lucky', 130, grad=GOLDG), X0, 720, scale=s2, alpha=a2)
    paste(fr, txt('POUR LE CRÉATEUR', GREEN, 'lucky', 56), X0, 840, scale=s2, alpha=a2)
ev('pop', TS['03_21'] + 0.3, -17); ev('impact', c('03_21', 'deux', -0.2), -13)

def devex_panel(fr, s, t0, x=X0, y=470):
    s1, a1 = pop(s, t0, 0.4)
    paste(fr, panel(900, 380, top=(60, 70, 110), bot=(30, 36, 64), r=34, lip=16), x, y, scale=s1, alpha=a1)
    paste(fr, panel(520, 110, top=(90, 240, 110), bot=(30, 180, 60), r=26, lip=10), x, y - 170, scale=s1, alpha=a1)
    paste(fr, txt('DEVEX', WHITE, 'lucky', 84), x, y - 176, scale=s1, alpha=a1)
    paste(fr, coin(140), x - 250, y + 30, scale=s1, alpha=a1)
    paste(fr, arrow(180, 100, GREEN), x, y + 30, scale=s1 * (1 + 0.06 * math.sin(s * 8)), alpha=a1)
    paste(fr, bill(290, '$'), x + 250, y + 30, scale=s1, alpha=a1)

@sc('03_22')
def _(fr, s):
    devex_panel(fr, s, TS['03_22'])
    stamp(fr, s, c('03_22', 'supprimé', -0.1), 'TOUJOURS LÀ', X0 + 250, 790, col=(60, 210, 90), rot=-6, size=72)
ev('pop', TS['03_22'], -15); ev('stamp', c('03_22', 'supprimé', -0.1), -12)

@sc('03_23')
def _(fr, s):
    t0 = TS['03_23']
    date_plate(fr, s, t0 + 0.05, 'SEPTEMBRE 2026', y=150)
    s1, a1 = pop(s, tot(c('03_23', 'portefeuille', -0.2), t0), 0.35)
    paste(fr, icon('wallet', 380), 640, 540, scale=s1, alpha=a1, rot=-4)
    paste(fr, txt('UN PORTEFEUILLE', WHITE, 'lucky', 70), 1340, 430, scale=s1, alpha=a1)
    s2, a2 = pop(s, c('03_23', 'américains', -0.3), 0.3)
    paste(fr, txt('CERTAINS CRÉATEURS AMÉRICAINS', SOFT, 'lucky', 44), 1340, 520, scale=s2, alpha=a2)
    s3, a3 = pop(s, c('03_23', 'dollars', -0.3), 0.3)
    paste(fr, panel(560, 110, top=(90, 240, 110), bot=(30, 180, 60), r=26, lip=10), 1340, 650, scale=s3, alpha=a3)
    paste(fr, txt('PAYÉS EN DOLLARS', WHITE, 'lucky', 56), 1340, 644, scale=s3, alpha=a3)
    if s > c('03_23', 'dollars', -0.3):
        for i in range(5):
            u = prog(s, c('03_23', 'dollars', -0.3) + i * 0.12, 0.7)
            if 0 < u < 1: paste(fr, bill(200, '$'), lerp(1340, 640, e_inout(u)), lerp(650, 540, u) - 160 * math.sin(u * math.pi), scale=lerp(1, 0.4, u))
ev('pop', tot(c('03_23', 'portefeuille', -0.2), TS['03_23']), -15); ev('coin', c('03_23', 'dollars', -0.3), -13)

@sc('03_24')
def _(fr, s):
    t0 = TS['03_24']
    s1, a1 = pop(s, t0, 0.3)
    paste(fr, rich((('1 R$ = ', WHITE), ('0,0038 $', GREEN)), 'lucky', 150), X0, 470, scale=s1, alpha=a1)
    stamp(fr, s, c('03_24', 'même', -0.15), 'MÊME TAUX', X0 + 300, 680, col=(255, 90, 90), rot=-7, size=80)
ev('pop', TS['03_24'], -15); ev('stamp', c('03_24', 'même', -0.15), -11)

@sc('03_25')
def _(fr, s):
    t0 = TS['03_25']
    title(fr, s, t0, (('CE QUE ', WHITE), ('GARDE LE CRÉATEUR', GREEN)), y=150, size=74)
    hbars(fr, s, [(c('03_25', 'steam', -0.2), 'STEAM', 70, (60, 210, 90)), (c('03_25', 'soixante', 0.4), 'ROBLOX', 21, (255, 80, 80))],
          x0=620, y0=430, bw=1050, bh=120, gap=90)
    paste(fr, label('Roblox : environ 2,13 $ sur 10 $ dépensés (calcul plus haut)', SOFT, 28), X0 + 100, 860, alpha=prog(s, c('03_25', 'soixante', 0.8), 0.4))
ev('pop', c('03_25', 'steam', -0.2), -15); ev('buzz', c('03_25', 'soixante', 0.4), -15)

@sc('03_26')
def _(fr, s):
    t0 = TS['03_26']
    dark(fr, 0.6 * prog(s, t0, 0.2))
    s1, a1 = pop(s, t0, 0.3)
    paste(fr, rich((("ET CE N'EST ", WHITE), ('PAS TOUT', GOLD), ('...', WHITE)), 'lucky', 120), W / 2, 520, scale=s1, alpha=a1)
ev('whoosh', TS['03_26'] - 0.1, -16)

@sc('03_27')
def _(fr, s):
    t0, t8, t9 = TS['03_27'], TS['03_28'], TS['03_29']
    title(fr, s, t0, (('POUR RETIRER : ', WHITE), ('30 000 R$ MINIMUM', GOLD)), y=150, size=74)
    s1, a1 = pop(s, t0 + 0.2, 0.35)
    paste(fr, icon('lock', 200), 400, 520, scale=s1, alpha=a1)
    frac = 0.62 if s > t9 else 1.0
    if s <= t9:
        progress(fr, s, t0 + 0.3, 1.0, x=X0 + 120, y=520, w=1150, col=GREEN, mark=1.0, mark_lab='30 000 R$', t_fill=1.4)
    else:
        progress(fr, s, t0 + 0.3, 0.62, x=X0 + 120, y=520, w=1150, col=RED, mark=1.0, mark_lab='30 000 R$', t_fill=0.01)
    s2, a2 = pop(s, t8, 0.3)
    paste(fr, rich((('= 114 $', WHITE),), 'lucky', 130, grad=GREENG), X0 + 120, 720, scale=s2, alpha=a2 * (1 - prog(s, t9, 0.2)))
    if s > t9:
        stamp(fr, s, c('03_29', 'rien', -0.15), '0 $', X0 + 120, 740, col=(255, 90, 90), rot=-6, size=110)
        paste(fr, txt('EN DESSOUS', WHITE, 'lucky', 54), X0 - 120, 600, alpha=prog(s, t9, 0.3))
ev('pop', TS['03_27'] + 0.2, -15); ev('riser', TS['03_27'] + 0.3, -22, d=1.3); ev('coin', TS['03_28'], -13); ev('buzz', c('03_29', 'rien', -0.15), -12)

@sc('03_30')
def _(fr, s):
    t0 = TS['03_30']
    pmg(fr)
    date_plate(fr, s, t0 + 0.05, 'EN 2021', y=150)
    counter(fr, s, tot(c('03_30', 'cent', -0.1), t0, 0.35), c('03_30', 'robux', 0.1), 100000, 0, '', ' R$', 'MINIMUM POUR RETIRER', x=X0, y=430, size=170)
    s2, a2 = pop(s, c('03_30', 'abonnement', -0.2), 0.35)
    paste(fr, panel(880, 130, top=(255, 120, 120), bot=(200, 40, 50), r=30, lip=12), X0, 800, scale=s2, alpha=a2)
    paste(fr, txt('+ UN ABONNEMENT PREMIUM PAYANT', WHITE, 'lucky', 50), X0, 794, scale=s2, alpha=a2)
ev('riser', c('03_30', 'robux', -0.5), -21, d=0.6); ev('impact', c('03_30', 'robux', 0.1), -13); ev('stamp', c('03_30', 'abonnement', -0.2), -12)

@sc('03_31')
def _(fr, s):
    t0, t2 = TS['03_31'], TS['03_32']
    k = prog(s, t0, 0.6)
    fr.alpha_composite(Image.new('RGBA', (W, H), (70, 45, 20, int(170 * k))))
    s1, a1 = pop(s, t0 + 0.1, 0.4)
    paste(fr, txt('CE SYSTÈME A UN ANCÊTRE...', (255, 230, 190), 'lucky', 82), W / 2, 330, scale=s1, alpha=a1)
    s2, a2 = pop(s, c('03_32', 'dix', -0.2), 0.4)
    paste(fr, rich((('XIXe SIÈCLE', WHITE),), 'lucky', 200, grad=((255, 225, 160), (200, 120, 40)), extrude=14, extrude_col=(90, 50, 20)), W / 2, 580, scale=s2, alpha=a2)
    paste(fr, icon('pick', 170), W / 2 - 560, 600, scale=s2, alpha=a2, rot=-12)
    paste(fr, icon('clock', 150), W / 2 + 560, 600, scale=s2, alpha=a2, rot=8)
ev('whoosh', TS['03_31'], -18); ev('impact', c('03_32', 'dix', -0.2), -12)

# ======================================================== 04_01 → 04_11 : les jetons des mines
@sc('04_01')
def _(fr, s):
    t0 = TS['04_01']
    pmg(fr)
    title(fr, s, t0 + 0.1, (('UNE COMPARAISON ', WHITE), ('QUI FAIT MAL', RED)), y=170, size=80)
    for n, (ic, x) in enumerate([('pick', 640), ('robux', 1440)]):
        ps, pa = pop(s, t0 + 0.5 + 0.25 * n, 0.35)
        paste(fr, panel(380, 380, top=(58, 66, 100), bot=(34, 40, 66), r=40, lip=14), x, 580, scale=ps, alpha=pa)
        paste(fr, icon(ic, 220), x, 570, scale=ps, alpha=pa)
    s3, a3 = pop(s, t0 + 1.1, 0.3)
    paste(fr, txt('=', GOLD, 'lucky', 200), 1040, 570, scale=s3, alpha=a3)
    paste(fr, txt('?', GOLD, 'lucky', 120), 1040, 420, scale=s3, alpha=a3)
ev('pop', TS['04_01'] + 0.5, -16); ev('pop', TS['04_01'] + 0.75, -16); ev('impact', TS['04_01'] + 1.1, -15)

@sc('04_02')
def _(fr, s):
    t0 = TS['04_02']; lt = s - t0
    s1, a1 = pop(s, t0, 0.3)
    paste(fr, tv('arch:paye', lt, 820, sepia=True), X0 + 150, 480, scale=s1, alpha=a1)
    ctx(fr, 'ARCHIVE 1949 · DOMAINE PUBLIC', dot=GOLD)
    date_plate(fr, s, t0 + 0.2, 'ÉTATS-UNIS · IL Y A PLUS D’UN SIÈCLE', x=X0 + 150, y=120, size=44)
    cap(fr, s, c('04_02', 'jetons', -0.3), (('DES OUVRIERS ', WHITE), ('PAYÉS EN JETONS', GOLD)), y=960, size=64)
    src(fr, '« Why Play Leap Frog? » (1949) — Prelinger Archives', a=a1)
ev('whoosh', TS['04_02'] - 0.1, -18); ev('coin', c('04_02', 'jetons', -0.3), -14)

@sc('04_03')
def _(fr, s):
    t0 = TS['04_03']
    s1, a1 = pop(s, t0 - 0.05, 0.25)
    paste(fr, icon('dollar', 330), 760, 520, scale=s1, alpha=a1)
    cross(fr, s, t0 + 0.15, 760, 520, 380, rot=-20)
    paste(fr, icon('jeton', 300), 1380, 520, scale=s1, alpha=a1)
    cap(fr, s, t0, (('PAS EN DOLLARS', RED),), y=830, size=80)
ev('stamp', TS['04_03'] + 0.15, -12)

@functools.lru_cache(None)
def store():
    im = Image.new('RGBA', (760, 560), (0, 0, 0, 0))
    im.alpha_composite(panel(700, 400, top=(200, 150, 100), bot=(160, 110, 70), r=20, ow=6, lip=14), (30, 140))
    im.alpha_composite(panel(760, 150, top=(170, 60, 60), bot=(130, 40, 40), r=24, ow=6, lip=10), (0, 20))
    d = ImageDraw.Draw(im)
    d.text((380, 90), 'MAGASIN DE LA COMPAGNIE', font=font('lucky', 46), anchor='mm', fill=WHITE, stroke_width=4, stroke_fill=OUT)
    d.rounded_rectangle((300, 300, 460, 540), 10, fill=(110, 70, 40), outline=OUT, width=5)
    for x in (110, 530):
        d.rounded_rectangle((x, 280, x + 140, 400), 8, fill=(255, 235, 160), outline=OUT, width=5)
    return im

@sc('04_04')
def _(fr, s):
    t0 = TS['04_04']
    ctx(fr, 'RECONSTITUTION')
    s1, a1 = pop(s, t0, 0.35)
    paste(fr, store(), 1300, 520, scale=s1, alpha=a1)
    paste(fr, person('mineur', 46), 520, 610, scale=s1, alpha=a1)
    coin_flow(fr, s, t0 + 0.4, (620, 520), (1300, 640), n=6, dur=0.9, step=0.18, arc=180, size=90)
    for i in range(6):
        u = prog(s, t0 + 0.4 + i * 0.18, 0.9)
        if 0 < u < 1: paste(fr, icon('jeton', 70), lerp(620, 1300, e_inout(u)), lerp(520, 640, u) - 180 * math.sin(u * math.pi))
    cap(fr, s, c('04_05', 'compagnie', -0.3), (('DÉPENSÉS SEULEMENT ', WHITE), ('CHEZ LE PATRON', GOLD)), y=960, size=62)
ev('pop', TS['04_04'], -15); ev('coin', TS['04_04'] + 0.6, -15); ev('coin', TS['04_04'] + 1.1, -16)

@sc('04_06')
def _(fr, s):
    t0 = TS['04_06']
    ctx(fr, 'RECONSTITUTION')
    s1, a1 = pop(s, t0, 0.35)
    paste(fr, person('mineur', 46), 430, 600, scale=s1, alpha=a1)
    paste(fr, person('patron', 46), 1650, 600, scale=s1, alpha=a1)
    for i in range(8):
        paste(fr, icon('jeton', 90), 760 + (i % 4) * 70, 520 - (i // 4) * 60, scale=s1, alpha=a1)
    paste(fr, txt('10 JETONS', GOLD, 'lucky', 54), 860, 680, scale=s1, alpha=a1)
    te = c('04_06', 'échanger', -0.1)
    arrow_to(fr, s, te, 1080, 540, col=WHITE)
    s2, a2 = pop(s, c('04_06', 'dollars', -0.1), 0.3)
    paste(fr, bill(220, '$'), 1330, 520, scale=s2, alpha=a2, rot=-6)
    paste(fr, txt('QUELQUES $', (255, 150, 150), 'lucky', 50), 1330, 680, scale=s2, alpha=a2)
    stamp(fr, s, c('04_06', 'mauvais', -0.15), 'MAUVAIS TAUX', X0, 870, col=(255, 90, 90), rot=-5, size=76)
ev('pop', TS['04_06'], -15); ev('whoosh', c('04_06', 'échanger', -0.1), -18); ev('stamp', c('04_06', 'mauvais', -0.15), -11)

@sc('04_07')
def _(fr, s):
    t0 = TS['04_07']
    s1, a1 = pop(s, t0, 0.35)
    paste(fr, person('patron', 60), 1300, 560, scale=s1, alpha=a1)
    n = int(prog(s, t0 + 0.3, 2.0) * 14)
    for i in range(n):
        paste(fr, coin(110), 980 - (i % 7) * 26, 780 - i * 26, scale=0.9)
    coin_flow(fr, s, t0 + 0.2, (300, 300), (980, 700), n=10, dur=0.8, step=0.15, arc=120, size=90)
    cap(fr, s, c('04_07', 'argent', -0.2), (("L'ARGENT RESTAIT ", WHITE), ('CHEZ LE PATRON', GOLD)), y=960, size=64)
for k in range(5): ev('coin', TS['04_07'] + 0.4 + k * 0.3, -18)

@sc('04_08')
def _(fr, s):
    t0 = TS['04_08']
    tl = c('04_08', 'loi', -0.2)
    if s < tl + 0.3:                     # « tellement critiqué » : des mineurs avec des pancartes
        out = 1 - prog(s, tl - 0.1, 0.35)
        for i in range(5):
            ps, pa = pop(s, t0 + 0.1 + 0.08 * i, 0.3)
            x = 560 + i * 230; bob = 10 * math.sin(s * 5 + i)
            paste(fr, PV.mini_avatar(i), x, 760 + bob, scale=1.6 * ps, alpha=pa * out)
            if i in (0, 2, 4): paste(fr, sign('INJUSTE !'), x + 20, 530 + bob, scale=0.7 * ps, alpha=pa * out, rot=-6 + 3 * i)
        cap(fr, s, t0 + 0.25, (('UN SYSTÈME ', WHITE), ('TRÈS CRITIQUÉ', RED)), y=300, size=70, t1=tl - 0.2)
    date_plate(fr, s, c('04_08', 'mille', -0.2), '1938', y=160, size=80)
    s1, a1 = pop(s, tl, 0.35)
    paste(fr, icon('law', 360), 620, 560, scale=s1, alpha=a1, rot=-5)
    paste(fr, txt('UNE GRANDE LOI', WHITE, 'lucky', 64), 1320, 430, scale=s1, alpha=a1)
    paste(fr, txt('AMÉRICAINE SUR LE TRAVAIL', SOFT, 'lucky', 46), 1320, 510, scale=s1, alpha=a1)
    s2, a2 = pop(s, c('04_08', 'payer', -0.2), 0.3)
    paste(fr, icon('jeton', 140), 1170, 680, scale=s2, alpha=a2)
    paste(fr, txt('SALAIRE EN JETONS', WHITE, 'lucky', 46), 1440, 680, scale=s2, alpha=a2)
    stamp(fr, s, c('04_08', 'illégal', -0.15), 'ILLÉGAL', 1320, 840, col=(255, 70, 70), rot=-8, size=100)
ev('pop', TS['04_08'] + 0.1, -16); ev('pop', c('04_08', 'mille', -0.2), -15); ev('pop', c('04_08', 'loi', -0.2), -15); ev('stamp', c('04_08', 'illégal', -0.15), -9)

@sc('04_09')
def _(fr, s):
    t0 = TS['04_09']
    s1, a1 = pop(s, t0, 0.3)
    paste(fr, icon('pick', 240), 640, 500, scale=s1, alpha=a1)
    paste(fr, icon('robux', 240), 1440, 500, scale=s1, alpha=a1)
    paste(fr, txt('≠', GOLD, 'lucky', 220), 1040, 500, scale=s1, alpha=a1)
    cap(fr, s, t0 + 0.2, (('PAS ', WHITE), ('EXACTEMENT', GOLD), (' PAREIL', WHITE)), y=820, size=80)
ev('pop', TS['04_09'], -15)

@sc('04_10')
def _(fr, s):
    t0 = TS['04_10']
    s1, a1 = pop(s, t0, 0.35)
    paste(fr, PV.creator_av(), 560, 560, scale=1.3 * s1, alpha=a1)
    for n, (tt, lab) in enumerate([(c('04_10', 'salarié', -0.3), "PAS UN SALARIÉ"), (c('04_10', 'personne', -0.1), "PERSONNE NE L'OBLIGE")]):
        ps, pa = pop(s, tt, 0.3)
        paste(fr, panel(860, 130, top=(58, 66, 100), bot=(34, 40, 66), r=30, lip=12), 1340, 430 + n * 190, scale=ps, alpha=pa)
        paste(fr, check_icon(84), 990, 428 + n * 190, scale=ps, alpha=pa)
        paste(fr, txt(lab, WHITE, 'lucky', 54), 1390, 424 + n * 190, scale=ps, alpha=pa)
ev('pop', c('04_10', 'salarié', -0.3), -15); ev('pop', c('04_10', 'personne', -0.1), -15)

@sc('04_11')
def _(fr, s):
    t0 = TS['04_11']
    title(fr, s, t0 + 0.05, (('MAIS LE ', WHITE), ('PRINCIPE', GOLD), (' SE RESSEMBLE', WHITE)), y=130, size=70)
    s0, a0 = pop(s, t0 + 0.2, 0.35)
    paste(fr, glass(1500, 720), X0, 600, alpha=a0)
    paste(fr, txt('MINES (1900)', (255, 220, 160), 'lucky', 50), X0 + 230, 300, alpha=a0)
    paste(fr, txt('ROBLOX', GREEN, 'lucky', 50), X0 + 530, 300, alpha=a0)
    rows = [(tot(c('04_11', 'monnaie', -0.2), t0, 0.5), 'UNE MONNAIE MAISON'), (c('04_11', 'dépenses', -0.2), 'DÉPENSÉE CHEZ LE PATRON'),
            (c('04_11', 'rachète', -0.2), "RACHETÉE AU PRIX QU'IL DÉCIDE")]
    for n, (tt, lab) in enumerate(rows):
        ps, pa = pop(s, tt, 0.3)
        y = 430 + n * 170
        paste(fr, txt(lab, WHITE, 'lucky', 46), X0 - 380, y, scale=ps, alpha=pa)
        cs, ca = pop(s, tt + 0.3, 0.25); cs2, ca2 = pop(s, tt + 0.5, 0.25)
        paste(fr, check_icon(90), X0 + 230, y, scale=cs, alpha=ca)
        paste(fr, check_icon(90), X0 + 530, y, scale=cs2, alpha=ca2)
for w in ('monnaie', 'dépenses', 'rachète'):
    ev('pop', c('04_11', w, 0.1), -16); ev('pop', c('04_11', w, 0.3), -16)

@sc('04_12')
def _(fr, s): attends(fr, s, TS['04_12'])
ev('scratch', TS['04_12'] - 0.05, -10)

@sc('04_13')
def _(fr, s):
    t0 = TS['04_13']; lt = s - t0
    s1, a1 = pop(s, t0, 0.3)
    paste(fr, tv('bank:concert_neon', lt, 980), X0 + 60, 470, scale=s1, alpha=a1)
    title(fr, s, t0 + 0.1, (('SI C’EST SI INJUSTE...', WHITE),), y=110, size=64, t1=TS['04_14'] - 0.2)
    tm = c('04_14', 'millionnaires', -0.3)
    cap(fr, s, tm, (('POURQUOI DES ', WHITE), ('MILLIONNAIRES', GOLD), (' ?', WHITE)), y=960, size=72)
    ps, pa = pop(s, tm, 0.3)
    paste(fr, icon('crown', 200), X0 + 520, 170, scale=ps, alpha=pa, rot=12)
ev('whoosh', TS['04_13'] - 0.1, -18); ev('impact', c('04_14', 'millionnaires', -0.3), -14)

@sc('04_15')
def _(fr, s):
    t0 = TS['04_15']; lt = s - t0
    full_clip(fr, 'bank:gratte_ciel_2', lt)
    dark(fr, 0.25)
    coins_rain(fr, s, t0, n=30, seed=12, dur=2.5)
    cap(fr, s, t0 + 0.2, (('CERTAINS GAGNENT ', WHITE), ('ÉNORMÉMENT', GOLD)), y=540, size=96)
ev('whoosh', TS['04_15'] - 0.1, -18); ev('coin', TS['04_15'] + 0.3, -13)

@sc('04_16')
def _(fr, s):
    t0 = TS['04_16']
    date_plate(fr, s, t0 + 0.1, 'DE JUILLET 2025 À JUIN 2026', y=160, size=56)
    tv_ = tot(c('04_16', 'versé', -0.2), t0, 0.3)
    paste(fr, txt('ROBLOX A VERSÉ...', WHITE, 'lucky', 60), W / 2, 300, alpha=prog(s, tv_, 0.3))
    counter(fr, s, tot(c('04_16', 'virgule', -0.5), t0, 0.45), c('04_16', 'milliard', 0.1), 1.7, 1, '', ' MILLIARD $', 'AUX CRÉATEURS', y=500, size=170,
            grad=GREENG)
    src(fr, 'Source : Roblox, RDC 2026 (données juillet 2025 – juin 2026)', a=prog(s, tv_, 0.4))
ev('riser', c('04_16', 'milliard', -0.9), -21, d=1.0); ev('impact', c('04_16', 'milliard', 0.1), -11)

def pyramid(fr, s, t0, hl=None, a=1.0):
    tiers = [(1100, (60, 120, 200)), (760, (90, 160, 240)), (440, (255, 200, 60)), (160, (255, 90, 90))]
    for i, (w, col) in enumerate(tiers):
        ps, pa = pop(s, t0 + i * 0.12, 0.3)
        y = 820 - i * 150
        glow = (hl == i)
        paste(fr, panel(w, 130, top=shade(col, 1.25 if glow else 1.0), bot=shade(col, 0.75), r=20, lip=12), 820, y, scale=ps, alpha=pa * a)

@sc('04_17')
def _(fr, s):
    t0 = TS['04_17']
    pyramid(fr, s, t0, hl=2)
    ps, pa = pop(s, c('04_17', 'mille', -0.2), 0.3)
    paste(fr, txt('LES 1 000 PLUS GROS', WHITE, 'lucky', 56), 1500, 380, scale=ps, alpha=pa)
    s2, a2 = pop(s, c('04_17', 'virgule', -0.3), 0.3)
    paste(fr, rich((('1,4 M $', WHITE),), 'lucky', 130, grad=GOLDG), 1500, 520, scale=s2, alpha=a2)
    paste(fr, txt('CHACUN, EN MOYENNE', SOFT, 'lucky', 44), 1500, 620, scale=s2, alpha=a2)
    src(fr, 'Source : Roblox, RDC 2026', a=pa)
ev('pop', TS['04_17'], -16); ev('impact', c('04_17', 'virgule', -0.3), -13)

@sc('04_18')
def _(fr, s):
    t0 = TS['04_18']; t9 = TS['04_19']
    if s < t9:
        pyramid(fr, s, t0 - 2, hl=3)
        ps, pa = pop(s, t0 + 0.1, 0.3)
        paste(fr, txt('ET LES 10 PLUS GROS...', WHITE, 'lucky', 70), 1440, 250, scale=ps, alpha=pa)
        glow = 0.5 + 0.5 * math.sin(s * 10)
        paste(fr, panel(200, 150, top=(255, 230, 120), bot=(255, 120, 40), r=24, lip=12), 820, 370, alpha=glow * pa)
        dark(fr, 0.5 * prog(s, TE['04_18'], 0.4))
    else:
        dark(fr, 0.6)
        big(fr, s, t9 - 0.02, '65,7 M $', y=470, size=280, grad=GOLDG)
        flash(fr, s, t9 - 0.02)
        stamp(fr, s, TS['04_20'], 'CHACUN', W / 2 + 200, 740, col=(255, 90, 90), rot=-6, size=96)
        src(fr, 'Source : Roblox, RDC 2026 · moyenne des 10 plus gros créateurs')
ev('riser', TS['04_18'] + 0.2, -19, d=1.6); ev('impact', TS['04_19'] - 0.02, -7); ev('flash', TS['04_19'] - 0.02, -15); ev('stamp', TS['04_20'], -9)

@sc('04_21')
def _(fr, s):
    t0 = TS['04_21']
    rm, _h = PV.room()
    ps, pa = pop(s, t0, 0.35)
    paste(fr, rm, 640, 560, scale=0.72 * ps, alpha=pa)
    s0, a0 = pop(s, c('04_21', 'ado', -0.3), 0.3)
    paste(fr, txt('UN ADO SEUL ?', WHITE, 'lucky', 54), 640, 880, scale=s0, alpha=a0)
    cap(fr, s, t0 + 0.1, (('DERRIÈRE CES ', WHITE), ('COMPTES', GOLD)), y=150, size=64)
    cross(fr, s, c('04_21', 'mais', -0.1), 640, 560, 480, rot=-30)
    s2, a2 = pop(s, c('04_21', 'studios', -0.3), 0.35)
    paste(fr, icon('studio', 320), 1440, 470, scale=s2, alpha=a2)
    for i in range(6):
        paste(fr, PV.mini_avatar(i), 1240 + i * 80, 720 + (i % 2) * 20, scale=0.9 * s2, alpha=a2)
    paste(fr, txt('DES STUDIOS ENTIERS', GREEN, 'lucky', 58), 1440, 880, scale=s2, alpha=a2)
ev('pop', c('04_21', 'ado', -0.3), -15); ev('stamp', c('04_21', 'mais', -0.1), -13); ev('pop', c('04_21', 'studios', -0.3), -13)

@sc('04_22')
def _(fr, s):
    t0 = TS['04_22']; lt = s - t0
    ctx(fr, 'SELON STARTER STORY')
    for n, (nm, x) in enumerate([('bank:construction', 520), ('bank:gratte_ciel', 1040), ('bank:magasin', 1560)]):
        ps, pa = pop(s, t0 + 0.15 * n, 0.3)
        paste(fr, tv(nm, lt + n, 470, small=True), x, 470, scale=ps, alpha=pa)
    cap(fr, s, c('04_22', 'jeunes', -0.2), (('DE JEUNES CRÉATEURS QUI ', WHITE), ('VIVENT DE ROBLOX', GREEN)), y=820, size=64)
ev('whoosh', TS['04_22'] - 0.1, -18)

@sc('04_23')
def _(fr, s):
    t0 = TS['04_23']
    dark(fr, 0.55)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    k = prog(s, t0, 0.4)
    d.polygon([(X0 - 90, 0), (X0 + 90, 0), (X0 + 360, 980), (X0 - 360, 980)], fill=(255, 250, 200, int(70 * k)))
    fr.alpha_composite(lay)
    ps, pa = pop(s, t0 + 0.1, 0.35)
    paste(fr, person('studio', 64), X0, 620, scale=ps, alpha=pa)
    cap(fr, s, t0 + 0.3, (("L'HISTOIRE DE ", WHITE), ("L'UN D'EUX", GOLD)), y=960, size=64)
ev('whoosh', TS['04_23'], -18)

@sc('04_24')
def _(fr, s):
    t0 = TS['04_24']
    ctx(fr, 'SELON STARTER STORY')
    s1, a1 = pop(s, tot(c('04_24', 'lycée', -0.3), t0, 0.3), 0.35)
    paste(fr, icon('cal', 140), 380, 300, scale=s1, alpha=a1)
    paste(fr, txt('SES ANNÉES DE LYCÉE', WHITE, 'lucky', 54), 740, 300, scale=s1, alpha=a1)
    te = tot(c('04_24', 'énorme', -0.2), t0, 0.6)
    n = int(prog(s, te, 2.2) * 16)
    for i in range(n):
        x = 480 + (i % 4) * 110; y = 860 - (i // 4) * 100
        paste(fr, tile(110, [(255, 90, 90), (60, 170, 255), GOLD, GREEN][i % 4]), x, y)
    paste(fr, txt('UN ÉNORME JEU', WHITE, 'lucky', 50), 640, 960, alpha=prog(s, te, 0.3))
    counter(fr, s, c('04_24', 'trois', -0.2), c('04_24', 'dollars', 0.1), 300000, 0, '≈ ', ' $', 'INVESTIS', x=1390, y=560, size=140)
ev('pop', tot(c('04_24', 'lycée', -0.3), TS['04_24'], 0.3), -15); ev('riser', c('04_24', 'trois', -0.6), -21, d=0.6); ev('impact', c('04_24', 'dollars', 0.1), -13)

@sc('04_25')
def _(fr, s):
    t0 = TS['04_25']
    u = prog(s, t0, 1.6)
    y = 600 - 380 * math.sin(min(u, 0.5) * math.pi) if u < 0.5 else lerp(220, 980, e_inout((u - 0.5) * 2))
    paste(fr, icon('rocket', 260), X0, y, rot=0 if u < 0.5 else 180 * (u - 0.5) * 2)
    stamp(fr, s, t0 + 0.9, 'FLOP', X0 + 380, 420, col=(255, 90, 90), rot=-10, size=120)
    cap(fr, s, t0 + 0.1, (("LE JEU N'A ", WHITE), ('JAMAIS DÉCOLLÉ', RED)), y=960, size=66)
ev('riser', TS['04_25'], -20, d=0.6); ev('buzz', TS['04_25'] + 0.9, -12)

@sc('04_26')
def _(fr, s):
    t0 = TS['04_26']
    ps, pa = pop(s, t0, 0.35)
    paste(fr, person('studio', 50, mood='sad'), 520, 600, scale=ps, alpha=pa)
    tag(fr, s, t0 + 0.1, 'ÉPUISÉ', 520, 300, col=(200, 210, 230), size=56)
    ti = c('04_26', 'inverse', -0.2)
    s2, a2 = pop(s, c('04_26', 'petit', -0.2), 0.35)
    paste(fr, tile(150, GREEN), 1200, 560, scale=s2, alpha=a2)
    paste(fr, txt('UN PETIT JEU', GREEN, 'lucky', 60), 1200, 400, scale=s2, alpha=a2)
    s3, a3 = pop(s, c('04_26', 'deux', -0.2), 0.35)
    paste(fr, icon('cal', 190), 1580, 560, scale=s3, alpha=a3)
    paste(fr, txt('2 SEMAINES', WHITE, 'lucky', 60), 1580, 730, scale=s3, alpha=a3)
    cap(fr, s, ti, (("L'INVERSE", GOLD),), y=960, size=72, t1=c('04_26', 'petit', -0.3))
ev('pop', c('04_26', 'petit', -0.2), -15); ev('pop', c('04_26', 'deux', -0.2), -15)

@sc('04_27')
def _(fr, s):
    t0 = TS['04_27']
    counter(fr, s, tot(c('04_27', 'quarante', -0.2), t0, 0.2), c('04_27', 'dollars', 0.1), 45000, 0, '≈ ', ' $', 'PAR MOIS', y=480, size=200, grad=GREENG)
    coins_rain(fr, s, c('04_27', 'dollars', 0.1), n=30, seed=21, dur=2)
    ctx(fr, 'SELON STARTER STORY')
ev('riser', c('04_27', 'dollars', -0.5), -21, d=0.6); ev('impact', c('04_27', 'dollars', 0.1), -11); ev('coin', c('04_27', 'dollars', 0.2), -13)

@sc('04_28')
def _(fr, s):
    t0 = TS['04_28']
    title(fr, s, t0, (('SA ', WHITE), ('LEÇON', GOLD)), y=170, size=84)
    cards(fr, s, [(c('04_28', 'teste', -0.2), 'loupe', "1. TESTE\nD'ABORD", None, (90, 170, 255)),
                  (c('04_28', 'construis', -0.2), 'studio', '2. CONSTRUIS\nENSUITE', None, (60, 200, 90))], y=600, w=460, h=470, isz=200, tsize=50)
ev('pop', c('04_28', 'teste', -0.2), -15); ev('pop', c('04_28', 'construis', -0.2), -15)

@sc('04_29')
def _(fr, s):
    t0 = TS['04_29']
    title(fr, s, t0, (('LA RECETTE ', WHITE), ('EN 3 IDÉES', GOLD)), y=150, size=80)
    items = [(TS['04_30'], 'cursor', 'ENVIE DE\nCLIQUER', None, (90, 170, 255)), (TS['04_31'], 'people', 'ENTRE\nAMIS', None, (255, 120, 90)),
             (TS['04_32'], 'loop', 'ON Y\nREVIENT', None, (60, 200, 90))]
    for i in range(3):
        es, ea = pop(s, t0 + 0.2 + 0.1 * i, 0.3)
        if s < items[i][0]:
            paste(fr, panel(420, 450, top=(58, 66, 100), bot=(34, 40, 66), r=30, lip=12), W / 2 + (i - 1) * 460, 600, scale=es, alpha=ea * 0.8)
            paste(fr, txt(str(i + 1), (120, 130, 160), 'lucky', 160), W / 2 + (i - 1) * 460, 590, scale=es, alpha=ea)
    cards(fr, s, items, y=600, w=420, h=450, isz=190, tsize=50, gap=40)
ev('pop', TS['04_29'] + 0.2, -17)
for k in ('04_30', '04_31', '04_32'): ev('pop', TS[k], -14)

@sc('04_33')
def _(fr, s):
    t0 = TS['04_33']
    ctx(fr, 'RECONSTITUTION')
    gs, ga = pop(s, t0, 0.45)
    paste(fr, PV.garden(), X0 + 60, 600 + (1 - ga) * 200, scale=0.95)
    for i, (x, y, v, r) in enumerate(PV.crowd()[:40]):
        ps, pa = pop(s, t0 + 0.2 + r * 1.2, 0.25)
        if pa > 0: paste(fr, PV.mini_avatar(v), x, y - 40, scale=(0.55 + (y - 700) / 360 * 0.7) * ps, alpha=pa)
    cap(fr, s, c('04_33', 'jardin', -0.3), (('LE JEU DE JARDIN ', WHITE), ('DU DÉBUT', GREEN)), y=160, size=72)
    stamp(fr, s, c('04_33', 'exemple', -0.2), 'BON EXEMPLE', 1560, 860, col=(60, 210, 90), rot=-6, size=58)
ev('whoosh', TS['04_33'] - 0.1, -18); ev('stamp', c('04_33', 'exemple', -0.2), -13)

@sc('04_34')
def _(fr, s):
    t0 = TS['04_34']
    date_plate(fr, s, t0 + 0.05, 'AVRIL 2025', y=150)
    gs, ga = pop(s, t0 + 0.1, 0.35)
    paste(fr, PV.garden(), 620, 600, scale=0.55 * gs, alpha=ga)
    counter(fr, s, c('04_34', 'environ', 0.0), c('04_34', 'joueurs', 0.0), 1000, 0, '≈ ', '', 'JOUEURS', x=620, y=830, size=90, lab_size=40)
    s2, a2 = pop(s, c('04_34', 'studio', -0.2), 0.35)
    paste(fr, icon('studio', 280), 1420, 470, scale=s2, alpha=a2)
    paste(fr, txt('UN STUDIO PRO', WHITE, 'lucky', 58), 1420, 660, scale=s2, alpha=a2)
    s3, a3 = pop(s, c('04_34', 'part', -0.2), 0.35)
    paste(fr, icon('pie', 170), 1420, 820, scale=s3, alpha=a3)
    paste(fr, txt('ACHÈTE UNE PART', GOLD, 'lucky', 50), 1420, 950, scale=s3, alpha=a3)
ev('pop', c('04_34', 'studio', -0.2), -15); ev('coin', c('04_34', 'part', -0.2), -13)

@sc('04_35')
def _(fr, s):
    t0 = TS['04_35']
    s1, a1 = pop(s, t0, 0.3)
    paste(fr, icon('lock', 260), 640, 500, scale=s1, alpha=a1)
    paste(fr, txt('MONTANT :', WHITE, 'lucky', 80), 1300, 430, scale=s1, alpha=a1)
    paste(fr, txt('? ? ?', GOLD, 'lucky', 140), 1300, 580, scale=s1, alpha=a1)
    stamp(fr, s, t0 + 0.8, 'PAS RENDU PUBLIC', 1200, 820, col=(255, 90, 90), rot=-5, size=60)
ev('pop', TS['04_35'], -15); ev('stamp', TS['04_35'] + 0.8, -12)

@sc('04_36')
def _(fr, s):
    t0 = TS['04_36']
    paste(fr, PV.garden(), X0, 620, scale=0.8)
    te = c('04_36', 'équipe', -0.3)
    for i in range(8):
        ps, pa = pop(s, te + i * 0.08, 0.3)
        ang = i / 8 * 2 * math.pi
        paste(fr, PV.mini_avatar(i % 6), X0 + 520 * math.cos(ang), 640 + 250 * math.sin(ang), scale=1.1 * ps, alpha=pa)
    s2, a2 = pop(s, c('04_36', 'semaine', -0.3), 0.3)
    paste(fr, panel(820, 110, top=(90, 240, 110), bot=(30, 180, 60), r=26, lip=10), X0, 170, scale=s2, alpha=a2)
    paste(fr, txt('MISE À JOUR CHAQUE SEMAINE', WHITE, 'lucky', 50), X0, 164, scale=s2, alpha=a2)
    cap(fr, s, te, (('UNE ', WHITE), ('GROSSE ÉQUIPE', GOLD)), y=980, size=62)
ev('pop', c('04_36', 'équipe', -0.3), -16); ev('pop', c('04_36', 'semaine', -0.3), -15)

@sc('04_37')
def _(fr, s):
    t0 = TS['04_37']
    date_plate(fr, s, t0, '2 MOIS PLUS TARD', y=170)
    s1, a1 = pop(s, c('04_37', 'record', -0.2), 0.35)
    paste(fr, icon('trophy', 300), 700, 560, scale=s1, alpha=a1, rot=-5)
    paste(fr, rich((('21,6 M', WHITE),), 'lucky', 170, grad=GOLDG), 1360, 520, scale=s1, alpha=a1)
    paste(fr, txt('RECORD MONDIAL', WHITE, 'lucky', 60), 1360, 660, scale=s1, alpha=a1)
    flash(fr, s, c('04_37', 'record', -0.2), 0.25, 100)
ev('impact', c('04_37', 'record', -0.2), -10); ev('flash', c('04_37', 'record', -0.2), -16)

@sc('04_38')
def _(fr, s):
    t0 = TS['04_38']; lt = s - t0
    date_plate(fr, s, t0 + 0.05, 'OCTOBRE 2025', y=150)
    ps, pa = pop(s, tot(c('04_38', 'autre', -0.2), t0, 0.3), 0.3)
    paste(fr, icard('rocket', 'UN AUTRE JEU', None, (255, 90, 90), 400, 420, 190, 50), 480, 540, scale=ps, alpha=pa, rot=-3)
    counter(fr, s, tot(c('04_38', 'virgule', -0.6), t0, 0.5), c('04_38', 'millions', 0.1), 25.4, 1, '', ' M', 'JOUEURS EN MÊME TEMPS', x=1330, y=480, size=170, lab_size=48)
    t9 = TS['04_39']
    s3, a3 = pop(s, t9, 0.3)
    paste(fr, icon('trophy', 150), 1000, 860, scale=s3, alpha=a3)
    paste(fr, txt("RECORD POUR UN SEUL JEU (À L'ÉPOQUE)", GOLD, 'lucky', 46), 1400, 860, scale=s3, alpha=a3)
ev('pop', tot(c('04_38', 'autre', -0.2), TS['04_38'], 0.3), -15); ev('riser', c('04_38', 'virgule', -1.0), -21, d=0.6); ev('impact', c('04_38', 'millions', 0.1), -11); ev('pop', TS['04_39'], -15)

@sc('04_40')
def _(fr, s):
    t0 = TS['04_40']
    for i in range(5):
        ps, pa = pop(s, t0 + i * 0.07, 0.3)
        paste(fr, bill(360), X0 - 20 + i * 8, 600 - i * 40, scale=ps, alpha=pa, rot=-4 + i * 2)
    cap(fr, s, t0 + 0.1, (("L'ARGENT ", WHITE), ('EXISTE', GREEN)), y=250, size=100)
ev('coin', TS['04_40'], -13)

@sc('04_41')
def _(fr, s):
    t0 = TS['04_41']
    title(fr, s, t0, (('MAIS REGARDE ', WHITE), ('QUI LE GAGNE', GOLD)), y=150, size=76)
    cartes_cachees(fr, s, t0 + 0.15, [c('04_41', 'studios', -0.2), c('04_41', 'équipes', -0.2), c('04_41', 'investir', -0.5)], y=600, w=420, h=440)
    cards(fr, s, [(c('04_41', 'studios', -0.2), 'studio', 'DES STUDIOS', None, (90, 170, 255)),
                  (c('04_41', 'équipes', -0.2), 'people', 'DES ÉQUIPES', None, (255, 120, 90)),
                  (c('04_41', 'investir', -0.5), 'dollar', 'DE L’ARGENT\nÀ INVESTIR', None, (60, 200, 90))], y=600, w=420, h=440, tsize=48)
ev('pop', TS['04_41'] + 0.15, -17)
for w in ('studios', 'équipes'): ev('pop', c('04_41', w, -0.2), -15)
ev('coin', c('04_41', 'investir', -0.5), -14)

# ======================================================== 05_01 → 05_14 : « Roblox perd de l'argent »
@functools.lru_cache(None)
def sign(text, w=380):
    im = Image.new('RGBA', (w, 330), (0, 0, 0, 0))
    im.alpha_composite(panel(w, 170, top=WHITE, bot=(230, 232, 240), r=16, ow=6, lip=8, shine=False), (0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((w / 2 - 10, 170, w / 2 + 10, 330), 4, fill=(150, 100, 60), outline=OUT, width=4)
    d.multiline_text((w / 2, 88), text, font=font('lucky', 58), anchor='mm', align='center', spacing=2, fill=RED, stroke_width=3, stroke_fill=OUT)
    return im

@sc('05_01')
def _(fr, s):
    t0 = TS['05_01']
    for i in range(5):
        ps, pa = pop(s, t0 + 0.08 * i, 0.3)
        x = 380 + i * 170; bob = 10 * math.sin(s * 5 + i)
        paste(fr, PV.mini_avatar(i), x, 700 + bob, scale=1.6 * ps, alpha=pa)
        if i in (1, 3): paste(fr, sign('ON VEUT\nPLUS'), x + 20, 470 + bob, scale=0.7 * ps, alpha=pa, rot=-6 + 4 * i)
    cap(fr, s, t0 + 0.3, (('UNE PLUS GROSSE PART ?', WHITE),), y=180, size=70, t1=c('05_01', 'réponse', -0.3))
    tr = c('05_01', 'perd', -0.3)
    k = e_back(prog(s, tr, 0.4))
    if k > 0:
        paste(fr, bubble("« Roblox perd de l'argent,\nil ne peut pas payer plus. »", size=50, tail='left'), 1420, 330, scale=k)
        paste(fr, icon('bank', 200), 1620, 680, scale=k)
    ctx(fr, 'RECONSTITUTION')
ev('pop', TS['05_01'], -16); ev('pop', c('05_01', 'perd', -0.3), -14)

@sc('05_02')
def _(fr, s):
    t0 = TS['05_02']
    s1, a1 = pop(s, t0, 0.3)
    paste(fr, icon('file', 340), 720, 520, scale=s1, alpha=a1, rot=-4)
    paste(fr, check_icon(130), 830, 640, scale=s1, alpha=a1)
    cap(fr, s, t0 + 0.1, (('VRAI... ', WHITE), ('SUR LE PAPIER', GOLD)), x=1360, y=520, size=78)
ev('pop', TS['05_02'], -15)

@sc('05_03')
def _(fr, s):
    t0 = TS['05_03']
    date_plate(fr, s, t0 + 0.05, '2025', y=170)
    paste(fr, txt('ROBLOX A PERDU...', WHITE, 'lucky', 64), W / 2, 320, alpha=prog(s, tot(c('05_03', 'perdu', -0.2), t0, 0.3), 0.3))
    counter(fr, s, tot(c('05_03', 'un', -0.1), t0, 0.45), c('05_03', 'milliard', 0.1), 1.07, 2, '≈ ', ' MILLIARD $', 'DE PERTES EN 2025', y=520, size=150, grad=REDG)
    src(fr, 'Source : Roblox, résultats annuels 2025')
ev('riser', c('05_03', 'milliard', -0.5), -21, d=0.6); ev('impact', c('05_03', 'milliard', 0.1), -11)

@sc('05_04')
def _(fr, s):
    t0 = TS['05_04']; lt = s - t0
    s1, a1 = pop(s, t0 - 0.05, 0.25)
    paste(fr, tv('arch:vol', lt, 760), X0 + 100, 520, scale=s1, alpha=a1)
    title(fr, s, t0, (("OÙ PART L'ARGENT ?", GOLD),), y=120, size=80)
    ctx(fr, 'ARCHIVE 1952 · DOMAINE PUBLIC', dot=GOLD)
    src(fr, '« What Makes Us Tick » (1952) — Prelinger Archives', a=a1)
ev('whoosh', TS['05_04'] - 0.1, -17)

@sc('05_05')
def _(fr, s):
    t0 = TS['05_05']
    title(fr, s, t0, (("OÙ PART L'ARGENT", GOLD),), y=130, size=72)
    cards(fr, s, [(c('05_05', 'paiements', -0.2), 'people', 'CRÉATEURS', 'PAIEMENTS', (60, 200, 90)),
                  (c('05_05', 'serveurs', -0.2), 'server', 'SERVEURS', None, (90, 170, 255)),
                  (c('05_05', 'sécurité', -0.2), 'shield', 'SÉCURITÉ', '& MODÉRATION', (255, 160, 60)),
                  (c('05_05', 'apple', -0.2), 'tablet', 'APPLE\n& GOOGLE', 'SUR TÉLÉPHONE', (255, 90, 90))], y=580, w=370, h=430, isz=170, tsize=44, gap=34)
for w in ('paiements', 'serveurs', 'sécurité', 'apple'): ev('pop', c('05_05', w, -0.2), -15)

@sc('05_06')
def _(fr, s):
    t0, t7, t8 = TS['05_06'], TS['05_07'], TS['05_08']
    ctx(fr, 'UN DÉTAIL DE COMPTABLE', dot=GOLD)
    if s < t7:
        s1, a1 = pop(s, t0, 0.35)
        paste(fr, icon('calc', 300), 620, 520, scale=s1, alpha=a1, rot=-5)
        s2, a2 = pop(s, tot(c('05_06', 'achètes', -0.2), t0, 0.4), 0.3)
        paste(fr, coin(160), 1250, 440, scale=s2, alpha=a2)
        paste(fr, txt('ACHAT DE ROBUX', WHITE, 'lucky', 54), 1250, 590, scale=s2, alpha=a2)
        s3, a3 = pop(s, c('05_06', 'jour', -0.3), 0.3)
        paste(fr, txt("PAS TOUT COMPTÉ LE JOUR J", GOLD, 'lucky', 54), 1250, 700, scale=s3, alpha=a3)
    elif s < t8:
        title(fr, s, t7, (('ÉTALÉ SUR ', WHITE), ('PLUSIEURS MOIS', GOLD)), y=180, size=76)
        for i in range(6):
            ps, pa = pop(s, t7 + 0.1 + i * 0.12, 0.3)
            x = 470 + i * 240
            paste(fr, icon('cal', 150), x, 520, scale=ps, alpha=pa)
            paste(fr, coin(70), x, 660, scale=ps, alpha=pa)
    else:
        title(fr, s, t8, (('PAS TOUT DE SUITE ', WHITE), ('DANS LES COMPTES', GOLD)), y=180, size=72)
        hbars(fr, s, [(t8 + 0.1, 'ENCAISSÉ', 100, (60, 210, 90)), (c('05_08', 'comptes', -0.3), 'COMPTÉ', 45, (255, 200, 60))],
              x0=700, y0=470, bw=950, bh=110, gap=80, unit='', vmax=100)
ev('pop', TS['05_06'], -15); ev('coin', tot(c('05_06', 'achètes', -0.2), TS['05_06'], 0.4), -14); ev('whoosh', TS['05_07'], -18)
for i in range(6): ev('tick', TS['05_07'] + 0.1 + i * 0.12, -18)
ev('pop', TS['05_08'] + 0.1, -16)

@sc('05_09')
def _(fr, s):
    t0 = TS['05_09']
    ctx(fr, 'PEOPLE MAKE GAMES, DÈS 2021')
    te = c('05_09', 'entreprise', -0.2)
    if s < te + 0.2:
        a0 = 1 - prog(s, te - 0.1, 0.3)
        date_plate(fr, s, t0 + 0.05, 'DÈS 2021', y=300)
        s0, a00 = pop(s, tot(c('05_09', 'point', -0.3), t0, 0.35), 0.35)
        paste(fr, icon('bulb', 260), W / 2, 600, scale=s0, alpha=a00 * a0)
        paste(fr, txt('UN POINT SIMPLE', WHITE, 'lucky', 64), W / 2, 820, scale=s0, alpha=a00 * a0)
    s1, a1 = pop(s, te, 0.35)
    paste(fr, bubble("« Pas d'argent » ?", size=70), 640, 400, scale=s1, alpha=a1)
    s2, a2 = pop(s, c('05_09', 'dizaines', -0.3), 0.35)
    paste(fr, icon('chart', 300), 1400, 460, scale=s2, alpha=a2)
    paste(fr, txt('DES DIZAINES DE', WHITE, 'lucky', 54), 1400, 680, scale=s2, alpha=a2)
    paste(fr, txt('MILLIARDS $ EN BOURSE', GOLD, 'lucky', 64), 1400, 760, scale=s2, alpha=a2)
    if s > c('05_09', 'dizaines', -0.3): coins_rain(fr, s, c('05_09', 'dizaines', -0.3), n=16, seed=31, dur=2, x0=1000)
ev('pop', c('05_09', 'entreprise', -0.2), -15); ev('impact', c('05_09', 'dizaines', -0.3), -13)

@sc('05_10')
def _(fr, s):
    t0 = TS['05_10']; lt = s - t0
    s1, a1 = pop(s, t0 - 0.05, 0.25)
    paste(fr, tv('arch:profits', lt, 700), X0 + 100, 470, scale=s1, alpha=a1)
    cap(fr, s, t0 + 0.2, (('INVESTIR ', WHITE), ('POUR GRANDIR', GREEN)), y=920, size=70)
    ctx(fr, 'ARCHIVE 1954 · DOMAINE PUBLIC', dot=GOLD)
    src(fr, "« It's Everybody's Business » (1954) — Prelinger Archives", a=a1)
ev('whoosh', TS['05_10'] - 0.1, -18); ev('coin', TS['05_10'] + 0.6, -15)

@sc('05_11')
def _(fr, s):
    t0, t2 = TS['05_11'], TS['05_12']
    dark(fr, 0.4 * prog(s, t0, 0.3))
    stamp(fr, s, t0 + 0.05, "C'EST UN CHOIX", W / 2, 400, col=(60, 210, 90), rot=-5, size=110)
    s2, a2 = pop(s, t2, 0.3)
    paste(fr, txt('PAS UNE OBLIGATION', WHITE, 'lucky', 90), W / 2, 640, scale=s2, alpha=a2)
ev('stamp', TS['05_11'] + 0.05, -10); ev('pop', TS['05_12'], -13)

@functools.lru_cache(None)
def sub_button(done=False):
    w, h = 520, 130
    col = (120, 126, 140) if done else (255, 60, 60)
    im = panel(w, h, top=shade(col, 1.1), bot=shade(col, 0.82), r=30, lip=12)
    d = ImageDraw.Draw(im)
    d.text((w / 2, h / 2 - 2), 'ABONNÉ !' if done else "S'ABONNER", font=font('lucky', 64), anchor='mm', fill=WHITE, stroke_width=4, stroke_fill=OUT)
    return im

@sc('05_13')
def _(fr, s):
    t0 = TS['05_13']
    s1, a1 = pop(s, t0, 0.4)
    lg = PV.logo().resize((240, 240), Image.LANCZOS)
    paste(fr, lg, X0, 330, scale=s1, alpha=a1)
    paste(fr, txt('REDPOULL', WHITE, 'lucky', 90), X0, 520, scale=s1, alpha=a1)
    paste(fr, txt("L'ARGENT DERRIÈRE CE QUE TOUT LE MONDE CONNAÎT", GOLD, 'lucky', 44), X0, 610, scale=s1, alpha=a1 * prog(s, c('05_13', 'argent', -0.2), 0.3))
    ta = c('05_13', 'abonne', -0.3)
    tclick = ta + 0.55
    done = s > tclick + 0.05
    bs, ba = pop(s, ta - 0.4, 0.35)
    press_ = 0.9 if tclick <= s < tclick + 0.12 else 1.0
    paste(fr, sub_button(done), X0, 790, scale=bs * press_, alpha=ba)
    u = e_inout(prog(s, ta - 0.3, 0.8))
    if ba > 0: paste(fr, cursor(90), lerp(1700, X0 + 80, u), lerp(1040, 820, u))
    if done:
        bs2, ba2 = pop(s, tclick + 0.15, 0.3)
        paste(fr, icon('cloche', 130), X0 + 370, 790, scale=bs2, alpha=ba2, rot=15 * math.sin(s * 16) * (1 - prog(s, tclick + 0.15, 1.2)))
    cap(fr, s, TS['05_14'], (('ÇA PREND ', WHITE), ('UNE SECONDE', GREEN)), y=960, size=60)
ev('pop', TS['05_13'], -15); ev('click', c('05_13', 'abonne', 0.25), -10); ev('ding', c('05_13', 'abonne', 0.4), -14)
