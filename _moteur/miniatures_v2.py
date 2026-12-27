# miniatures_v2.py — 3 miniatures 1280×720 dans le style « 100 % Roblox » de la vidéo
import os, math, random
os.environ.setdefault('TIMING', '/tmp/claude-0/s/493166595728/scratchpad/prev/timing_real.json')
from PIL import Image, ImageDraw, ImageFilter
from kit import *
import preview as PV

SCR = '/tmp/claude-0/s/493166595728/scratchpad'
DEST = '/home/user/rooblox/MINIATURES'

def avatar(name, h):
    a = Image.open(f'{SCR}/{name}').convert('RGBA')
    a = a.crop(a.getbbox())
    r = h / a.height
    a = a.resize((int(a.width * r), h), Image.LANCZOS)
    # contour blanc épais (lisibilité en petit)
    al = a.getchannel('A').filter(ImageFilter.MaxFilter(15))
    out = Image.new('RGBA', a.size, (255, 255, 255, 0)); out.putalpha(al)
    wh = Image.new('RGBA', a.size, (255, 255, 255, 255)); wh.putalpha(al)
    wh.alpha_composite(a)
    return wh

def base(mode='day', t=3.0):
    fr = bg_frame(t, mode).convert('RGBA')
    return fr

def vignette(fr, k=0.35):
    lay = Image.new('L', (W, H), 0); d = ImageDraw.Draw(lay)
    d.ellipse((-400, -300, W + 400, H + 300), fill=255)
    lay = lay.filter(ImageFilter.GaussianBlur(160))
    dk = Image.new('RGBA', (W, H), (0, 0, 0, 255)); dk.putalpha(lay.point(lambda v: int((255 - v) * k)))
    fr.alpha_composite(dk)

def big_txt(text, cols, size, extrude=14, ex_col=OUT):
    return rich(tuple(zip(text, cols)) if isinstance(text, tuple) else ((text, cols),), 'lucky', size, extrude=extrude, extrude_col=ex_col)

def save(fr, name):
    fr.convert('RGB').resize((1280, 720), Image.LANCZOS).save(f'{DEST}/{name}', quality=94)
    print('ok', name)

def m1():
    fr = base('day')
    vignette(fr, 0.3)
    paste(fr, bill(620, '10 $'), 470, 560, rot=8)
    paste(fr, arrow(260, 150, WHITE), 860, 560, rot=-8)
    for i, (x, y) in enumerate([(1080, 760), (1180, 720), (1130, 640)]):
        paste(fr, coin(170), x, y, rot=10 * i)
    paste(fr, rich((('2 $', WHITE),), 'lucky', 300, grad=REDG, extrude=16, extrude_col=(120, 0, 0)), 1130, 480, rot=-6)
    paste(fr, avatar('av_0.5.png', 980), 1640, 640)
    paste(fr, rich((('OÙ VA ', WHITE), ("L'ARGENT ?", GOLD)), 'lucky', 150, extrude=14, extrude_col=OUT), 760, 140, rot=-2)
    save(fr, 'MINIATURE_1_ou_va_largent_v2.jpg')

def m2():
    fr = base('day', 9.0)
    vignette(fr, 0.3)
    paste(fr, PV.garden(), 560, 650, scale=1.05)
    rnd = random.Random(4)
    for i in range(90):
        x = rnd.uniform(80, 1180); y = rnd.uniform(860, 1060)
        paste(fr, PV.mini_avatar(i % 6), x, y, scale=rnd.uniform(0.9, 1.3))
    paste(fr, rich((('21,6 M', WHITE),), 'lucky', 270, grad=GOLDG, extrude=16, extrude_col=(150, 80, 0)), 640, 230, rot=-3)
    paste(fr, rich((('JOUEURS EN MÊME TEMPS', WHITE),), 'lucky', 70, extrude=8, extrude_col=OUT), 640, 400, rot=-3)
    pl = panel(560, 110, top=(255, 90, 90), bot=(200, 40, 50), r=30, lip=10)
    paste(fr, pl, 640, 520, rot=-3)
    paste(fr, txt('UN JEU DE CAROTTES', WHITE, 'lucky', 58), 640, 512, rot=-3)
    paste(fr, avatar('av_3.png', 980), 1620, 640)
    save(fr, 'MINIATURE_2_21-6M_v2.jpg')

def m3():
    fr = base('night', 5.0)
    vignette(fr, 0.35)
    c = coin(520)
    # pièce qui fond : gouttes dorées qui coulent
    drip = Image.new('RGBA', (520, 900), (0, 0, 0, 0)); d = ImageDraw.Draw(drip)
    rnd = random.Random(2)
    for i in range(7):
        x = 90 + i * 57; L = rnd.uniform(160, 420); w = rnd.uniform(34, 52)
        d.rounded_rectangle((x - w / 2, 300, x + w / 2, 300 + L), int(w / 2), fill=(250, 190, 30), outline=OUT, width=7)
    paste(fr, drip, 560, 720)
    paste(fr, c, 560, 420, rot=-6)
    d2 = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(d2)
    dd.ellipse((260, 960, 860, 1060), fill=(250, 190, 30, 255), outline=OUT, width=7)
    fr.alpha_composite(d2)
    paste(fr, rich((('10 $', WHITE),), 'lucky', 210, grad=GREENG, extrude=14, extrude_col=(0, 90, 30)), 1110, 230, rot=-4)
    paste(fr, arrow(220, 130, WHITE), 1110, 470, rot=-90)
    paste(fr, rich((('2 $', WHITE),), 'lucky', 300, grad=REDG, extrude=16, extrude_col=(120, 0, 0)), 1110, 730, rot=-4)
    paste(fr, avatar('av_6.png', 980), 1660, 640)
    save(fr, 'MINIATURE_3_robux_qui_fond_v2.jpg')

if __name__ == '__main__':
    m1(); m2(); m3()
