"""Repère les plus belles scènes de jeu dans les vidéos d'inspiration.

1. passe rapide en basse définition (4 i/s) : coupes, couleur, netteté, mouvement, luminosité ;
2. classement ; 3. visages réels détectés sur les meilleures -> écartées ;
4. planche de contrôle (3 vignettes par scène) pour vérification à l'œil, une par une.
Usage : python3 scenes_mine.py <sortie_dir>
"""
import sys, os, json, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw

UP = '/mnt/user-data/uploads'
VIDS = {}
for d in os.listdir(UP):
    for f in os.listdir(f'{UP}/{d}') if os.path.isdir(f'{UP}/{d}') else []:
        if f.endswith('.mp4'):
            f0 = f; f = f.replace('-', ' ')
            if 'Exploiting Young' in f: VIDS['PMG1'] = f'{UP}/{d}/{f0}'
            elif 'Pressured Us' in f: VIDS['PMG2'] = f'{UP}/{d}/{f0}'
            elif '24 Hours With Roblox Millionaires' in f: VIDS['SS'] = f'{UP}/{d}/{f0}'
            elif "Richest Players" in f: VIDS['RICH'] = f'{UP}/{d}/{f0}'
INTERDIT = {'PMG2': [(590.0, 1190.0)]}     # PMG2 10:01–19:40 + marge : jamais utilisé
FPS, SW, SH = 4, 160, 90


def frames_lowres(path):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-an', '-vf', f'fps={FPS},scale={SW}:{SH}',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    n = SW * SH * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape(SH, SW, 3)


def colorfulness(a):
    a = a.astype(np.float32)
    rg = a[..., 0] - a[..., 1]; yb = 0.5 * (a[..., 0] + a[..., 1]) - a[..., 2]
    return float(np.sqrt(rg.std() ** 2 + yb.std() ** 2) + 0.3 * np.sqrt(rg.mean() ** 2 + yb.mean() ** 2))


def analyse(key, path):
    rows, prev = [], None
    for i, a in enumerate(frames_lowres(path)):
        g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY)
        d = 0.0 if prev is None else float(np.abs(a.astype(np.int16) - prev.astype(np.int16)).mean())
        rows.append((i / FPS, d, colorfulness(a), float(cv2.Laplacian(g, cv2.CV_64F).var()), float(g.mean()),
                     float((a.max(axis=2).astype(np.int16) - a.min(axis=2)).mean())))
        prev = a
    r = np.array(rows)
    # coupes : saut net par rapport au voisinage
    d = r[:, 1]
    cuts = [0]
    for i in range(1, len(d)):
        loc = np.median(d[max(0, i - 8):i]) if i > 1 else 0
        if d[i] > 28 and d[i] > 3 * loc + 8 and i - cuts[-1] >= 3: cuts.append(i)
    cuts.append(len(d))
    segs = []
    for a, b in zip(cuts[:-1], cuts[1:]):
        t0, t1 = a / FPS, b / FPS
        if t1 - t0 < 2.5: continue
        if any(t0 < y and t1 > x for x, y in INTERDIT.get(key, [])): continue
        s = r[a + 1:b]
        if len(s) < 4: continue
        col, sharp, lum, sat, mot = s[:, 2].mean(), np.median(s[:, 3]), s[:, 4].mean(), s[:, 5].mean(), np.median(s[:, 1])
        segs.append(dict(src=key, t0=round(t0 + 0.25, 2), t1=round(t1 - 0.25, 2), col=col, sharp=sharp, lum=lum, sat=sat, mot=mot))
    return segs


def score(s):
    if not 45 < s['lum'] < 215: return -1
    # couleur et saturation d'abord (le jeu Roblox est très coloré), netteté, mouvement modéré
    mot = s['mot']
    m = 1.0 if 2 < mot < 18 else (0.6 if mot <= 2 else 0.5)
    return (s['col'] / 60 + s['sat'] / 70 + min(s['sharp'], 2500) / 2500) * m * min(1.0, (s['t1'] - s['t0']) / 4)


FACE = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
PROF = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_profileface.xml')


def grab(path, t, w=640):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', path, '-frames:v', '1', '-vf', f'scale={w}:-2',
                          '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    return Image.open(__import__('io').BytesIO(out)).convert('RGB')


def faces(im):
    g = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2GRAY)
    n = 0
    for c in (FACE, PROF):
        for (x, y, w, h) in c.detectMultiScale(g, 1.1, 6, minSize=(36, 36)):
            # vrai visage : tons chair dans la zone
            reg = np.asarray(im)[y:y + h, x:x + w].reshape(-1, 3).astype(np.int16)
            rr, gg, bb = reg[:, 0], reg[:, 1], reg[:, 2]
            skin = ((rr > 95) & (gg > 40) & (bb > 20) & (rr > gg + 12) & (rr > bb) & (np.abs(rr - gg) > 15)).mean()
            if skin > 0.35: n += 1
    return n


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    allsegs = []
    for k in ('PMG1', 'PMG2', 'SS', 'RICH'):
        cache = f'{out}/segs_{k}.json'
        if os.path.exists(cache): segs = json.load(open(cache))
        else:
            segs = analyse(k, VIDS[k]); json.dump(segs, open(cache, 'w'))
        print(k, len(segs), 'plans >= 2,5 s', flush=True)
        allsegs += segs
    for s in allsegs: s['score'] = score(s)
    allsegs = [s for s in allsegs if s['score'] > 0]
    allsegs.sort(key=lambda s: -s['score'])
    keep = []
    for s in allsegs[:170]:
        ts = [s['t0'] + (s['t1'] - s['t0']) * f for f in (0.15, 0.5, 0.85)]
        ims = [grab(VIDS[s['src']], t) for t in ts]
        s['faces'] = sum(faces(im) for im in ims)
        if s['faces']: continue
        s['thumbs'] = ims
        keep.append(s)
    print('candidates sans visage :', len(keep), flush=True)
    # planches : 12 scènes par planche, 3 vignettes chacune
    for p in range(0, len(keep), 12):
        sheet = Image.new('RGB', (3 * 320 * 2 + 20, 6 * 200), (15, 15, 20))
        d = ImageDraw.Draw(sheet)
        for j, s in enumerate(keep[p:p + 12]):
            cx, cy = (j % 2) * (960 + 20), (j // 2) * 200
            for q, im in enumerate(s['thumbs']):
                sheet.paste(im.resize((320, 180)), (cx + q * 320, cy))
            s['id'] = p + j + 1
            d.rectangle((cx, cy + 180, cx + 960, cy + 199), fill=(0, 0, 0))
            d.text((cx + 6, cy + 183), f"#{s['id']}  {s['src']}  {s['t0']:.1f}-{s['t1']:.1f}s  score {s['score']:.2f}", fill=(255, 255, 0))
        sheet.save(f'{out}/planche_{p // 12 + 1:02d}.jpg', quality=82)
    for s in keep: s.pop('thumbs', None)
    json.dump(keep, open(f'{out}/candidats.json', 'w'), indent=1)
    print('ok', len(keep))
