# toca_cartoon.py — style « dessin animé plat » (décors illustrés + personnages dessinés + cartes chiffres)
# Tout est dessiné ici en formes vectorielles PIL, rendu ×2 puis réduit (anticrénelage).
import os, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, S = 1920, 1080, 2
HERE = os.path.dirname(os.path.abspath(__file__))
DEST = '/home/user/rooblox/TOCA_BOCA/APERCUS'
os.makedirs(DEST, exist_ok=True)
INK = (28, 18, 48)
WHITE = (255, 255, 255)
YEL = (255, 214, 40)
RED = (235, 50, 70)
GREEN = (40, 200, 110)
PINK = (255, 60, 170)

def F(name, size):
    files = {'lucky': 'LuckiestGuy.ttf', 'fred': 'Fredoka.ttf', 'mont': 'Montserrat.ttf'}
    f = ImageFont.truetype(os.path.join(HERE, 'fonts', files[name]), int(size * S))
    if name in ('fred', 'mont'):
        try: f.set_variation_by_axes([800] if name == 'mont' else [700, 100])
        except Exception: pass
    return f

def canvas(): return Image.new('RGBA', (W * S, H * S), (0, 0, 0, 255))
def s(*v): return [x * S for x in v]

def text(d, xy, t, size, fill=WHITE, font='lucky', anchor='mm', stroke=0, sfill=INK):
    d.text(s(*xy), t, font=F(font, size), fill=fill, anchor=anchor, stroke_width=stroke * S, stroke_fill=sfill)

def rr(d, box, r, fill, outline=INK, w=5):
    d.rounded_rectangle(s(*box), r * S, fill=fill, outline=outline, width=w * S if outline else 0)

# ---------- personnages ----------
def person(d, x, y, k=1.0, skin=(255, 205, 160), shirt=(60, 140, 255), pants=(50, 60, 110), hair=(60, 35, 20),
           mood='smile', host=False, cap=None, hold=None):
    """Personnage plat : (x, y) = pieds. k = échelle (1 ≈ 420 px de haut)."""
    def P(px, py): return (x + px * k, y + py * k)
    def box(a, b, c, e): return (*P(a, b), *P(c, e))
    w = int(5 * k) + 2
    # jambes
    for dx in (-38, 12):
        rr(d, box(dx, -150, dx + 30, -10), 12 * k, pants, w=w)
        rr(d, box(dx - 10, -22, dx + 38, 4), 10 * k, (40, 40, 50), w=w)
    # corps
    top = shirt
    rr(d, box(-70, -300, 70, -130), 46 * k, top, w=w)
    if host:  # capuche + cordons
        d.line(s(*P(-14, -290), *P(-18, -230)), fill=WHITE, width=int(5 * k * S))
        d.line(s(*P(14, -290), *P(18, -230)), fill=WHITE, width=int(5 * k * S))
        rr(d, box(-30, -200, 30, -165), 12 * k, shade(top, 1.4), w=0, outline=None)
    # bras
    if hold:
        rr(d, box(-92, -285, -54, -170), 18 * k, top, w=w)
        rr(d, box(54, -285, 92, -170), 18 * k, top, w=w)
        hold(d, *P(0, -175), k)
        for dx in (-84, 64):
            d.ellipse(s(*box(dx, -195, dx + 26, -169)), fill=skin, outline=INK, width=w * S)
    else:
        rr(d, box(-100, -290, -62, -150), 18 * k, top, w=w)
        rr(d, box(62, -290, 100, -150), 18 * k, top, w=w)
        for dx in (-98, 66):
            d.ellipse(s(*box(dx, -165, dx + 30, -135)), fill=skin, outline=INK, width=w * S)
    # tête (grosse, style dessin animé)
    d.ellipse(s(*box(-100, -545, 100, -300)), fill=skin, outline=INK, width=w * S)
    d.ellipse(s(*box(-104, -440, -84, -400)), fill=skin, outline=INK, width=int(4 * k * S))
    d.ellipse(s(*box(84, -440, 104, -400)), fill=skin, outline=INK, width=int(4 * k * S))
    # cheveux
    if host:
        pts = [P(-100, -440), P(-112, -500), P(-80, -560), P(-40, -548), P(-14, -595), P(22, -556), P(60, -588), P(80, -540), P(112, -500), P(100, -440), P(70, -488), P(-70, -488)]
        d.polygon([(a_ * S, b_ * S) for a_, b_ in pts], fill=(25, 20, 35), outline=INK, width=w * S)
        d.polygon([(a_ * S, b_ * S) for a_, b_ in [P(22, -556), P(60, -588), P(48, -500), P(20, -505)]], fill=PINK)
    elif cap:
        d.chord(s(*box(-104, -575, 104, -410)), 180, 360, fill=cap, outline=INK, width=w * S)
        rr(d, box(-10, -500, 135, -478), 10 * k, cap, w=w)
    else:
        d.chord(s(*box(-106, -565, 106, -420)), 180, 360, fill=hair, outline=INK, width=w * S)
        d.polygon([(a_ * S, b_ * S) for a_, b_ in [P(-60, -500), P(-10, -530), P(30, -470), P(-40, -470)]], fill=hair)
    # yeux (gros, avec reflet)
    for dx in (-40, 40):
        d.ellipse(s(*box(dx - 27, -465, dx + 27, -400)), fill=WHITE, outline=INK, width=int(4 * k * S))
        d.ellipse(s(*box(dx - 12, -446, dx + 14, -418)), fill=INK)
        d.ellipse(s(*box(dx - 4, -442, dx + 5, -433)), fill=WHITE)
    if not host:
        for dx in (-62, 62):
            d.ellipse(s(*box(dx - 16, -392, dx + 16, -376)), fill=(255, 150, 150))
    if host:  # masque noir + LED roses
        d.chord(s(*box(-96, -420, 96, -302)), 0, 180, fill=(20, 18, 28), outline=INK, width=w * S)
        rr(d, box(-96, -395, 96, -360), 10 * k, (20, 18, 28), w=0, outline=None)
        for dx in (-46, 46):
            d.line(s(*P(dx - 20, -352), *P(dx + 20, -342)), fill=PINK, width=int(6 * k * S))
        d.line(s(*P(-70, -482), *P(-18, -470)), fill=INK, width=int(8 * k * S))
        d.line(s(*P(18, -470), *P(70, -482)), fill=INK, width=int(8 * k * S))
    elif mood == 'smile':
        d.chord(s(*box(-34, -390, 34, -335)), 0, 180, fill=(120, 30, 40), outline=INK, width=int(4 * k * S))
    elif mood == 'sad':
        d.arc(s(*box(-28, -370, 28, -335)), 200, 340, fill=INK, width=int(6 * k * S))
        d.line(s(*P(-66, -482), *P(-20, -472)), fill=INK, width=int(6 * k * S))
        d.line(s(*P(20, -472), *P(66, -482)), fill=INK, width=int(6 * k * S))
    elif mood == 'wow':
        d.ellipse(s(*box(-16, -378, 16, -340)), fill=(120, 30, 40), outline=INK, width=int(4 * k * S))

def shade(c, f): return tuple(max(0, min(255, int(v * f))) for v in c[:3])

def tablet(col=(80, 210, 255)):
    def h(d, x, y, k):
        rr(d, (x - 70 * k, y - 60 * k, x + 70 * k, y + 30 * k), 14 * k, (40, 40, 60), w=int(5 * k) + 2)
        rr(d, (x - 58 * k, y - 50 * k, x + 58 * k, y + 20 * k), 8 * k, col, w=0, outline=None)
    return h

# ---------- décors ----------
def bg_studio(im):
    d = ImageDraw.Draw(im)
    for i in range(H):
        t = i / H
        d.line(s(0, i, W, i), fill=(int(48 + 22 * t), int(20 + 8 * t), int(110 - 30 * t)))
    glow = Image.new('RGBA', im.size, (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    g.ellipse(s(W * 0.2, -200, W * 0.8, H * 0.9), fill=(150, 80, 255, 90))
    glow = glow.filter(ImageFilter.GaussianBlur(160 * S)); im.alpha_composite(glow)
    d = ImageDraw.Draw(im)
    rnd = random.Random(7)
    for _ in range(40):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, H * 0.8), rnd.uniform(2, 6)
        d.ellipse(s(x - r, y - r, x + r, y + r), fill=(190, 150, 255))
    beams = Image.new('RGBA', im.size, (0, 0, 0, 0)); bd = ImageDraw.Draw(beams)
    for x0 in (300, 1620):
        bd.polygon(s(x0 - 40, -10, x0 + 40, -10, x0 + 260, H, x0 - 260, H), fill=(170, 120, 255, 45))
    im.alpha_composite(beams.filter(ImageFilter.GaussianBlur(12 * S))); d = ImageDraw.Draw(im)
    cx, cy = W / 2, H * 0.62
    d.ellipse(s(cx - 520, cy + 200, cx + 520, cy + 330), fill=(40, 18, 85))
    d.ellipse(s(cx - 480, cy + 215, cx + 480, cy + 315), outline=YEL, width=6 * S)

def bolt(d, x, y, k=1.0):
    pts = [(0, -90), (-40, 10), (-5, 10), (-25, 90), (40, -15), (5, -15), (25, -90)]
    d.polygon([((x + a * k) * S, (y + b * k) * S) for a, b in pts], fill=YEL, outline=INK, width=5 * S)

def bg_bedroom(im):
    d = ImageDraw.Draw(im)
    d.rectangle(s(0, 0, W, 760), fill=(70, 190, 190))
    for x in range(0, W, 120): d.line(s(x, 0, x, 760), fill=(62, 178, 178), width=10 * S)
    d.rectangle(s(0, 760, W, H), fill=(196, 140, 90))
    for y in range(780, H, 46): d.line(s(0, y, W, y), fill=(178, 124, 78), width=4 * S)
    rr(d, (1180, 140, 1560, 460), 16, (190, 235, 255), w=8)          # fenêtre
    d.line(s(1370, 140, 1370, 460), fill=INK, width=8 * S); d.line(s(1180, 300, 1560, 300), fill=INK, width=8 * S)
    d.ellipse(s(1430, 180, 1500, 250), fill=YEL)
    rr(d, (120, 560, 700, 820), 40, (255, 150, 190), w=8)            # lit
    rr(d, (140, 520, 360, 600), 30, WHITE, w=6)
    rr(d, (260, 160, 480, 400), 10, (255, 230, 120), w=6)            # poster
    text(d, (370, 280), 'TOCA', 54, fill=RED, stroke=3)

def bg_restaurant(im):
    d = ImageDraw.Draw(im)
    d.rectangle(s(0, 0, W, 720), fill=(170, 60, 50))
    for row, y in enumerate(range(0, 720, 60)):
        o = 0 if row % 2 else 70
        for x in range(-140 + o, W, 140): d.rectangle(s(x + 4, y + 4, x + 136, y + 56), fill=(190, 72, 58))
    for i, x in enumerate(range(0, W, 120)):
        for j, y in enumerate(range(720, H, 60)):
            d.rectangle(s(x, y, x + 120, y + 60), fill=(245, 240, 230) if (i + j) % 2 else (40, 30, 40))
    for x in (1300, 1500, 1700):                                     # lampes
        d.line(s(x, 0, x, 120), fill=INK, width=4 * S)
        d.chord(s(x - 50, 100, x + 50, 180), 180, 360, fill=YEL, outline=INK, width=4 * S)

def bg_split(im, left=(30, 170, 100), right=(220, 50, 60)):
    d = ImageDraw.Draw(im)
    d.polygon(s(0, 0, 1020, 0, 900, H, 0, H), fill=left)
    d.polygon(s(1020, 0, W, 0, W, H, 900, H), fill=right)
    d.ellipse(s(890, 470, 1030, 610), fill=YEL, outline=INK, width=6 * S)
    text(d, (960, 542), 'VS', 54, fill=INK)

# ---------- interface ----------
def counter(d, label, n, total=12, col=(255, 214, 40)):
    t = F('lucky', 34)
    w = d.textlength(label, font=t) / S
    rr(d, (30, 24, 70 + w, 84), 30, (20, 14, 40), w=0, outline=None)
    text(d, (50, 54), label, 34, fill=col, anchor='lm')
    x = 100 + w
    for i in range(total):
        cx = x + i * 40
        f = col if i == total - n else (20, 14, 40)
        d.ellipse(s(cx - 14, 40, cx + 14, 68), fill=f, outline=col, width=3 * S)

def card(d, cx, cy, w, h, head, big, sub=None, big_col=RED, rot_box=False):
    rr(d, (cx - w / 2 + 8, cy - h / 2 + 10, cx + w / 2 + 8, cy + h / 2 + 10), 26, (0, 0, 0, 0), outline=None)
    rr(d, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 26, WHITE, w=6)
    text(d, (cx, cy - h / 2 + 50), head, 30, fill=INK, font='mont')
    rr(d, (cx - w / 2 + 40, cy - 40, cx + w / 2 - 40, cy + 70), 20, big_col, w=5)
    text(d, (cx, cy + 15), big, 74, fill=WHITE, stroke=4)
    if sub: text(d, (cx, cy + h / 2 - 40), sub, 24, fill=(90, 90, 110), font='mont')

def caption(d, words, hl=()):
    f = F('lucky', 46)
    parts = words.split()
    widths = [d.textlength(p + ' ', font=f) / S for p in parts]
    x = W / 2 - sum(widths) / 2
    for i, p in enumerate(parts):
        text(d, (x, 1010), p, 46, fill=YEL if i in hl else WHITE, anchor='lm', stroke=5)
        x += widths[i]

def done(im, name):
    out = im.resize((W, H), Image.LANCZOS).convert('RGB')
    p = f'{DEST}/{name}'; out.save(p, quality=92); return p

# ================= IMAGES =================
def c1():
    im = canvas(); bg_studio(im); d = ImageDraw.Draw(im)
    bolt(d, 260, 230, 1.3); bolt(d, 1660, 260, 1.1)
    text(d, (760, 250), '50 APPLIS', 120, fill=WHITE, stroke=8)
    text(d, (760, 380), 'PRESQUE TOUTES', 84, fill=YEL, stroke=7)
    text(d, (760, 480), 'SUPPRIMÉES', 84, fill=YEL, stroke=7)
    rr(d, (520, 560, 1000, 630), 30, RED, w=5); text(d, (760, 596), "L'ARGENT DERRIÈRE", 38, fill=WHITE)
    person(d, 1370, 930, 1.1, shirt=(30, 28, 40), pants=(30, 30, 45), host=True)
    caption(d, 'Toca Boca a fait plus de 50 applis.', hl=(4, 5))
    return done(im, 'cartoon_1_intro.jpg')

def c2():
    im = canvas(); bg_bedroom(im); d = ImageDraw.Draw(im)
    counter(d, 'N°12  HELICOPTER TAXI', 12)
    person(d, 560, 930, 0.95, shirt=(255, 140, 40), hair=(90, 50, 20), mood='wow', hold=tablet())
    card(d, 1360, 640, 560, 330, 'MARS 2011', '1,99 $', 'la toute première appli')
    caption(d, 'Ton téléphone devenait un hélicoptère.', hl=(3, 4))
    return done(im, 'cartoon_2_helico.jpg')

def c3():
    im = canvas(); bg_restaurant(im); d = ImageDraw.Draw(im)
    counter(d, 'N°10  TOCA KITCHEN', 10)
    rr(d, (300, 700, 1000, 760), 20, (120, 80, 50), w=6)                       # table
    rr(d, (620, 760, 680, 960), 10, (100, 66, 40), w=6)
    person(d, 470, 930, 0.85, shirt=(60, 140, 255), cap=(240, 70, 70), mood='smile')
    rr(d, (700, 560, 900, 700), 18, (40, 40, 60), w=6); rr(d, (716, 574, 884, 686), 10, (120, 230, 140), w=0, outline=None)
    text(d, (800, 630), 'JOUE !', 40, fill=WHITE, stroke=3)
    card(d, 1420, 420, 600, 330, 'TABLETTES DE RESTAURANT', '4 500', 'restaurants aux États-Unis', big_col=GREEN)
    caption(d, 'Tu jouais avec ta bouffe en attendant ta bouffe.', hl=(2, 3, 4))
    return done(im, 'cartoon_3_kitchen.jpg')

def c4():
    im = canvas(); bg_split(im); d = ImageDraw.Draw(im)
    text(d, (450, 150), 'LA PROMESSE', 80, fill=WHITE, stroke=6)
    text(d, (1470, 150), 'LA RÉALITÉ', 80, fill=WHITE, stroke=6)
    rr(d, (200, 260, 720, 420), 24, WHITE, w=6)
    text(d, (460, 312), 'TOCA TV', 50, fill=INK); text(d, (460, 376), '4,99 $ par mois', 36, fill=(30, 140, 80), font='mont')
    rr(d, (1200, 260, 1740, 420), 24, WHITE, w=6)
    text(d, (1470, 312), 'ARRÊTÉE', 50, fill=RED); text(d, (1470, 376), 'environ 6 mois après', 36, fill=(160, 30, 40), font='mont')
    person(d, 450, 960, 0.9, shirt=(255, 214, 40), hair=(40, 30, 20), mood='smile', hold=tablet((255, 120, 120)))
    person(d, 1470, 960, 0.9, shirt=(120, 120, 140), hair=(40, 30, 20), mood='sad')
    caption(d, 'Pas assez d’abonnés. Rideau.', hl=(0, 1, 2, 3))
    return done(im, 'cartoon_4_promesse.jpg')

if __name__ == '__main__':
    ps = [c1(), c2(), c3(), c4()]
    sheet = Image.new('RGB', (1920, 1080))
    for i, p in enumerate(ps):
        sheet.paste(Image.open(p).resize((960, 540)), ((i % 2) * 960, (i // 2) * 540))
    sheet.save(f'{DEST}/APERCU_STYLE_CARTOON.jpg', quality=92); print('ok')
