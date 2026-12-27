# beats.py — découpe la voix complète en phrases (« beats ») horodatées, à partir de l'alignement Whisper
import re, json, sys, subprocess, numpy as np
sys.path.insert(0, '/home/user/rooblox/_moteur')
from align import toks, align

ROOT = '/home/user/rooblox'
SRC = "/root/.claude/uploads/7b536bcd-7bac-5ccf-a31e-476df304ed23/1b5a4626-ElevenLabs_2026-12-19T17_24_50_Blazie_s50_sim75_v4.mp3"
WORDS = sys.argv[1]
OUT = sys.argv[2]

def sentences(text):
    text = text.replace('\n', ' ')
    parts = re.split(r'(?<=[.?!…])\s+', text)
    return [p.strip() for p in parts if toks(p)]

blocks = []
for n in range(1, 10):
    t = open(f'{ROOT}/VOIX_A_GENERER/VOIX_0{n}.txt', encoding='utf-8').read()
    for s in sentences(t):
        blocks.append((f'VOIX_0{n}', s))

full = ' '.join(s for _, s in blocks)
words = json.load(open(WORDS))
st, m, ratio = align(full, words)
print('tokens alignés : %.1f %%' % (ratio * 100))

# présence réelle (non interpolée) par token
wt = []
for w, a, b in words:
    for tk in toks(w): wt.append(tk)

raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, np.float32); SR = 16000
win = int(0.02 * SR)
rms = np.sqrt(np.convolve(x ** 2, np.ones(win) / win, mode='same'))
def quiet(t0, t1):
    a, b = int(max(0, t0) * SR), int(t1 * SR)
    if b <= a: return (t0 + t1) / 2
    return (a + int(np.argmin(rms[a:b]))) / SR

beats = []; k = 0; cnt = {}
for blk, s in blocks:
    n = len(toks(s))
    a, b = k, k + n - 1
    cnt[blk] = cnt.get(blk, 0) + 1
    beats.append({'id': f'{blk[-2:]}_{cnt[blk]:02d}', 'block': blk, 'text': s,
                  'ss': m[a][0], 'to': m[b][1], 'tok': st[a:b + 1],
                  'abs': [round(m[i][0], 3) for i in range(a, b + 1)]})
    k += n

# bornes : on coupe au point le plus silencieux entre deux phrases
for i in range(len(beats) - 1):
    p, q = beats[i], beats[i + 1]
    lo, hi = min(p['to'], q['ss']) - 0.15, max(p['to'], q['ss']) + 0.15
    if q['ss'] - p['to'] < 0.6:
        c = quiet(lo, hi); p['to'] = c; q['ss'] = c
    else:
        p['to'] = quiet(p['to'] - 0.05, p['to'] + 0.25)
        q['ss'] = quiet(q['ss'] - 0.25, q['ss'] + 0.05)
beats[0]['ss'] = 0.0
beats[-1]['to'] = min(len(x) / SR, beats[-1]['to'] + 0.3)
for bt in beats:
    bt['ss'] = round(bt['ss'], 3); bt['to'] = round(bt['to'], 3)
    bt['words'] = [[t, round(a - bt['ss'], 3)] for t, a in zip(bt.pop('tok'), bt.pop('abs'))]
json.dump({'src': SRC, 'beats': beats}, open(OUT, 'w'), ensure_ascii=False, indent=0)
prev = None
for bt in beats:
    if bt['block'] != prev:
        print('—', bt['block'], 'début %.2f' % bt['ss']); prev = bt['block']
print('phrases :', len(beats), '| fin voix : %.2f s' % beats[-1]['to'])
