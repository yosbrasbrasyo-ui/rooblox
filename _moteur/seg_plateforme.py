# seg_plateforme.py — section « Roblox, ce n'est pas un jeu, c'est une plateforme » (02_06 → 02_20)
# Rythme rapide : un plan toutes les 1,5 à 3 s, extraits de jeu dans des télés, animations Roblox maison.
# Usage : TIMING=... python3 seg_plateforme.py <dossier_travail> <sortie.mp4>
import sys, os, json, math, random, subprocess, functools, glob
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rbx import *
from rbx import _paste_clip
import sfx
from preview import caption, top_title, noob, mini_avatar, logo, ov_frames, creator_av

BEATS = {b['id']: b for b in json.load(open(f'{HERE}/data/beats_voix.json'))['beats']}
VOICE = json.load(open(f'{HERE}/data/beats_voix.json'))['src']
IDS = [f'02_{i:02d}' for i in range(6, 21)]
BASE = BEATS['02_06']['ss']
T = {k: BEATS[k]['ss'] - BASE for k in IDS}
END = BEATS['02_20']['to'] - BASE + 0.7

def cue(k, frag, off=0.0):
    for w, rt in BEATS[k]['words']:
        if w.startswith(frag): return T[k] + rt + off
    return T[k] + off

# ---- extraits de jeu (images de jeux Roblox tirées des vidéos d'inspiration, sans leur son, crédités) ----
INSP = {'PMG1': glob.glob('/mnt/user-data/uploads/a756ceec-d478-4c40-a826-201f6e9c35a9/*.mp4')[0],
        'PMG2': glob.glob('/mnt/user-data/uploads/14f3771d-75d1-43fc-b0cd-36f75b65380f/*.mp4')[0],
        'SS': glob.glob('/mnt/user-data/uploads/afcebcec-b71b-43e3-aa2c-831ecc1b05f5/*.mp4')[0]}
CREDIT = {'PMG1': 'People Make Games', 'PMG2': 'People Make Games', 'SS': 'Starter Story'}
CLIPS = {   # plans vérifiés un par un : uniquement du jeu, aucun visage réel, aucune caméra de streamer
    'neon': ('PMG1', 192.0, 5.8), 'combat': ('PMG1', 899.0, 8.5),
    'cafe': ('PMG1', 909.4, 3.4), 'arene': ('PMG1', 1108.4, 4.3), 'village': ('PMG1', 1164.7, 9.0),
    'tour': ('PMG1', 1262.9, 7.0), 'boutique': ('PMG1', 1271.8, 6.0), 'chambre': ('PMG1', 11.9, 6.5),
    'feu': ('PMG1', 6.8, 4.8), 'champ': ('PMG1', 20.5, 2.7), 'obby': ('PMG2', 2003.5, 3.4),
}
ARCH0 = '/tmp/claude-0/s/493166595728/scratchpad/archives/ep/clip0'   # pluie de billets (domaine public)
WORK = None

# Plans de jeu repris : miroir + zoom 8 % + filtre cinéma léger (choix de la chaîne)
LOOK = ('hflip,crop=iw/1.08:ih/1.08,scale={size}:flags=lanczos,'
        'eq=contrast=1.07:saturation=0.88:brightness=-0.015,'
        'colorbalance=rs=-0.04:bs=0.05:rh=0.05:bh=-0.04,'
        'vignette=angle=PI/6,noise=alls=5:allf=t')

# Étiquette « Source: … » incrustée dans les plans d'origine : avec le miroir elle se lit à l'envers,
# on la recouvre avec la nôtre, en français (même crédit).
AUTEURS = {'arene': 'KonekoKitten', 'boutique': 'Tofuu', 'cafe': 'ItsFunneh', 'chambre': 'Phoeberry',
           'champ': 'Sketch', 'combat': 'PastelAura', 'feu': 'iBeMaine', 'maison': 'Amberry',
           'neon': 'Biggs', 'tour': 'Tofuu', 'village': 'Noclypso'}

def tag_fr(od, name, w):
    if name not in AUTEURS: return
    k = w / 960
    f = font('fred', 17 * k, 600)
    label = 'Images : ' + AUTEURS[name]
    tw = f.getlength(label)
    bw = max(178 * k, tw + 26 * k); bh = 32 * k
    for fn in sorted(os.listdir(od)):
        im = Image.open(f'{od}/{fn}').convert('RGB')
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((-12 * k, -12 * k, bw, bh), radius=10 * k, fill=(22, 26, 40))
        d.text((12 * k, bh / 2 - 1 * k), label, font=f, fill=(235, 240, 250), anchor='lm')
        im.save(f'{od}/{fn}', quality=92)

FIN = {'village': 148}

def prep(work):
    import fr_patch, textes
    for name, (src, a, d) in CLIPS.items():
        oL, oS = f'{work}/clips_fr/{name}_L', f'{work}/clips_fr/{name}_S'
        if os.path.isdir(oS) and len(os.listdir(oS)) > 5: continue
        os.makedirs(oL, exist_ok=True); os.makedirs(oS, exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-t', str(d), '-i', INSP[src], '-an',
                        '-vf', 'fps=30,' + LOOK.format(size='960:540'), '-q:v', '2', f'{oL}/%04d.jpg'], check=True)
        st = textes.process(oL, protect=fr_patch.boxes(name), scale=1.0)   # noms effacés, mots d'interface en français
        r = fr_patch.apply(oL, name)      # textes vérifiés à la main
        print(name, st, 'garde', r, flush=True)
        for fn in sorted(os.listdir(oL)):          # fin coupée à la main (panneau anglais qui surgit)
            if int(fn[:4]) > FIN.get(name, 10 ** 6): os.remove(f'{oL}/{fn}')
        for fn in sorted(os.listdir(oL)):
            Image.open(f'{oL}/{fn}').resize((384, 216), Image.LANCZOS).save(f'{oS}/{fn}', quality=92)

@functools.lru_cache(maxsize=64)
def _list(d): return sorted(f for f in os.listdir(d) if f[0] != '.' and f.lower().endswith(('.jpg', '.png')))

def clip_frame(name, lt, tag='L', speed=1.0):
    if ':' in name:
        import kit
        return kit.clip_img(name, lt, tag == 'S', speed)
    d = ARCH0 if name == 'argent' else f'{WORK}/clips_moi/{name}_{tag}'     # gameplay de la chaîne
    fl = _list(d)
    i = int(max(0, lt) * 30 * speed) % len(fl)
    im = Image.open(f'{d}/{fl[i]}').convert('RGB')
    return im

@functools.lru_cache(maxsize=16)
def tv_shell(w, h, small=False):
    pad = 22 if small else 40
    sh = panel(w + 2 * pad, h + 2 * pad + (18 if small else 40), top=(70, 76, 104), bot=(40, 44, 68), r=18 if small else 40, ow=4 if small else 7, lip=8 if small else 16)
    if not small:
        d = ImageDraw.Draw(sh)
        for i, c in enumerate([(255, 90, 90), (255, 210, 60), (60, 230, 90)]):
            x = sh.width - 64 - i * 42; y = sh.height - 46
            d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=c, outline=OUT, width=4)
    return sh, pad

@functools.lru_cache(maxsize=16)
def scr_mask(w, h, r):
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); return m

def tv(name, lt, w, small=False, zoom=1.0, tag=None):
    h = int(w * 3 / 4) if name == 'argent' else int(w * 9 / 16)
    sh, pad = tv_shell(w, h, small)
    sh = sh.copy()
    im = clip_frame(name, lt, tag or ('S' if small else 'L'))
    if zoom != 1.0:
        cw, ch = im.width / zoom, im.height / zoom
        im = im.crop(((im.width - cw) / 2, (im.height - ch) / 2, (im.width + cw) / 2, (im.height + ch) / 2))
    im = im.resize((w, h), Image.BILINEAR)
    sh.paste(im, (pad, pad), scr_mask(w, h, 12 if small else 28))
    return sh

def credit(fr, text, x=W / 2, y=1050, a=1.0):
    paste(fr, txt(text, (225, 232, 246), 'fred', 26, wght=650, sw=4), x, y, alpha=a)

def stamp(fr, t, t0, label, x, y, col=(255, 90, 90), rot=-8, size=84):
    s, a = pop(t, t0, 0.2)
    if a <= 0: return
    w = int(len(label) * size * 0.62) + 80
    paste(fr, panel(w, int(size * 1.35), top=col, bot=shade(col, 0.7), r=18, lip=8), x, y + 6, scale=lerp(1.8, 1, s), alpha=a, rot=rot)
    paste(fr, txt(label, WHITE, 'lucky', size), x, y, scale=lerp(1.8, 1, s), alpha=a, rot=rot)

def counter(fr, t, t0, t1, value, decimals, unit, label, y=470, grad=((255, 245, 150), (255, 160, 15)), size=200):
    s, a = pop(t, t0 - 0.1, 0.3)
    if a <= 0: return
    v = value * e_out(prog(t, t0, max(0.3, t1 - t0)))
    num = f'{v:.{decimals}f}'.replace('.', ',')
    dx, dy = shake_offset(t, t1)
    paste(fr, rich(((num + ' ', WHITE), (unit, WHITE)), 'lucky', size, grad=grad), W / 2 + dx, y + dy, scale=s, alpha=a)
    paste(fr, txt(label, WHITE, 'lucky', 60), W / 2, y + size * 0.78, scale=s, alpha=a * prog(t, t1 - 0.2, 0.3))

# 'course', 'maison', 'roue', puis 'combat', 'feu' et 'neon' retirés : trop de pseudos et de chiffres à l'envers impossibles à effacer proprement
MOSAIC = ['chambre', 'bank:gratte_ciel', 'champ', 'tour', 'arene', 'village', 'cafe', 'bank:construction', 'obby']
WALL = ['bank:gratte_ciel', 'tour', 'village', 'cafe', 'arene', 'obby', 'chambre', 'bank:construction', 'boutique', 'champ', 'bank:ecole']

def draw(fr, k, t):
    lt = t - T[k]
    if k == '02_06':
        s, a = pop(t, 0.08, 0.35)
        paste(fr, panel(900, 230, top=(255, 225, 80), bot=(245, 160, 20), r=36, lip=16), W / 2, 520, scale=s, alpha=a)
        paste(fr, txt('UN TRUC IMPORTANT', WHITE, 'lucky', 96), W / 2, 512, scale=s, alpha=a)
        ps, pa = pop(t, 0.3, 0.3)
        paste(fr, panel(130, 130, top=(255, 90, 90), bot=(200, 30, 40), r=65, lip=8), W / 2 - 470, 400, scale=ps, alpha=pa, rot=-10)
        paste(fr, txt('!', WHITE, 'lucky', 100), W / 2 - 470, 400, scale=ps, alpha=pa, rot=-10)
    elif k == '02_07':
        s, a = pop(lt, 0.0, 0.25)
        paste(fr, tv('village', lt, 1100, zoom=1.0 + 0.05 * lt), W / 2, 500, scale=s, alpha=a)
        stamp(fr, t, cue('02_07', 'jeu', -0.05), 'PAS UN JEU', W / 2 + 330, 845, rot=-7)
        pass
    elif k == '02_08':
        tp = cue('02_08', 'plateforme', -0.1)
        for n, name in enumerate(MOSAIC):
            cx = W / 2 + (n % 3 - 1) * 450; cy = 335 + (n // 3) * 282
            s, a = pop(lt, 0.03 * n, 0.25)
            paste(fr, tv(name, lt + n, 380, small=True), cx, cy, scale=s * 0.98, alpha=a)
        top_title(fr, t, tp, (('UNE ', WHITE), ('PLATEFORME', GREEN)), y=92, size=88)
        pass
    elif k == '02_09':
        tm = cue('02_09', 'mais', -0.05)
        s, a = pop(lt, 0.0, 0.25)
        # télé 1 : des vidéos (icône lecture générique)
        sh, pad = tv_shell(640, 360, True); sh = sh.copy()
        scr = vgrad(640, 360, (240, 60, 60), (170, 20, 30))
        d = ImageDraw.Draw(scr)
        d.polygon([(270, 120), (270, 240), (380, 180)], fill=WHITE, outline=OUT)
        sh.paste(scr, (pad, pad), scr_mask(640, 360, 12))
        paste(fr, sh, 560, 520, scale=s, alpha=a)
        paste(fr, txt('DES VIDÉOS', WHITE, 'lucky', 64), 560, 790, scale=s, alpha=a)
        s2, a2 = pop(t, tm, 0.3)
        paste(fr, tv('arene', t - tm, 640, small=True), 1360, 520, scale=s2, alpha=a2)
        paste(fr, txt('DES JEUX', GREEN, 'lucky', 64), 1360, 790, scale=s2, alpha=a2)
        top_title(fr, t, T['02_09'] + 0.25, (('UN PEU COMME ', WHITE), ('YOUTUBE', RED)), y=130, size=74, t1=tm - 0.3)
        top_title(fr, t, tm, (('MAIS POUR LES ', WHITE), ('JEUX VIDÉO', GREEN)), y=130, size=74)
        pass
    elif k == '02_10':
        steps = [('chambre', '1. CRÉER', cue('02_10', 'créer', -0.1)), ('obby', '2. PUBLIER', cue('02_10', 'publier', -0.1)),
                 ('boutique', '3. FAIRE PAYER', cue('02_10', 'payer', -0.1))]
        active = max([n for n, st in enumerate(steps) if t >= st[2]], default=-1)
        top_title(fr, t, T['02_10'] + 0.05, (("N'IMPORTE QUI", GOLD), (' PEUT :', WHITE)), y=130, size=74)
        for n, (name, label, ts) in enumerate(steps):
            cx = W / 2 + (n - 1) * 600
            if t < ts:
                es, ea = pop(t, T['02_10'] + 0.1 + 0.08 * n, 0.3)
                sh, pad = tv_shell(500, 281, True)
                paste(fr, sh, cx, 500, scale=es * 0.92, alpha=ea * 0.85)
                paste(fr, txt('?', (150, 160, 185), 'lucky', 120), cx, 490, scale=es, alpha=ea)
                continue
            s, a = pop(t, ts, 0.3)
            act = n == active
            sc = s * (1.08 if act else 0.92)
            paste(fr, tv(name, t - ts, 500, small=True), cx, 500, scale=sc, alpha=a * (1 if act else 0.75))
            paste(fr, txt(label, GREEN if act else WHITE, 'lucky', 60), cx, 740, scale=sc, alpha=a)
        tg = cue('02_10', 'gratuitement', -0.05)
        if t >= tg:
            stamp(fr, t, tg, 'GRATUIT', W / 2 + 170, 300, col=(60, 210, 90), rot=8, size=58)
        to = cue('02_10', 'objets', -0.1)
        if t >= to:
            for c in range(5):
                u = prog(t, to + c * 0.12, 0.7)
                if 0 < u < 1:
                    paste(fr, coin(90), W / 2 + 600 + 160 * math.cos(c * 1.3) * u, 480 - 260 * u + 300 * u * u, scale=0.8)
        pass
    elif k == '02_11':
        z = lerp(1.25, 0.9, e_out(prog(lt, 0, 1.6)))
        for n in range(24):
            cx = W / 2 + (n % 6 - 2.5) * 330 * z; cy = 540 + (n // 6 - 1.5) * 200 * z
            s, a = pop(lt, 0.02 * n, 0.2)
            paste(fr, tv(WALL[n % len(WALL)], lt + 0.7 * n, 280, small=True), cx, cy, scale=s * z, alpha=a)
        tm = cue('02_11', 'millions', -0.1)
        if t >= tm:
            fr.alpha_composite(Image.new('RGBA', (W, H), (6, 10, 26, int(120 * prog(t, tm, 0.2)))))
            caption(fr, t, tm, (('DES ', WHITE), ('MILLIONS', GOLD), (' DE JEUX', WHITE)), y=540, size=130)
        pass
    elif k == '02_12':
        tj = min(cue('02_12', 'jeux', -0.1), T['02_12'] + 0.3); te = cue('02_12', 'expériences', -0.2)
        s, a = pop(lt, 0.0, 0.3)
        paste(fr, txt('ROBLOX NE DIT PAS...', WHITE, 'lucky', 70), W / 2, 250, scale=s, alpha=a)
        js, ja = pop(t, tj, 0.3)
        paste(fr, txt('« JEUX »', (200, 208, 225) if t >= te else WHITE, 'lucky', 150), W / 2, 470, scale=js, alpha=ja)
        if t >= tj + 0.6:
            bw = int(560 * e_out(prog(t, tj + 0.6, 0.25)))
            if bw > 10: paste(fr, panel(bw, 26, top=(255, 80, 80), bot=(210, 30, 40), r=12, ow=4, lip=0, shine=False), W / 2 - 280 + bw / 2, 476, rot=-5)
        es, ea = pop(t, te, 0.3)
        paste(fr, panel(980, 190, top=(90, 240, 110), bot=(30, 180, 60), r=34, lip=14), W / 2, 760, scale=es, alpha=ea)
        paste(fr, txt('« EXPÉRIENCES »', WHITE, 'lucky', 110), W / 2, 752, scale=es, alpha=ea)
    elif k == '02_13':
        tr = cue('02_13', 'robux', -0.1)
        s, a = pop(lt, 0.0, 0.35)
        sq = abs(math.cos(lt * 3.2)) * 0.85 + 0.15 if lt < 1.0 else 1.0
        c = coin(420); c = c.resize((max(8, int(c.width * sq)), c.height), Image.BILINEAR)
        paste(fr, c, W / 2, 470, scale=s, alpha=a)
        for n in range(8):
            ang = lt * 1.6 + n * math.pi / 4
            paste(fr, coin(80), W / 2 + 380 * math.cos(ang), 470 + 150 * math.sin(ang), scale=s * 0.8, alpha=a)
        top_title(fr, t, T['02_13'] + 0.15, (('LA MONNAIE', WHITE),), y=130, size=80)
        caption(fr, t, tr, (('LES ', WHITE), ('ROBUX', GOLD)), y=820, size=120)
    elif k == '02_14':
        trb = cue('02_14', 'robux', -0.1); tar = cue('02_14', 'argent', -0.15)
        s, a = pop(t, min(trb, T['02_14'] + 0.3), 0.3)
        for n in range(6):
            paste(fr, coin(150), 1350, 640 - n * 34, scale=s, alpha=a)
        paste(fr, txt('ROBUX', GOLD, 'lucky', 70), 1350, 820, scale=s, alpha=a)
        bs, ba = pop(t, tar, 0.3)
        paste(fr, bill(520, '10 $'), 560, 560, scale=bs * 0.9, alpha=ba, rot=-4)
        paste(fr, txt('ARGENT RÉEL', GREEN, 'lucky', 70), 560, 820, scale=bs, alpha=ba)
        if t >= tar + 0.2:
            u = e_back(prog(t, tar + 0.2, 0.35))
            paste(fr, arrow(200, 110, GREEN), 960, 560, scale=u)
        top_title(fr, t, T['02_14'] + 0.1, (('LE JOUEUR ', WHITE), ('ACHÈTE', GREEN)), y=130, size=80)
    elif k == '02_15':
        s, a = pop(lt, 0.0, 0.25)
        paste(fr, tv('boutique', lt, 1000, zoom=1 + 0.06 * lt), W / 2 + 120, 500, scale=s, alpha=a)
        for n in range(7):
            u = prog(lt, 0.1 + n * 0.11, 0.6)
            if 0 < u < 1:
                paste(fr, coin(100), lerp(-60, W / 2 + 100, e_inout(u)), 620 - 300 * math.sin(u * math.pi), scale=lerp(1, 0.4, u))
        caption(fr, t, T['02_15'] + 0.2, (('IL LES DÉPENSE ', WHITE), ('DANS LES JEUX', GREEN)), y=960, size=66)
        pass
    elif k == '02_16':
        tp = cue('02_16', 'partie', -0.1)
        s, a = pop(lt, 0.0, 0.35)
        paste(fr, creator_av(), 760, 560, scale=1.5 * s, alpha=a)
        paste(fr, txt('LE CRÉATEUR', GREEN, 'lucky', 64), 760, 250, scale=s, alpha=a)
        # gros tas de Robux à droite, une partie seulement glisse vers le créateur
        for n in range(12):
            gx = 1340 + (n % 4) * 70; gy = 640 - (n // 4) * 60
            moving = n < 4
            u = e_inout(prog(t, tp + n * 0.08, 0.6)) if moving else 0
            paste(fr, coin(110), lerp(gx, 900 + n * 30, u), lerp(gy, 700 - n * 20, u) - 120 * math.sin(u * math.pi), scale=0.9 * s, alpha=a)
        caption(fr, t, tp, (('UNE ', WHITE), ('PARTIE', GOLD), (' DES ROBUX', WHITE)), y=930, size=72)
    elif k == '02_17':
        s, a = pop(lt, 0.0, 0.25)
        paste(fr, tv('argent', lt, 820, zoom=1 + 0.05 * lt), W / 2, 500, scale=s, alpha=a)
        paste(fr, pill('ARCHIVE 1952 · DOMAINE PUBLIC', dot=GOLD), W / 2 - 330, 120, alpha=a)
        credit(fr, '« What Makes Us Tick » (1952) — Prelinger Archives', a=a)
    elif k == '02_18':
        for n in range(26):
            rnd = random.Random(n)
            st = T['02_18'] + rnd.uniform(0, 4); y = -80 + (t - st) * rnd.uniform(300, 520)
            if t >= st and y < 1150: paste(fr, coin(90), rnd.uniform(100, 1820), y, scale=rnd.uniform(0.4, 0.75), alpha=0.85)
        ps, pa = pop(t, T['02_18'] + 0.1, 0.3)
        paste(fr, panel(330, 100, top=(255, 232, 100), bot=(250, 165, 20), r=24, lip=10), W / 2, 200, scale=ps, alpha=pa)
        paste(fr, txt('2025', WHITE, 'lucky', 70), W / 2, 196, scale=ps, alpha=pa)
        js, ja = pop(t, cue('02_18', 'joueurs', -0.1), 0.3)
        paste(fr, txt('LES JOUEURS ONT ACHETÉ...', WHITE, 'lucky', 62), W / 2, 330, scale=js, alpha=ja)
        counter(fr, t, cue('02_18', 'six', -0.1), cue('02_18', 'milliards', 0.1), 6.8, 1, 'MILLIARDS $', 'DE ROBUX ACHETÉS', y=500, size=170)
        credit(fr, 'Source : Roblox, résultats annuels 2025', a=pa)
    elif k == '02_19':
        ps, pa = pop(lt, 0.0, 0.3)
        paste(fr, txt('ROBUX ACHETÉS : 6,8 MD $', (230, 236, 248), 'lucky', 46), W / 2, 200, alpha=pa)
        ds, da = pop(t, cue('02_19', 'déclaré', -0.1), 0.3)
        paste(fr, txt('ROBLOX, LUI, A ENCAISSÉ...', WHITE, 'lucky', 62), W / 2, 330, scale=ds, alpha=da)
        counter(fr, t, cue('02_19', 'quatre', -0.1), cue('02_19', 'milliards', 0.1), 4.9, 1, 'MILLIARDS $', "CHIFFRE D'AFFAIRES 2025", y=500, size=170,
                grad=((180, 255, 170), (30, 200, 60)))
        credit(fr, 'Source : Roblox, résultats annuels 2025', a=pa)
    elif k == '02_20':
        ta = cue('02_20', 'août', -0.1); tq = cue('02_20', 'quarante', -0.1)
        for n, (name, x) in enumerate([('tour', 330), ('champ', 1590)]):
            s, a = pop(lt, 0.05 * n, 0.3)
            paste(fr, tv(name, lt, 460, small=True), x, 330, scale=s, alpha=a)
        ps, pa = pop(t, ta, 0.3)
        paste(fr, panel(420, 100, top=(255, 232, 100), bot=(250, 165, 20), r=24, lip=10), W / 2, 170, scale=ps, alpha=pa)
        paste(fr, txt('AOÛT 2025', WHITE, 'lucky', 64), W / 2, 166, scale=ps, alpha=pa)
        ls, la = pop(t, cue('02_20', 'plateforme', -0.1), 0.3)
        paste(fr, txt('RECORD DE LA PLATEFORME', WHITE, 'lucky', 54), W / 2, 290, scale=ls, alpha=la)
        counter(fr, t, tq, tq + 1.3, 47.4, 1, 'M', 'JOUEURS EN MÊME TEMPS', y=490, size=190)
        rnd = random.Random(3)
        for n in range(70):
            x = rnd.uniform(380, 1880); y = rnd.uniform(800, 1040); tp = ta + rnd.uniform(0, 3.2)
            s, a = pop(t, tp, 0.25)
            if a > 0: paste(fr, mini_avatar(n % 6), x, y, scale=(0.5 + (y - 800) / 240 * 0.4) * s, alpha=a)
        credit(fr, 'Source : PocketGamer.biz (août 2025)', a=pa)

HOLD = 0.22   # le plan sortant reste sous le plan entrant : jamais d'écran vide à la coupe

def frame(args):
    i, work = args
    global WORK
    WORK = work
    t = i / FPS
    bg = bg_frame(t + 70)
    k = max([x for x in IDS if T[x] <= t + 0.05], key=lambda x: T[x])
    n = IDS.index(k)
    lt = t - T[k]
    if n > 0 and lt < HOLD:
        prev = bg.copy(); draw(prev, IDS[n - 1], t)
        fr = Image.blend(prev, bg, e_inout(clamp(lt / HOLD)))
    else:
        fr = bg.copy()
    draw(fr, k, t)
    _paste_clip(fr, ov_frames('05_avatar_parle_coin_boucle')[i % len(ov_frames('05_avatar_parle_coin_boucle'))], -4, 730)
    fr.alpha_composite(logo(), (W - 78 - 30, 28))
    fr.convert('RGB').save(f'{work}/f/{i:05d}.jpg', quality=90)
    return i

def events():
    ev = []
    def add(name, t0, db, **kw): ev.append((name, t0, db, kw))
    for k in IDS[1:]: add('whoosh', T[k] - 0.12, -22)
    add('stamp', cue('02_07', 'jeu', -0.05), -10)
    add('pop', cue('02_08', 'plateforme', -0.1), -14)
    add('pop', cue('02_10', 'créer', -0.1), -16); add('pop', cue('02_10', 'publier', -0.1), -16); add('pop', cue('02_10', 'payer', -0.1), -16)
    add('stamp', cue('02_10', 'gratuitement', -0.05), -14)
    add('coin', cue('02_10', 'objets', -0.1), -14)
    add('impact', cue('02_11', 'millions', -0.1), -10)
    add('coin', T['02_13'], -12); add('coin', cue('02_16', 'partie', -0.1), -14)
    add('riser', cue('02_18', 'six', -0.6), -20); add('impact', cue('02_18', 'milliards', 0.1), -10)
    add('impact', cue('02_19', 'milliards', 0.1), -10)
    add('impact', cue('02_20', 'quarante', 1.2), -10)
    return ev

def audio(work):
    SR = sfx.SR; n = int(END * SR)
    out = np.zeros(n, np.float32)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(BASE), '-t', str(END), '-i', VOICE, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    v = np.frombuffer(raw, np.float32) * (10 ** (8.4 / 20))
    end_v = int((BEATS['02_20']['to'] - BASE) * SR)
    v = v[:end_v].copy(); f = int(0.05 * SR); v[-f:] *= np.linspace(1, 0, f)
    out[:len(v)] += v
    def add(name, t0, db, **kw):
        s = sfx.norm(sfx.get(name, **kw), db); a = int(t0 * SR)
        if a < n: out[a:a + len(s)] += s[:n - a]
    for k in IDS[1:]: add('whoosh', T[k] - 0.12, -22)
    add('stamp', cue('02_07', 'jeu', -0.05), -10)
    add('pop', cue('02_08', 'plateforme', -0.1), -14)
    add('pop', cue('02_10', 'créer', -0.1), -16); add('pop', cue('02_10', 'publier', -0.1), -16); add('pop', cue('02_10', 'payer', -0.1), -16)
    add('stamp', cue('02_10', 'gratuitement', -0.05), -14)
    add('coin', cue('02_10', 'objets', -0.1), -14)
    add('impact', cue('02_11', 'millions', -0.1), -10)
    add('coin', T['02_13'], -12); add('coin', cue('02_16', 'partie', -0.1), -14)
    add('riser', cue('02_18', 'six', -0.6), -20); add('impact', cue('02_18', 'milliards', 0.1), -10)
    add('impact', cue('02_19', 'milliards', 0.1), -10)
    add('impact', cue('02_20', 'quarante', 1.2), -10)
    out.astype('<f4').tofile(f'{work}/a.f32')

if __name__ == '__main__':
    work, dst = sys.argv[1], sys.argv[2]
    os.makedirs(f'{work}/f', exist_ok=True)
    prep(work)
    nf = int(END * FPS)
    if len(sys.argv) > 3:   # images de contrôle seulement
        for x in sys.argv[3].split(','):
            frame((int(float(x) * FPS), work))
        sys.exit()
    with Pool(4) as pool:
        for _ in pool.imap_unordered(frame, [(i, work) for i in range(nf)], chunksize=6): pass
    audio(work)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{work}/f/%05d.jpg',
                    '-f', 'f32le', '-ar', str(sfx.SR), '-ac', '1', '-i', f'{work}/a.f32',
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', dst], check=True)
    print('ok', round(END, 2), 's', nf, 'images')
