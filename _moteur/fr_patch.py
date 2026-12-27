"""Remplace les textes anglais incrustés dans les plans de jeu par du français.

Les plans sont déjà passés en miroir + zoom (LOOK dans seg_plateforme.py) : chaque zone est notée
dans l'image d'origine (960×540, image du milieu du plan) puis convertie dans l'image miroir.
Règle : pseudos de joueurs et noms de jeux restent tels quels ; tous les mots d'interface passent en français.
"""
import os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter
from rbx import font

Z = 1.08
OX, OY = 960 * (1 - 1 / Z) / 2, 540 * (1 - 1 / Z) / 2
W_, H_ = 960, 540


def mbox(b, pad=3):
    x0, y0, x1, y1 = b
    return ((W_ - x1 - OX) * Z - pad, (y0 - OY) * Z - pad, (W_ - x0 - OX) * Z + pad, (y1 - OY) * Z + pad)


WH = (255, 255, 255)
DK = (25, 25, 30)
GOLD = (245, 205, 70)
SIGN = [0.62, 0.7, 0.78, 0.86, 0.94, 1.0, 1.08, 1.17, 1.27, 1.38, 1.5]   # panneaux dans le décor

# zone d'origine, texte français, mode ('fill' = aplat de la couleur du fond, 'blur' = flou + texte),
# couleur du texte, contour (ou None), options : track = suivi image par image, ref = image de référence
P = {
    'boutique': [
        ((322, 17, 494, 55), 'VAGUE : 12', 'fill', WH, None, {}),
        ((496, 15, 638, 33), 'Ennemis restants : 50', 'fill', (255, 80, 80), None, {}),
        ((496, 34, 638, 53), 'Vagues avant le boss : 8', 'fill', (225, 255, 225), None, {}),
        ((385, 58, 576, 85), 'Temps restant : 173', 'fill', WH, None, {}),
        ((224, 112, 320, 151), 'ARGENT', 'fill', WH, None, {}),
        ((440, 118, 632, 158), "ACHAT D'ARGENT", 'fill', WH, None, {}),
        ((413, 190, 501, 217), 'Argent', 'fill', (15, 15, 15), None, {}),
        ((565, 190, 653, 217), 'Pass', 'fill', (15, 15, 15), None, {}),
        ((344, 229, 459, 251), '+1 000 argent', 'fill', (70, 170, 70), None, {}),
        ((469, 229, 587, 266), '+3 000 argent\n(500 OFFERTS)', 'fill', (70, 170, 70), None, {}),
        ((596, 229, 712, 266), '+7 500 argent\n(2 500 OFFERTS)', 'fill', (70, 170, 70), None, {}),
        ((344, 360, 459, 397), '+17 500 argent\n(7 500 OFFERTS)', 'fill', (70, 170, 70), None, {}),
        ((469, 360, 587, 397), '+50 000 argent\n(25 000 OFFERTS)', 'fill', (70, 170, 70), None, {}),
        ((376, 335, 427, 353), 'Voir', 'fill', (165, 165, 165), None, {}),
        ((501, 335, 552, 353), 'Voir', 'fill', (165, 165, 165), None, {}),
        ((626, 335, 677, 353), 'Voir', 'fill', (165, 165, 165), None, {}),
        ((206, 229, 302, 255), 'Boutique', 'fill', WH, None, {}),
        ((206, 288, 306, 315), 'Inventaire', 'fill', WH, None, {}),
        ((206, 406, 306, 433), 'Boutique ROBUX', 'fill', (255, 230, 120), None, {}),
        ((2, 492, 114, 519), 'Niveau 100', 'fill', WH, None, {}),
        ((2, 520, 152, 539), '3 / 1000 XP (3 %)', 'fill', WH, None, {}),
    ],
    'tour': [
        ((322, 17, 494, 55), 'VAGUE : 10', 'fill', WH, None, {}),
        ((496, 15, 638, 33), 'Ennemis restants : 20', 'fill', (255, 80, 80), None, {}),
        ((496, 34, 638, 53), 'Vagues avant le boss : 0', 'fill', (225, 255, 225), None, {}),
        ((385, 58, 576, 85), 'Temps restant : 148', 'fill', WH, None, {}),
        ((2, 492, 114, 519), 'Niveau 98', 'fill', WH, None, {}),
        ((2, 520, 182, 539), '373 / 1000 XP (37 %)', 'fill', WH, None, {}),
    ],
    'course': [
        ((63, 55, 182, 79), 'ENTRAÎNEMENT', 'blur', (245, 215, 140), (70, 45, 10), {'track': True, 'scales': SIGN}),
        ((898, 182, 962, 198), 'BOUTIQUE', 'fill', WH, None, {}),
        ((898, 235, 962, 251), 'ANIMAUX', 'fill', WH, None, {}),
        ((898, 339, 962, 356), 'MUSIQUE', 'fill', WH, None, {}),
        ((898, 391, 962, 407), 'TÉLÉPORT', 'fill', WH, None, {}),
        ((419, 436, 496, 450), 'LÂCHER', 'fill', (200, 200, 200), None, {}),
        ((419, 468, 496, 507), 'Médecine-\nball x3', 'fill', WH, None, {}),
        ((390, 199, 526, 227), 'Noob faible', 'blur', (240, 200, 60), (90, 60, 0), {'track': True}),
    ],
    'arene': [
        ((24, 220, 72, 238), 'BOUTIQUE', 'fill', WH, None, {}),
        ((24, 289, 67, 304), 'OBJETS', 'fill', WH, None, {}),
    ],
    'roue': [
        ((398, 20, 562, 47), 'la manche commence dans', 'blur', (235, 40, 40), (60, 0, 0), {}),
        ((438, 436, 562, 468), 'alextubbaa est\nen ligne !', 'fill', WH, None, {}),
        ((448, 470, 560, 495), 'Inviter', 'fill', WH, None, {}),
        ((190, 126, 258, 177), 'Roue de\nla chance', 'blur', (255, 232, 175), (90, 50, 20), {'track': True, 'scales': SIGN, 'thr': 0.5}),
        ((546, 168, 602, 196), 'Boutique', 'blur', (110, 235, 70), (20, 70, 10), {'track': True, 'scales': SIGN, 'thr': 0.5}),
        ((449, 217, 509, 236), 'NIV 22', 'blur', WH, DK, {'track': True}),
        ((193, 127, 341, 160), 'Saison 4', 'blur', (255, 225, 200), (120, 50, 30), {'track': True, 'ref': 0, 'scales': SIGN, 'thr': 0.5}),
    ],
    'neon': [
        ((7, 404, 99, 478), 'Pack de départ\n150 jetons\nOffre unique\n+50 % offert\nR$29\nNon merci', 'fill', (20, 20, 20), None, {}),
        ((5, 486, 99, 536), 'Boutique', 'fill', (70, 155, 245), WH, {}),
        ((854, 480, 952, 498), '[Bientôt] Code cadeau', 'fill', (70, 150, 240), None, {}),
        ((854, 501, 944, 517), 'Musique : non', 'fill', (70, 150, 240), None, {}),
        ((854, 518, 906, 534), 'Inviter', 'fill', (70, 150, 240), None, {}),
    ],
    'obby': [
        ((432, 5, 526, 31), 'XP : 26', 'blur', (240, 165, 45), (70, 40, 0), {}),
        ((406, 496, 552, 530), 'NIVEAU : 0', 'blur', WH, (60, 60, 60), {}),
    ],
    'chambre': [
        ((370, 81, 594, 111), 'Ton revenu est de : 42/s  +1', 'fill', WH, None, {}),
        ((19, 204, 53, 220), 'boutique', 'fill', WH, None, {}),
        ((17, 285, 55, 300), 'profil', 'fill', WH, None, {}),
    ],
    'village': [
        ((438, 4, 527, 33), 'Vague 5', 'blur', (255, 205, 60), (90, 60, 0), {}),
    ],
}


# Textes déjà lus à l'envers dans l'image miroir (chiffres, pseudos, logos) : on les remet à l'endroit.
# Zones notées directement dans l'image miroir (option mir).
M = dict(mir=True)
MT = dict(mir=True, track=True)
EXTRA = {
    'boutique': [
        ((688, 152, 768, 178), '41 842 $', 'fill', (255, 215, 80), None, M),
        ((248, 318, 340, 340), '350 ROBUX', 'fill', (60, 160, 60), None, M),
        ((383, 318, 472, 340), '200 ROBUX', 'fill', (60, 160, 60), None, M),
        ((523, 318, 607, 340), '75 ROBUX', 'fill', (60, 160, 60), None, M),
        ((376, 460, 494, 482), '1 700 ROBUX', 'fill', (60, 160, 60), None, M),
        ((516, 460, 610, 482), '750 ROBUX', 'fill', (60, 160, 60), None, M),
        ((898, 116, 960, 140), 'Version 2.04', 'fill', WH, None, M),
        ((926, 148, 960, 174), '', 'blur', WH, None, M),
    ],
    'tour': [
        ((898, 116, 960, 140), 'Version 2.04', 'fill', WH, None, M),
        ((926, 148, 960, 174), '', 'blur', WH, None, M),
    ],
    'course': [
        ((383, 0, 442, 15), '927', 'blur', WH, DK, M),
        ((562, 0, 588, 15), '74', 'blur', WH, DK, M),
                ((416, 164, 594, 193), 'QuintinQuinns', 'blur', (235, 235, 240), (60, 60, 70), MT),
        ((128, 0, 272, 52), 'STRONGMAN\nSIMULATOR', 'blur', (255, 195, 45), (30, 60, 150), dict(MT, scales=SIGN, thr=0.5)),
        ((593, 13, 742, 92), 'STRONGMAN\nSIMULATOR', 'blur', (255, 195, 45), (30, 60, 150), dict(MT, scales=SIGN, thr=0.5)),
    ],
    'arene': [
        ((328, 23, 372, 67), '13', 'blur', WH, DK, M),
        ((408, 38, 442, 62), '27', 'blur', WH, DK, M),
        ((562, 43, 603, 67), '475', 'blur', WH, DK, M),
    ],
    'roue': [
        ((466, 34, 496, 56), '10', 'blur', (235, 40, 40), (60, 0, 0), M),
        ((464, 192, 508, 210), 'VIP', 'blur', (250, 220, 60), DK, MT),
        ((196, 156, 280, 180), 'DRAGON', 'blur', (255, 120, 60), (90, 20, 10), dict(MT, scales=SIGN, thr=0.5)),
    ],
    'chambre': [
        ((858, 498, 937, 527), '1,7 K $', 'fill', WH, None, M),
    ],
    'village': [
    ],
    'maison': [
        ((688, 16, 762, 42), 'Richy_YT', 'blur', (235, 235, 240), DK, MT),
        ((571, 176, 679, 202), 'BabyMiaBerry', 'blur', (235, 235, 240), DK, MT),
        ((586, 151, 674, 171), 'BabyKaiaBerry', 'blur', (200, 200, 205), DK, MT),
    ],
    'champ': [
    ],
}


def clip_box(b):
    x0, y0, x1, y1 = b
    return (max(0, x0), max(0, y0), min(W_, x1), min(H_, y1))


def visible(b):
    x0, y0, x1, y1 = clip_box(b)
    return x1 - x0 > 4 and y1 - y0 > 4


def fit_font(text, w, h, wght):
    lines = text.split('\n')
    size = h / len(lines) * 0.8
    while size > 5:
        f = font('fred', size, wght)
        if max(f.getlength(l) for l in lines) <= w * 0.94: break
        size *= 0.93
    return font('fred', size, wght), lines, size


def draw_text(im, b, text, col, stroke):
    if not text: return
    x0, y0, x1, y1 = clip_box((b[0] + 3, b[1] + 3, b[2] - 3, b[3] - 3))
    x0, y0, x1, y1 = x0 - 2, y0 - 2, x1 + 2, y1 + 2
    if x1 - x0 < 8 or y1 - y0 < 6: return
    f, lines, size = fit_font(text, x1 - x0, y1 - y0, 650)
    d = ImageDraw.Draw(im)
    lh = size * 1.08
    cy = (y0 + y1) / 2 - lh * (len(lines) - 1) / 2
    sw = max(1, int(round(size * 0.13))) if stroke else 0
    for k, l in enumerate(lines):
        d.text(((x0 + x1) / 2, cy + k * lh), l, font=f, fill=col, anchor='mm', stroke_width=sw, stroke_fill=stroke)


def fill_box(im, b, colour):
    x0, y0, x1, y1 = b
    ImageDraw.Draw(im).rounded_rectangle((x0, y0, x1, y1), radius=max(2, min(8, (y1 - y0) * 0.25)), fill=colour)


def blur_box(im, b):
    x0, y0, x1, y1 = [int(round(v)) for v in b]
    pad = 6
    X0, Y0, X1, Y1 = max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)
    if X1 - X0 < 4 or Y1 - Y0 < 4: return
    reg = im.crop((X0, Y0, X1, Y1))
    r = max(4, (y1 - y0) * 0.45)
    bl = reg.filter(ImageFilter.GaussianBlur(r)).filter(ImageFilter.GaussianBlur(r))
    mask = Image.new('L', reg.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((pad // 2, pad // 2, reg.width - pad // 2, reg.height - pad // 2), radius=6, fill=255)
    im.paste(bl, (X0, Y0), mask.filter(ImageFilter.GaussianBlur(2)))


def median_colour(im, b):
    a = np.asarray(im.crop(tuple(int(round(v)) for v in clip_box(b))).convert('RGB')).reshape(-1, 3)
    return tuple(int(v) for v in np.median(a, axis=0))


def track(grays, b, ref, scales, thr):
    """Suit la zone image par image depuis l'image de référence. {image: (x0, y0, échelle, score)}."""
    x0, y0, x1, y1 = [int(round(v)) for v in clip_box(b)]
    tpl = grays[ref][y0:y1, x0:x1]
    th, tw = tpl.shape
    step = 1.05 if len(scales) > 3 else 1.0
    pos = {ref: (x0, y0, 1.0, 1.0)}
    for rng in (range(ref + 1, len(grays)), range(ref - 1, -1, -1)):
        px, py, ps = x0, y0, 1.0
        for i in rng:
            best = None
            for sc in {ps / step, ps, ps * step}:
                if not min(scales) <= sc <= max(scales): continue
                t = cv2.resize(tpl, (max(4, int(tw * sc)), max(4, int(th * sc))))
                sx0, sy0 = max(0, int(px - 60)), max(0, int(py - 40))
                sx1, sy1 = min(W_, int(px + t.shape[1] + 60)), min(H_, int(py + t.shape[0] + 40))
                win = grays[i][sy0:sy1, sx0:sx1]
                if win.shape[0] < t.shape[0] or win.shape[1] < t.shape[1]: continue
                r = np.nan_to_num(cv2.matchTemplate(win, t, cv2.TM_CCOEFF_NORMED), nan=-1.0)
                _, mv, _, ml = cv2.minMaxLoc(r)
                if best is None or mv > best[0]: best = (mv, sx0 + ml[0], sy0 + ml[1], sc)
            if best is None: best = (-1, px, py, ps)
            if best[0] >= thr: px, py, ps = best[1], best[2], best[3]
            pos[i] = (px, py, ps, best[0])
    return pos


BILLBOARD = [1.0]


def window(conf, mid, tol=4):
    """Plus longue plage autour de l'image du milieu où tout est suivi avec certitude."""
    a, bad = 0, 0
    for i in range(mid - 1, -1, -1):
        bad = 0 if conf[i] else bad + 1
        if bad > tol: a = i + bad; break
    b, bad = len(conf) - 1, 0
    for i in range(mid + 1, len(conf)):
        bad = 0 if conf[i] else bad + 1
        if bad > tol: b = i - bad; break
    return a, b


def boxes(name):
    """Zones traitées à la main (dans l'image miroir) : la passe automatique n'y touche pas."""
    out = []
    for b0, text, mode, col, stroke, opt in P.get(name, []) + EXTRA.get(name, []):
        if opt.get('track'): continue
        b = (b0[0] - 3, b0[1] - 3, b0[2] + 3, b0[3] + 3) if opt.get('mir') else mbox(b0)
        if visible(b): out.append(clip_box(b))
    return out


def apply(od, name):
    if name not in P and name not in EXTRA: return
    files = sorted(os.listdir(od))
    ims = [Image.open(f'{od}/{f}').convert('RGB') for f in files]
    mid = len(ims) // 2
    grays = None
    conf = [True] * len(ims)
    for b0, text, mode, col, stroke, opt in P.get(name, []) + EXTRA.get(name, []):
        b = (b0[0] - 3, b0[1] - 3, b0[2] + 3, b0[3] + 3) if opt.get('mir') else mbox(b0)
        if not visible(b): continue
        ref = opt.get('ref', mid)
        if opt.get('track'):
            if grays is None: grays = [cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2GRAY) for im in ims]
            thr = opt.get('thr', 0.6)
            pos = track(grays, b, ref, opt.get('scales', BILLBOARD), thr)
            bw, bh = b[2] - b[0], b[3] - b[1]
            cb = clip_box(b)
            ox, oy = b[0] - cb[0], b[1] - cb[1]
            for i, im in enumerate(ims):
                px, py, sc, score = pos[i]
                if score < thr: conf[i] = False
                bb = (px + ox * sc, py + oy * sc, px + (ox + bw) * sc, py + (oy + bh) * sc)
                if mode == 'fill': fill_box(im, bb, median_colour(im, bb))
                else: blur_box(im, bb)
                draw_text(im, bb, text, col, stroke)
        else:
            colour = median_colour(ims[ref], b) if mode == 'fill' else None
            for im in ims:
                if mode == 'fill': fill_box(im, b, colour)
                else: blur_box(im, b)
                draw_text(im, b, text, col, stroke)
    a, b = window(conf, mid)
    for i, (f, im) in enumerate(zip(files, ims)):
        if a <= i <= b: im.save(f'{od}/{f}', quality=92)
        else: os.remove(f'{od}/{f}')
    return a, b, len(files)
