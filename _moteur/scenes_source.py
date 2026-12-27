"""Plans de jeu des vidéos PMG : repérés par l'étiquette « Source: <créateur> » en haut à droite.
Ces plans sont des images de jeux Roblox (créateur crédité), pas des interviews ni des documents.
Usage : python3 scenes_source.py <dossier banque>
"""
import sys, os, json, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scenes_mine import VIDS, INTERDIT, grab, faces

out = sys.argv[1]
TPL = cv2.cvtColor(np.asarray(Image.open(f'{out}/lab.png').convert('RGB'))[40:72, 197:312], cv2.COLOR_RGB2GRAY)
FPS = 2


def scan(key):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', VIDS[key], '-an', '-vf', f'fps={FPS},crop=480:120:1440:0',
                          '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE)
    sc = []
    while True:
        b = p.stdout.read(480 * 120)
        if len(b) < 480 * 120: break
        g = np.frombuffer(b, np.uint8).reshape(120, 480)
        r = cv2.matchTemplate(g, TPL, cv2.TM_CCOEFF_NORMED)
        sc.append(float(r.max()))
    return np.array(sc)


segs_all = []
for key in ('PMG1', 'PMG2'):
    cache = f'{out}/source_{key}.npy'
    sc = np.load(cache) if os.path.exists(cache) else scan(key)
    np.save(cache, sc)
    on = sc > 0.62
    cuts = json.load(open(f'{out}/segs_{key}.json'))
    n = 0
    for s in cuts:
        a, b = int(s['t0'] * FPS), int(s['t1'] * FPS)
        if b - a < 4: continue
        frac = on[a:b].mean()
        if frac < 0.8: continue
        if any(s['t0'] < y and s['t1'] > x for x, y in INTERDIT.get(key, [])): continue
        # le nom du créateur : lu plus tard à l'image ; on garde le plan
        s = dict(s, src=key, frac=round(float(frac), 2))
        segs_all.append(s); n += 1
    print(key, 'plans de jeu avec étiquette Source :', n, flush=True)

# vignettes + contrôle visages (sécurité)
keep = []
for s in segs_all:
    ts = [s['t0'] + (s['t1'] - s['t0']) * f for f in (0.15, 0.5, 0.85)]
    ims = [grab(VIDS[s['src']], t) for t in ts]
    s['faces'] = sum(faces(im) for im in ims)
    s['thumbs'] = ims
    keep.append(s)
keep.sort(key=lambda s: (s['src'], s['t0']))
for p in range(0, len(keep), 12):
    sheet = Image.new('RGB', (3 * 320 * 2 + 20, 6 * 200), (15, 15, 20))
    d = ImageDraw.Draw(sheet)
    for j, s in enumerate(keep[p:p + 12]):
        cx, cy = (j % 2) * (960 + 20), (j // 2) * 200
        for q, im in enumerate(s['thumbs']):
            sheet.paste(im.resize((320, 180)), (cx + q * 320, cy))
        s['id'] = f'J{p + j + 1}'
        d.rectangle((cx, cy + 180, cx + 960, cy + 199), fill=(0, 0, 0))
        d.text((cx + 6, cy + 183), f"{s['id']}  {s['src']}  {s['t0']:.1f}-{s['t1']:.1f}s ({s['t1'] - s['t0']:.1f}s)"
               f"  couleur {s['col']:.0f}  visages {s['faces']}", fill=(255, 255, 0))
    sheet.save(f'{out}/jeu_{p // 12 + 1:02d}.jpg', quality=82)
for s in keep: s.pop('thumbs', None)
json.dump(keep, open(f'{out}/jeu.json', 'w'), indent=1)
print('ok', len(keep))
