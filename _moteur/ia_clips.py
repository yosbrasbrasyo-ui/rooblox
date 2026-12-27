# ia_clips.py — les 10 clips animés générés (vidIQ, MiniMax H3) posés plein écran sur la vidéo longue
# Chaque clip : une fenêtre (temps récit), un départ dans le clip, et au besoin le chiffre clé écrit par-dessus.
import os, subprocess, functools
from PIL import Image
import frise as F
from rbx import paste, rich, pill, pop, prog, WHITE, GOLD, GREEN, RED

SRC = '/home/user/rooblox/CLIPS_IA'
CACHE = '/tmp/claude-0/s/493166595728/scratchpad/ia_frames'
XF = 0.15      # fondu d'entrée / de sortie

def c(k, frag, off=0.0): return F.cue(k, frag, off)
def ts(k, off=0.0): return F.TS[k] + off

# (fichier, début, fin, départ dans le clip, textes [(instant, ((texte, couleur), …))])
def windows():
    return [
        ('A1_jardin_v2', ts('01_02', -0.1), c('01_02', 'fortnite', -0.45), 1.2, []),
        ('A2_coffre', ts('02_17', 0.0), c('02_18', 'six', -0.15), 0.6, []),
        ('A3_casino_v2', ts('03_17', 0.0), F.TE['03_18'] + 0.15, 0.4,
         [(ts('03_17', 0.3), (('JETON ACHETÉ : ', WHITE), ('1 €', GOLD))),
          (ts('03_18', 0.1), (('RACHETÉ : ', WHITE), ('0,30 €', RED)))]),
        ('A4_mine', ts('04_02', 0.0), F.TE['04_02'] + 0.1, 0.3,
         [(c('04_02', 'jetons', -0.1), (('PAYÉS EN ', WHITE), ('JETONS', GOLD)))]),
        ('A5_createur_fusee', c('04_26', 'petit', -0.25), ts('04_27', 0.35), 3.2,
         [(c('04_26', 'deux', -0.1), (('FAIT EN ', WHITE), ('2 SEMAINES', GREEN)))]),
        ('A6_chapeau_v2', ts('06_30', 0.0), c('06_31', 'revendu', -0.1), 0.3,      # v2 : avatars en cubes génériques (plus de look LEGO)
         [(ts('06_30', 0.2), (('LES PRIX ', WHITE), ('EXPLOSENT', RED))),
          (c('06_31', 'chapeau', -0.1), (('UN CHAPEAU ', WHITE), ('À PAILLETTES', GOLD)))]),
        ('A7_cadeau_virus', ts('07_15', -1.2), ts('07_16', 2.2), 1.2,
         [(ts('07_15', 0.0), (('LE FICHIER EST ', WHITE), ('PIÉGÉ', RED))),
          (ts('07_16', 0.0), (('COMPTE ', WHITE), ('PIRATÉ', RED)))]),
        ('A8_tablette', c('08_04', 'pendant', -0.15), F.TE['08_04'] + 0.1, 0.8,
         [(c('08_04', 'pendant', 0.0), (('≈ 28 000 $ ', GOLD), ('CANADIENS EN UN ÉTÉ', WHITE)))]),
        ('A9_machine', ts('08_11', 0.0), ts('08_12', -0.05), 3.5,
         [(c('08_11', 'machine', -0.1), (('2026 : ', WHITE), ('LA MACHINE SE GRIPPE', RED)))]),
        ('A10_lever_soleil', ts('09_07', 0.0), ts('09_08', -0.05), 3.4,
         [(ts('09_07', 0.1), (('APPRENDRE À FAIRE DES JEUX, ', WHITE), ("C'EST GÉNIAL", GREEN)))]),
    ]

W_ = None
def _w():
    global W_
    if W_ is None: W_ = windows()
    return W_

def prep():
    os.makedirs(CACHE, exist_ok=True)
    for name, *_ in _w():
        od = f'{CACHE}/{name}'
        if os.path.isdir(od) and len(os.listdir(od)) > 100: continue
        os.makedirs(od, exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{SRC}/{name}.mp4', '-vf',
                        'fps=30,scale=1920:-2:flags=lanczos,crop=1920:1080,eq=saturation=1.05',
                        '-q:v', '2', f'{od}/%04d.jpg'], check=True)

@functools.lru_cache(maxsize=64)
def _frame(name, i):
    d = f'{CACHE}/{name}'
    fl = sorted(f for f in os.listdir(d) if f.endswith('.jpg'))
    return Image.open(f'{d}/{fl[max(0, min(len(fl) - 1, i))]}').convert('RGBA')

def active(s):
    for w in _w():
        if w[1] - XF <= s < w[2] + XF: return w
    return None

def apply(fr, s):
    """pose le clip (s'il y en a un à cet instant) sur l'image du récit fr (RGBA, 1920×1080)"""
    w = active(s)
    if w is None: return fr
    name, a, b, off, labels = w
    k = min(prog(s, a - XF, XF), 1 - prog(s, b, XF))
    lt = s - a + off
    im = _frame(name, int(lt * 30))
    z = 1.0 + 0.025 * max(0.0, s - a)            # léger zoom lent
    if z > 1.001:
        im = im.resize((int(1920 * z), int(1080 * z)), Image.BILINEAR)
        x0, y0 = (im.width - 1920) // 2, (im.height - 1080) // 2
        im = im.crop((x0, y0, x0 + 1920, y0 + 1080))
    out = Image.blend(fr.convert('RGBA'), im, max(0.0, min(1.0, k)))
    paste(out, pill('ILLUSTRATION'), 150, 62, alpha=k)
    cur = None
    for t0, segs in labels:
        if s >= t0: cur = (t0, segs)
    if cur:
        ps, pa = pop(s, cur[0], 0.28)
        lab = rich(cur[1], 'lucky', 76)
        sc = min(1.0, 1500 / lab.width)
        paste(out, lab, 1010, 150, scale=ps * sc, alpha=pa * k)
    return out

def events():
    """petits « whoosh » à l'arrivée de chaque clip : (nom, instant récit, dB, réglages)"""
    return [('whoosh', a - 0.1, -17, {'d': 0.35}) for _, a, *_ in _w()]
