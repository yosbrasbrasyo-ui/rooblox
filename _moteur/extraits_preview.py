# extraits_preview.py — aperçu des extraits de dessins animés du domaine public, dans un cadre « télé » façon Roblox
# Usage : TIMING=... python3 extraits_preview.py <dossier_travail> <sortie.mp4>
import sys, os, json, math, subprocess, functools
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rbx import *
import sfx
from preview import ov_frames, logo
from rbx import _paste_clip

ARCH = '/tmp/claude-0/s/493166595728/scratchpad/archives/dl'
BEATS = {b['id']: b for b in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data/beats_voix.json')))['beats']}
VOICE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data/beats_voix.json')))['src']

# (film, titre, année, début, fin, phrases, couper_après_mot, mode, place)
EX = [
    ('WhatMake1952', 'What Makes Us Tick', 1952, [(626.6, 628.5), (593.5, 594.7)], None, ['02_17'], None, 'day', '1:29'),
    ('WhyPlayL1949', 'Why Play Leap Frog?', 1949, 76.0, 81.5, ['04_02'], None, 'day', '4:51'),
    ('ItsEvery1954', "It's Everybody's Business", 1954, [(1035.0, 1038.4), (1041.0, 1043.2)], None, ['05_01'], 'part', 'day', '7:27'),
    ('WhatMake1952', 'What Makes Us Tick', 1952, 629.6, 634.6, ['05_04'], None, 'day', '7:44'),
    ('ItsEvery1954', "It's Everybody's Business", 1954, 363.8, 366.2, ['05_10', '05_11', '05_12'], None, 'day', '8:13'),
    ('WhyPlayL1949', 'Why Play Leap Frog?', 1949, 121.0, 123.6, ['06_30'], None, 'night', '9:52'),
    ('WhatMake1952', 'What Makes Us Tick', 1952, 529.6, 535.0, ['06_36', '06_37'], None, 'night', '10:17'),
    ('WorkingD1957', 'Working Dollars', 1957, 254.0, 258.6, ['07_26'], 'noir', 'night', '11:55'),
    ('ItsEvery1954', "It's Everybody's Business", 1954, 519.6, 525.2, ['08_11'], None, 'night', '13:11'),
]
INTRO = 2.8
SW, SH = 1000, 750          # écran 4:3
TVX, TVY = 1010, 500

def voice_span(ids, cut_word):
    ss = BEATS[ids[0]]['ss']; to = BEATS[ids[-1]]['to']
    if cut_word:
        ws = BEATS[ids[-1]]['words']
        for i, (w, t) in enumerate(ws):
            if w == cut_word and i + 1 < len(ws):
                to = BEATS[ids[-1]]['ss'] + ws[i + 1][1] - 0.02; break
    return ss, to

PLAN = []; t = INTRO
for e in EX:
    vs, vt = voice_span(e[5], e[6])
    clip = sum(b - a for a, b in e[3]) if isinstance(e[3], list) else e[4] - e[3]
    seg = min(6.6, max(vt - vs + 0.45, min(clip, 4.4)))
    PLAN.append(dict(e=e, t0=t, dur=seg, vs=vs, vt=vt, clip=clip)); t += seg
END = t + 0.6

def prep(work):
    for k, p in enumerate(PLAN):
        e = p['e']; od = f'{work}/clip{k}'
        if os.path.isdir(od) and len(os.listdir(od)) > 5: continue
        os.makedirs(od, exist_ok=True)
        spans = e[3] if isinstance(e[3], list) else [(e[3], e[4])]
        n0 = 1
        for a, b in spans:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-t', str(b - a), '-i', f'{ARCH}/{e[0]}/{e[0]}.mp4',
                            '-vf', f'fps=30,scale={SW}:{SH}:flags=lanczos', '-q:v', '2', '-start_number', str(n0), f'{od}/%04d.jpg'], check=True)
            n0 = len(os.listdir(od)) + 1

@functools.lru_cache(maxsize=4)
def tv_shell(mode):
    sh = panel(SW + 90, SH + 120, top=(70, 76, 104), bot=(40, 44, 68), r=44, ow=7, lip=18)
    d = ImageDraw.Draw(sh)
    # boutons de la télé
    for i, c in enumerate([(255, 90, 90), (255, 210, 60), (60, 230, 90)]):
        x = sh.width - 70 - i * 46; y = sh.height - 56
        d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=c, outline=OUT, width=4)
    return sh

@functools.lru_cache(maxsize=1)
def screen_mask():
    m = Image.new('L', (SW, SH), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, SW - 1, SH - 1), 34, fill=255)
    return m

def frame(args):
    i, work = args
    tt = i / FPS
    cur = None
    for k, p in enumerate(PLAN):
        if p['t0'] <= tt < p['t0'] + p['dur']: cur = (k, p)
    mode = 'day' if cur is None or cur[1]['e'][7] == 'day' else 'night'
    fr = bg_frame(tt, mode)
    if tt < INTRO:
        s, a = pop(tt, 0.1, 0.4)
        paste(fr, txt('EXTRAITS ANIMÉS', WHITE, 'lucky', 120), W / 2, 400, scale=s, alpha=a)
        paste(fr, txt('DESSINS ANIMÉS ANGLAIS 1949–1957', GOLD, 'lucky', 64), W / 2, 530, scale=s, alpha=a * prog(tt, 0.4, 0.3))
        paste(fr, txt('DOMAINE PUBLIC · SANS LEUR SON · AVEC TA VOIX', (220, 230, 245), 'fred', 40, wght=700, sw=4), W / 2, 625, alpha=prog(tt, 0.8, 0.3))
    elif cur:
        k, p = cur
        e = p['e']; lt = tt - p['t0']
        s, a = pop(lt, 0.0, 0.32)
        out = prog(lt, p['dur'] - 0.22, 0.22)
        s *= lerp(1, 0.85, out); a *= 1 - out
        fl = sorted(os.listdir(f'{work}/clip{k}'))
        fi = min(len(fl) - 1, int(lt * 30))
        img = Image.open(f'{work}/clip{k}/{fl[fi]}').convert('RGB')
        z = 1.0 + 0.06 * lt / p['dur']
        cw, ch = SW / z, SH / z
        img = img.crop(((SW - cw) / 2, (SH - ch) / 2, (SW + cw) / 2, (SH + ch) / 2)).resize((SW, SH), Image.BILINEAR)
        tv = tv_shell(mode).copy()
        scr = Image.new('RGBA', (SW, SH)); scr.paste(img, (0, 0))
        tv.paste(scr, (45, 45), screen_mask())
        paste(fr, tv, TVX, TVY + 20, scale=s * 0.86, alpha=a)
        paste(fr, pill(f'ARCHIVE {e[2]} · DOMAINE PUBLIC', dot=GOLD), TVX - 300, TVY - 330, alpha=a)
        paste(fr, txt(f'« {e[1]} » ({e[2]}) — Prelinger Archives', (230, 236, 248), 'fred', 30, wght=650, sw=4), TVX, TVY + 420, alpha=a)
        paste(fr, txt(f'EXTRAIT {k + 1}/{len(PLAN)} · PLACÉ À {e[8]}', GOLD, 'lucky', 40), TVX, 62, alpha=a)
    _paste_clip(fr, ov_frames('05_avatar_parle_coin_boucle')[i % len(ov_frames('05_avatar_parle_coin_boucle'))], -4, 730)
    fr.alpha_composite(logo(), (W - 78 - 30, 28))
    fr.convert('RGB').save(f'{work}/f/{i:05d}.jpg', quality=90)
    return i

def audio(work):
    SR = sfx.SR; n = int(END * SR)
    out = np.zeros(n, np.float32)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', VOICE, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    v = np.frombuffer(raw, np.float32) * (10 ** (8.4 / 20))
    for p in PLAN:
        a, b = int(p['vs'] * SR), int(p['vt'] * SR)
        seg = v[a:b].copy()
        f = int(0.03 * SR); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        st = int((p['t0'] + 0.18) * SR)
        out[st:st + len(seg)] += seg[:max(0, n - st)]
        c = sfx.norm(sfx.get('pop'), -14); out[int(p['t0'] * SR):int(p['t0'] * SR) + len(c)] += c
        w = sfx.norm(sfx.get('whoosh'), -20); s2 = int((p['t0'] + p['dur'] - 0.25) * SR)
        out[s2:s2 + len(w)] += w[:max(0, n - s2)]
    out.astype('<f4').tofile(f'{work}/a.f32')

if __name__ == '__main__':
    work, dst = sys.argv[1], sys.argv[2]
    os.makedirs(f'{work}/f', exist_ok=True)
    prep(work)
    nf = int(END * FPS)
    with Pool(4) as pool:
        for _ in pool.imap_unordered(frame, [(i, work) for i in range(nf)], chunksize=8): pass
    audio(work)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{work}/f/%05d.jpg',
                    '-f', 'f32le', '-ar', str(sfx.SR), '-ac', '1', '-i', f'{work}/a.f32',
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', dst], check=True)
    print('ok', round(END, 2), 's', nf, 'images')
    for k, p in enumerate(PLAN): print(k + 1, p['e'][1], p['e'][8], round(p['t0'], 2), round(p['dur'], 2))
