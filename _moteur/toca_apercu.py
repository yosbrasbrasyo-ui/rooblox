# toca_apercu.py — aperçu du style « Redpoull × Toca Boca » (tout est dessiné ici, aucune image d'un autre créateur)
import os, math, random, sys
from PIL import Image, ImageDraw, ImageFilter
from rbx import *

SCR = '/tmp/claude-0/s/493166595728/scratchpad'
DEST = '/home/user/rooblox/TOCA_BOCA/APERCUS'
os.makedirs(DEST, exist_ok=True)

CANDY = [(255, 92, 140), (255, 196, 40), (60, 200, 255), (130, 230, 90), (180, 120, 255), (255, 140, 60)]
THEMES = {  # fond par chapitre : (haut, bas)
    'rose': ((255, 150, 190), (255, 214, 120)),
    'bleu': ((90, 190, 255), (170, 240, 220)),
    'violet': ((160, 120, 255), (255, 150, 200)),
    'jaune': ((255, 214, 80), (255, 150, 110)),
}

# ---------- fond « salle de jeux » ----------
def bg(t, theme='rose', seed=3):
    c0, c1 = THEMES[theme]
    fr = vgrad(W, H, c0, c1)
    d = ImageDraw.Draw(fr)
    # damier de pois très doux
    for y in range(-40, H + 80, 80):
        for x in range(-40, W + 80, 80):
            o = (y // 80) % 2 * 40
            d.ellipse((x + o - 7 + (t * 12) % 80, y - 7, x + o + 7 + (t * 12) % 80, y + 7), fill=shade(c0, 1.12))
    # grosses formes flottantes (jouets)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    rnd = random.Random(seed)
    for i in range(16):
        x = rnd.uniform(0, W); y = rnd.uniform(0, H); r = rnd.uniform(40, 120)
        y += math.sin(t * 0.8 + i) * 20; x += math.cos(t * 0.5 + i * 2) * 14
        col = CANDY[i % len(CANDY)] + (120,)
        k = i % 3
        if k == 0: dl.ellipse((x - r, y - r, x + r, y + r), fill=col)
        elif k == 1: dl.rounded_rectangle((x - r, y - r, x + r, y + r), int(r * 0.35), fill=col)
        else:
            pts = [(x + r * math.cos(a * math.pi / 5 - math.pi / 2 + t * 0.2) * (1 if a % 2 == 0 else 0.45),
                    y + r * math.sin(a * math.pi / 5 - math.pi / 2 + t * 0.2) * (1 if a % 2 == 0 else 0.45)) for a in range(10)]
            dl.polygon(pts, fill=col)
    lay = lay.filter(ImageFilter.GaussianBlur(10))
    fr.alpha_composite(lay)
    # voile central pour la lisibilité
    v = Image.new('L', (W, H), 0); ImageDraw.Draw(v).ellipse((260, 120, W - 260, H - 60), fill=90)
    v = v.filter(ImageFilter.GaussianBlur(140))
    wh = Image.new('RGBA', (W, H), (255, 255, 255, 255)); wh.putalpha(v)
    fr.alpha_composite(wh)
    return fr

# ---------- icône d'appli dessinée (style jouet, pas le vrai logo) ----------
def app_tile(kind, size=360, col=(255, 196, 40)):
    S = 3; s = size * S
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8 * S, 14 * S, s - 8 * S, s - 2 * S), int(s * 0.24), fill=shade(col, 0.7))
    d.rounded_rectangle((8 * S, 8 * S, s - 8 * S, s - 8 * S), int(s * 0.24), fill=col, outline=OUT, width=6 * S)
    d.rounded_rectangle((30 * S, 22 * S, s - 30 * S, s * 0.42), int(s * 0.18), fill=shade(col, 1.18))
    c = s / 2
    if kind == 'helico':
        d.ellipse((c - s * .26, c - s * .14, c + s * .18, c + s * .2), fill=(255, 80, 80), outline=OUT, width=5 * S)
        d.ellipse((c - s * .02, c - s * .08, c + s * .14, c + s * .06), fill=(170, 230, 255), outline=OUT, width=4 * S)
        d.rounded_rectangle((c + s * .12, c - s * .02, c + s * .38, c + s * .05), 8 * S, fill=(255, 80, 80), outline=OUT, width=4 * S)
        d.rounded_rectangle((c - s * .36, c - s * .27, c + s * .3, c - s * .22), 6 * S, fill=(60, 60, 80), outline=OUT, width=3 * S)
        d.rectangle((c - s * .03, c - s * .23, c + s * .01, c - s * .13), fill=OUT)
        d.rounded_rectangle((c - s * .24, c + s * .24, c + s * .16, c + s * .28), 6 * S, fill=(60, 60, 80))
    elif kind == 'tv':
        d.rounded_rectangle((c - s * .3, c - s * .2, c + s * .3, c + s * .22), 24 * S, fill=(60, 64, 90), outline=OUT, width=5 * S)
        d.rounded_rectangle((c - s * .24, c - s * .14, c + s * .24, c + s * .16), 16 * S, fill=(130, 230, 160))
        d.polygon([(c - s * .05, c - s * .07), (c - s * .05, c + s * .09), (c + s * .09, c + s * .01)], fill=WHITE, outline=OUT)
        d.line((c - s * .12, c - s * .2, c - s * .2, c - s * .32), fill=OUT, width=6 * S)
        d.line((c + s * .12, c - s * .2, c + s * .2, c - s * .32), fill=OUT, width=6 * S)
    elif kind == 'monde':
        d.ellipse((c - s * .28, c - s * .28, c + s * .28, c + s * .28), fill=(80, 170, 255), outline=OUT, width=5 * S)
        d.ellipse((c - s * .18, c - s * .16, c + s * .02, c + s * .04), fill=(110, 220, 90))
        d.ellipse((c + s * .02, c + s * .02, c + s * .2, c + s * .18), fill=(110, 220, 90))
        d.ellipse((c - s * .1, c - s * .1, c - s * .02, c - s * .02), fill=WHITE)
    else:  # visage générique
        d.ellipse((c - s * .26, c - s * .24, c + s * .26, c + s * .28), fill=(255, 220, 180), outline=OUT, width=5 * S)
        d.ellipse((c - s * .14, c - s * .06, c - s * .06, c + s * .02), fill=OUT)
        d.ellipse((c + s * .06, c - s * .06, c + s * .14, c + s * .02), fill=OUT)
        d.arc((c - s * .12, c, c + s * .12, c + s * .16), 10, 170, fill=OUT, width=5 * S)
    return im.resize((size, size), Image.LANCZOS)

# ---------- barre du haut : appli + étape n/16 ----------
def topbar(fr, name, n, total=16, col=(255, 196, 40), kind='face'):
    paste(fr, app_tile(kind, 130, col), 110, 100)
    t = rich(((name, WHITE),), 'lucky', 78, extrude=8, extrude_col=OUT)
    fr.alpha_composite(t, (200, 100 - t.height // 2 - 4))
    pl = panel(250, 74, top=(44, 250, 62), bot=GREEN_D, r=37, lip=8)
    x = 200 + t.width + 30
    paste(fr, pl, x + 125, 100)
    paste(fr, txt(f'ÉTAPE {n}/{total}', WHITE, 'lucky', 40), x + 125, 96)
    # barre segmentée
    d = ImageDraw.Draw(fr)
    x0, y0, sw = 200, 160, 44
    for i in range(total):
        c = (44, 250, 62) if i < n else (255, 255, 255)
        d.rounded_rectangle((x0 + i * (sw + 8), y0, x0 + i * (sw + 8) + sw, y0 + 16), 8, fill=c, outline=OUT, width=3)

def plate(text, size=64, col=(255, 232, 100), col2=(250, 165, 20)):
    sp = txt(text, WHITE, 'lucky', size)
    pl = panel(sp.width + 70, int(size * 1.6), top=col, bot=col2, r=24, lip=10)
    pl.alpha_composite(sp, ((pl.width - sp.width) // 2, (pl.height - 10 - sp.height) // 2))
    return pl

# ---------- sous-titre ----------
def caption(fr, words, hl=()):
    segs = []
    for i, w in enumerate(words.split()):
        segs.append((w + ' ', GOLD if i in hl else WHITE))
    t = rich(tuple(segs), 'lucky', 66, extrude=6, extrude_col=OUT)
    paste(fr, t, min(W / 2, 1440 - t.width / 2), 985)

def avatar(name, h):
    a = Image.open(f'{SCR}/{name}').convert('RGBA'); a = a.crop(a.getbbox())
    r = h / a.height
    return a.resize((int(a.width * r), h), Image.LANCZOS)

def card_frame(w, h):
    return panel(w, h, top=(255, 255, 255), bot=(236, 240, 250), r=34, lip=14, shine=False)

def source(fr, text):
    t = txt('SOURCE : ' + text, WHITE, 'fred', 30, wght=700) if False else None
    pl = Image.new('RGBA', (900, 54), (0, 0, 0, 0)); d = ImageDraw.Draw(pl)
    d.rounded_rectangle((0, 0, 899, 53), 27, fill=(14, 20, 42, 200))
    d.text((450, 27), 'SOURCE : ' + text, font=font('fred', 28, 700), anchor='mm', fill=(230, 236, 250))
    paste(fr, pl, W / 2, 880)

# ================= IMAGES =================
def f1():
    fr = bg(2.0, 'rose')
    topbar(fr, 'TOCA HELICOPTER TAXI', 1, col=(255, 196, 40), kind='helico')
    c = card_frame(980, 620); paste(fr, c, 900, 540)
    paste(fr, app_tile('helico', 300, (255, 196, 40)), 900, 530, rot=-4)
    paste(fr, plate('MARS 2011', size=54), 900, 765)
    paste(fr, rich((('LA TOUTE ', WHITE), ('PREMIÈRE', GOLD), (' APPLI', WHITE)), 'lucky', 64, extrude=6, extrude_col=OUT), 900, 315)
    paste(fr, avatar('av_3.png', 640), 1680, 760)
    caption(fr, 'Tout commence avec un simple hélicoptère.', hl=(4,))
    return fr

def f2():
    fr = bg(5.0, 'violet')
    topbar(fr, 'TOCA TV', 11, col=(130, 230, 160), kind='tv')
    w, h = 1180, 520
    c = card_frame(w, h); d = ImageDraw.Draw(c)
    d.rounded_rectangle((8, 8, w - 9, 96), 26, fill=(130, 90, 230))
    d.text((40, 52), 'ANNONCE OFFICIELLE', font=font('lucky', 46), anchor='lm', fill=WHITE, stroke_width=3, stroke_fill=OUT)
    lines = ['« Les abonnements ont été', 'plus faibles que prévu.', 'Nous avons donc décidé', "d'arrêter Toca TV. »"]
    y = 160
    for i, ln in enumerate(lines):
        f_ = font('fred', 56, 700)
        if i == 1:
            bb = d.textbbox((60, y), ln, font=f_, anchor='lm')
            d.rounded_rectangle((bb[0] - 10, bb[1] - 6, bb[2] + 10, bb[3] + 8), 10, fill=(255, 226, 60))
        d.text((60, y), ln, font=f_, anchor='lm', fill=(25, 28, 40)); y += 84
    paste(fr, c, 880, 520, rot=-1.5)
    paste(fr, stamp_img('ARRÊTÉE'), 1290, 700)
    source(fr, 'Toca Boca, message aux abonnés de Toca TV')
    paste(fr, avatar('av_6.png', 600), 1700, 780)
    caption(fr, 'Même eux avouent que ça ne marchait pas.', hl=(5, 6, 7))
    return fr

def stamp_img(text):
    t = txt(text, (255, 70, 70), 'lucky', 96)
    im = Image.new('RGBA', (t.width + 70, t.height + 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, im.width - 6, im.height - 6), 22, outline=(255, 70, 70), width=10, fill=(255, 255, 255, 170))
    im.alpha_composite(t, (35, 25))
    return im.rotate(-12, resample=Image.BICUBIC, expand=True)

def f3():
    fr = bg(8.0, 'bleu')
    topbar(fr, 'TOCA LIFE: WORLD', 14, col=(80, 170, 255), kind='monde')
    w, h = 1240, 640
    c = card_frame(w, h); d = ImageDraw.Draw(c)
    d.text((60, 70), 'REVENUS « JEUX NUMÉRIQUES » DE SPIN MASTER', font=font('lucky', 44), anchor='lm', fill=OUT)
    base_y = 560; vmax = 190
    for i, (yr, v, col) in enumerate([('2020', 98.0, (150, 160, 190)), ('2021', 174.8, (44, 220, 70))]):
        x = 300 + i * 520; hh = (v / vmax) * 400
        d.rounded_rectangle((x - 120, base_y - hh, x + 120, base_y), 26, fill=col, outline=OUT, width=6)
        d.text((x, base_y - hh - 50), f'{v:.1f} M$'.replace('.', ','), font=font('lucky', 62), anchor='mm', fill=OUT)
        d.text((x, base_y + 40), yr, font=font('lucky', 50), anchor='mm', fill=OUT)
    paste(fr, c, 860, 560)
    paste(fr, rich((('+127,6 %', WHITE),), 'lucky', 100, grad=((180, 255, 170), (30, 200, 60)), extrude=10, extrude_col=(10, 90, 30)), 1340, 470, rot=-8)
    source(fr, 'Spin Master, résultats annuels 2021 (28 février 2022)')
    paste(fr, avatar('av_0.5.png', 620), 1700, 770)
    caption(fr, 'Et tout ça grâce aux achats dans le jeu.', hl=(5, 6, 7, 8))
    return fr

def f4():
    fr = bg(11.0, 'jaune')
    topbar(fr, 'LES APPLIS TOCA LIFE', 10, col=(255, 140, 60), kind='face')
    kinds = [('face', (255, 92, 140)), ('monde', (60, 200, 255)), ('tv', (130, 230, 90)),
             ('face', (180, 120, 255)), ('helico', (255, 196, 40)), ('face', (255, 140, 60))]
    for i, (k, col) in enumerate(kinds):
        x = 470 + (i % 3) * 380; y = 420 + (i // 3) * 360
        paste(fr, app_tile(k, 280, col), x, y, rot=(-5 + i * 3))
        paste(fr, stamp_img('RETIRÉE'), x + 20, y + 30, scale=0.55)
    paste(fr, plate('1ER JANVIER 2024', size=58), 850, 245)
    paste(fr, avatar('av_3.png', 640), 1680, 760)
    caption(fr, 'Elles disparaissent des stores.', hl=(3, 4))
    return fr

if __name__ == '__main__':
    outs = []
    for i, f in enumerate([f1, f2, f3, f4], 1):
        p = f'{DEST}/apercu_{i}.jpg'; f().convert('RGB').save(p, quality=92); outs.append(p); print(p)
    sheet = Image.new('RGB', (1920, 1080))
    for i, p in enumerate(outs):
        sheet.paste(Image.open(p).resize((960, 540)), ((i % 2) * 960, (i // 2) * 540))
    sheet.save(f'{DEST}/APERCU_STYLE_TOCA.jpg', quality=92)
