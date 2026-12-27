# miniatures_v3.py — 3 miniatures 1280×720 pour le test A/B/C de YouTube (« Tester et comparer »)
# Une idée différente par miniature : A = le calcul (10 $ → 2 $), B = la foule (21,6 M), C = le mystère (les 8 $).
import os
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from miniatures_v2 import *          # avatar(), base(), vignette(), save(), kit

IA = f'{SCR}/ia_frames'


def ia(name, i, blur=0, dark=1.0, sat=1.0):
    fl = sorted(f for f in os.listdir(f'{IA}/{name}') if f.endswith('.jpg'))
    im = Image.open(f'{IA}/{name}/{fl[min(i, len(fl) - 1)]}').convert('RGB').resize((W, H), Image.LANCZOS)
    if sat != 1.0: im = ImageEnhance.Color(im).enhance(sat)
    if dark != 1.0: im = ImageEnhance.Brightness(im).enhance(dark)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    return im.convert('RGBA')


def shade_top(fr, h=560, k=0.55):
    """assombrit le haut de l'image pour que le texte se lise en tout petit"""
    g = Image.new('L', (1, h))
    for y in range(h): g.putpixel((0, y), int(255 * k * (1 - y / h) ** 1.4))
    g = g.resize((W, h))
    dk = Image.new('RGBA', (W, h), (10, 8, 30, 255)); dk.putalpha(g)
    fr.alpha_composite(dk, (0, 0))


def glow(fr, cx, cy, r, col, a=170):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (a,))
    fr.alpha_composite(lay.filter(ImageFilter.GaussianBlur(r * 0.45)))


def mA():
    """A — LE CALCUL : tu dépenses 10 $, le créateur touche 2 $"""
    fr = base('day', 3.0)
    vignette(fr, 0.35)
    paste(fr, bill(640, ''), 420, 330, rot=-7)
    paste(fr, rich((('10 $', WHITE),), 'lucky', 230, grad=GREENG, extrude=16, extrude_col=(0, 90, 30)), 420, 320, rot=-7)
    for x, y, sz, r in [(760, 140, 110, -20), (880, 250, 85, 15), (690, 70, 70, -8)]:   # des Robux qui partent ailleurs
        paste(fr, coin(sz), x, y, rot=r, alpha=0.95)
    glow(fr, 1020, 760, 330, (255, 40, 40), 150)
    paste(fr, arrow(320, 180, WHITE), 600, 680, rot=-38)
    paste(fr, rich((('2 $', WHITE),), 'lucky', 460, grad=REDG, extrude=22, extrude_col=(110, 0, 0)), 1010, 720, rot=-5)
    paste(fr, avatar('av_0.5.png', 1040), 1700, 600)
    save(fr, 'MINIATURE_A_le_calcul.jpg')


def mB():
    """B — LA FOULE : le jardin rempli d'avatars en cubes"""
    fr = ia('A1_jardin_v2', 190, sat=1.08)
    shade_top(fr, 620, 0.6)
    vignette(fr, 0.25)
    paste(fr, rich((('21,6 M', WHITE),), 'lucky', 330, grad=GOLDG, extrude=20, extrude_col=(150, 80, 0)), 700, 240, rot=-3)
    paste(fr, rich((('JOUEURS EN MÊME TEMPS', WHITE),), 'lucky', 88, extrude=10, extrude_col=OUT), 700, 440, rot=-3)
    paste(fr, avatar('av_3.png', 1040), 1690, 600)
    save(fr, 'MINIATURE_B_la_foule.jpg')


def mC():
    """C — LE MYSTÈRE : un coffre qui déborde d'or, qui garde les 8 $ ?"""
    fr = ia('A2_coffre', 190, blur=3, dark=0.72)
    vignette(fr, 0.45)
    glow(fr, 720, 470, 420, (20, 10, 40), 150)
    paste(fr, rich((('QUI GARDE', WHITE),), 'lucky', 210, extrude=16, extrude_col=OUT), 720, 300, rot=-3)
    paste(fr, rich((('LES ', WHITE), ('8 $', (255, 70, 70)), (' ?', WHITE)), 'lucky', 300, extrude=20, extrude_col=OUT), 720, 560, rot=-3)
    paste(fr, avatar('av_6.png', 1040), 1690, 600)
    save(fr, 'MINIATURE_C_qui_garde_les_8.jpg')


if __name__ == '__main__':
    mA(); mB(); mC()
