# montage.py — assemble la vidéo longue complète « Roblox : sur 10 $ dépensés, le créateur touche 2 $ »
# Usage :
#   python3 montage.py stills 12.5,95,300            images de contrôle (temps de SORTIE, en secondes)
#   python3 montage.py render <début> <fin>          rendu des morceaux de 10 s qui couvrent [début, fin[ (temps de sortie)
#   python3 montage.py audio                         mixage complet (voix + bruitages + intros/outro [+ musique])
#   python3 montage.py final <début> <fin> <sortie>  colle les morceaux + le son → mp4
import os, sys, json, math, random, subprocess, functools, glob
os.environ.setdefault('TIMING', '/tmp/claude-0/s/493166595728/scratchpad/prev/timing_real.json')
import numpy as np
from multiprocessing import Pool
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rbx import *
from rbx import _paste_clip
import sfx
import frise as F
import kit
import preview as PV
import seg_plateforme as SP
import scn
import ia_clips
import scenes_p1  # noqa: F401  (enregistre les scènes de la partie 1)
try:
    import scenes_p2  # noqa: F401
except ImportError:
    pass

SCR = '/tmp/claude-0/s/493166595728/scratchpad'
WORK = f'{SCR}/montage'
CHUNK = 10.0
HOLD = 0.22

# ---------------------------------------------------------------- recalage des anciens segments sur la vraie voix
B0 = F.TS['02_01']
for h in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'h7', 'h8']:
    PV.T[h] = F.vmap(PV.TIM[h]['ss'])
for p in ['p1', 'p2', 'p3', 'p4', 'p5'] + [f'c{i}' for i in range(1, 13)]:
    PV.T[p] = F.vmap(PV.TIM[p]['ss']) - B0
PV.T['chap'] = F.TS['02_06'] - B0 - 0.01
PV.T['slate'] = PV.T['chap']
P0 = F.TS['02_06']
SP.WORK = f'{SCR}/plat'
assert all(abs((F.TS[k] - P0) - SP.T[k]) < 0.01 for k in SP.IDS), 'segment plateforme décalé'

SCENES = scn.ordered()

# ---------------------------------------------------------------- dessin des sections
def render_P(s):
    t = s - P0
    bg = bg_frame(t + 70)
    k = max([x for x in SP.IDS if SP.T[x] <= t + 0.05], key=lambda x: SP.T[x])
    n = SP.IDS.index(k); lt = t - SP.T[k]
    if n > 0 and lt < HOLD:
        prev = bg.copy(); SP.draw(prev, SP.IDS[n - 1], t)
        fr = Image.blend(prev, bg, e_inout(clamp(lt / HOLD)))
    else:
        fr = bg.copy()
    SP.draw(fr, k, t)
    return fr

def render_N(s):
    bg = kit.bgf(s)
    i = max([j for j, (a, _, _) in enumerate(SCENES) if a <= s + 1e-6], default=0)
    a, k, fn = SCENES[i]
    lt = s - a
    if i > 0 and lt < HOLD and SCENES[i - 1][0] >= F.TS['02_21'] - 0.01:
        prev = bg.copy(); SCENES[i - 1][2](prev, s)
        fr = Image.blend(prev, bg, e_inout(clamp(lt / HOLD)))
    else:
        fr = bg.copy()
    fn(fr, s)
    return fr

def render_section(name, s):
    if name == 'A': return PV.frame_A(s)
    if name in ('B', 'C'): return PV.frame_B(s - B0)
    if name == 'P': return render_P(s)
    return render_N(s)

SEC_START = {}
for name, a, b in F.SECTIONS: SEC_START.setdefault(a, name)

def render_story(s):
    name = F.section(s)
    fr = render_section(name, s)
    # fondu court entre deux sections qui se suivent sans insert entre elles
    for idx, (nm, a, b) in enumerate(F.SECTIONS):
        if idx > 0 and a <= s < a + HOLD and nm == name:
            if any(abs(ia - a) < 1e-6 for ia, _, _ in F.INSERTS): break
            pv = render_section(F.SECTIONS[idx - 1][0], s)
            x = e_inout(clamp((s - a) / HOLD))
            fr = Image.blend(pv.convert('RGBA'), fr.convert('RGBA'), x)
            break
    return fr

# ---------------------------------------------------------------- avatar Redpoull + réactions du pack
REACT = [
    (PV.T['h8'] + 0.15, '08_reaction_choc'),
    (F.TS['03_14'] + 0.1, '10_reaction_wow'),
    (F.TS['04_19'] + 0.1, '08_reaction_choc'),
    (F.TS['04_27'] + 1.0, '10_reaction_wow'),
    (F.TS['05_03'] + 2.5, '08_reaction_choc'),
    (F.TS['06_33'] + 0.05, '09_reaction_rire'),
    (F.TS['07_12'] + 0.1, '08_reaction_choc'),
    (F.TS['08_05'] + 0.2, '08_reaction_choc'),
]

def overlays(fr, s, i):
    cur = None
    for t0, name in REACT:
        if t0 <= s < t0 + 66 / 30:
            cur = PV.ov_frames(name)[min(65, int((s - t0) * 30))]
    if cur is None:
        fl = PV.ov_frames('05_avatar_parle_coin_boucle')
        cur = fl[i % len(fl)]
    _paste_clip(fr, cur, -4, 730)
    fr.alpha_composite(PV.logo(), (W - 78 - 30, 28))

# ---------------------------------------------------------------- inserts : intros, cartes de chapitre, outro
PACKF = f'{SCR}/pack_frames'

def prep_pack():
    for name, path in F.PACK.items():
        od = f'{PACKF}/{name}'
        if os.path.isdir(od) and len(os.listdir(od)) > 50: continue
        os.makedirs(od, exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-vf', 'fps=30,scale=1920:1080', '-q:v', '2', f'{od}/%05d.jpg'], check=True)

def chapter(n, lt):
    night_ = n == 2
    fr = (bg_frame(lt + 300, 'night' if night_ else 'day').filter(ImageFilter.GaussianBlur(14)))
    fr.alpha_composite(Image.new('RGBA', (W, H), (8, 12, 30, 150)))
    ps, pa = pop(lt, 0.12, 0.3)
    paste(fr, pill(f'PARTIE {n}', dot=GREEN if n == 1 else RED, size=34), W / 2, 330, scale=ps, alpha=pa)
    s, a = pop(lt, 0.3, 0.4)
    word_ = "L'ARGENT" if n == 1 else 'LA CHUTE'
    paste(fr, rich(((word_, WHITE),), 'lucky', 240, extrude=18, extrude_col=GREEN_D if n == 1 else RED_D), W / 2, 500, scale=s * (1 + 0.02 * lt), alpha=a)
    bl = prog(lt, 0.4, F.CHAP_DUR - 0.75)
    paste(fr, txt('CHARGEMENT DU MONDE...', (210, 220, 240), 'fred', 32, wght=650, sw=0, shadow=False), W / 2, 690, alpha=prog(lt, 0.45, 0.3))
    g = glass(800, 54, r=27).copy(); d = ImageDraw.Draw(g)
    if bl > 0: d.rounded_rectangle((7, 7, 7 + int(786 * bl), 47), 20, fill=GREEN if n == 1 else RED)
    paste(fr, g, W / 2, 750, alpha=prog(lt, 0.45, 0.3))
    rnd = random.Random(3 + n)
    for i in range(18):
        x = rnd.uniform(200, 1800); sp = rnd.uniform(60, 140); ph = rnd.uniform(0, 10)
        y = 1150 - (lt * sp + ph * 80) % 1250
        paste(fr, coin(60), x, y, scale=rnd.uniform(0.5, 0.9), alpha=0.8 if n == 1 else 0.45)
    if n == 2:
        rnd = random.Random(9)
        for i in range(7):
            x = rnd.uniform(250, 1700); y = (lt * rnd.uniform(200, 380) + rnd.uniform(0, 900)) % 1300 - 100
            paste(fr, tile(90, (255, 80, 80)), x, y, scale=0.7, rot=lt * 90 + i * 40, alpha=0.7)
    block_wipe(fr, lt, 0.0, 0.45, col=GREEN if n == 1 else RED)
    block_wipe(fr, lt, F.CHAP_DUR, 0.45, col=GREEN if n == 1 else RED)
    return fr

def render_out(o, i):
    loc = F.locate(o)
    if loc[0] == 'insert':
        _, name, lt = loc
        if name.startswith('CHAP'):
            fr = chapter(int(name[-1]), lt)
            return fr.convert('RGB')
        fl = kit._list(f'{PACKF}/{name}')
        im = Image.open(f'{PACKF}/{name}/{fl[min(len(fl) - 1, int((lt + F.PACK_IN[name]) * 30))]}').convert('RGB')
        fo = F.PACK_DUR[name] - lt
        if name == 'INTRO_1' and fo < 0.2:          # l'intro raccourcie se ferme en fondu au noir
            im = Image.blend(Image.new('RGB', im.size, (0, 0, 0)), im, max(0.0, fo / 0.2))
        return im
    s = loc[1]
    fr = render_story(s).convert('RGBA')
    fr = ia_clips.apply(fr, s)
    overlays(fr, s, i)
    return fr.convert('RGB')

# ---------------------------------------------------------------- rendu par morceaux
def chunk_job(c):
    out = f'{WORK}/seg/{c:04d}.mp4'
    if os.path.exists(out): return c
    f0 = int(round(c * CHUNK * FPS)); f1 = min(int(round((c + 1) * CHUNK * FPS)), int(math.ceil(F.OUT_END * FPS)))
    tmp = out + '.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-threads', '2', tmp], stdin=subprocess.PIPE)
    for i in range(f0, f1):
        p.stdin.write(render_out(i / FPS, i).tobytes())
    p.stdin.close(); p.wait()
    os.replace(tmp, out)
    return c

def render(a, b, workers=4):
    os.makedirs(f'{WORK}/seg', exist_ok=True)
    prep_pack()
    cs = list(range(int(a // CHUNK), int(math.ceil(min(b, F.OUT_END) / CHUNK))))
    with Pool(workers) as pool:
        for c in pool.imap_unordered(chunk_job, cs):
            print('morceau', c, flush=True)

# ---------------------------------------------------------------- son
SR = sfx.SR

@functools.lru_cache(None)
def load(path, mono=True):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1' if mono else '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32)

def all_events():
    ev = []
    for (t, name, kw) in PV.sfx_A():
        if t < F.TS['02_01']: ev.append((t, name, None, kw))
    for (t, name, kw) in PV.sfx_B():
        ev.append((t + B0, name, None, kw))
    for (name, t, db, kw) in SP.events():
        ev.append((t + P0, name, db, kw))
    for (name, t, db, kw) in scn.EV:
        ev.append((t, name, db, kw))
    for (name, t, db, kw) in ia_clips.events():
        ev.append((t, name, db, kw))
    return ev

def audio(dst):
    n = int((F.OUT_END + 1) * SR)
    voice = np.zeros(n, np.float32); fx = np.zeros(n, np.float32); ins = np.zeros(n, np.float32)
    v = load(F.VOICE) * (10 ** (8.4 / 20))
    # voix découpée aux silences ajoutés ET à chaque insert (intro, mode enquête, abonné, cartes de chapitre) :
    # pendant un insert la voix s'arrête net, l'animation passe seule, puis la voix reprend en phase avec l'image
    def s2v(s):
        x = s
        for _ in range(8): x = s - sum(d for a, d in F.HOLDS if a <= x + 1e-6)
        return x
    vend = len(v) / SR
    ins_cuts = [s2v(a) for a, _, _ in F.INSERTS]
    cuts = sorted(set(round(c, 4) for c in [0.0] + [a for a, d in F.HOLDS] + ins_cuts if 0 <= c < vend)) + [vend]
    for a, b in zip(cuts[:-1], cuts[1:]):
        if b <= a: continue
        seg = v[int(a * SR):int(b * SR)].copy()
        fdd = int(0.01 * SR)
        if len(seg) > 2 * fdd: seg[:fdd] *= np.linspace(0, 1, fdd); seg[-fdd:] *= np.linspace(1, 0, fdd)
        p = int(F.omap(F.vmap(a + 1e-4)) * SR)
        voice[p:p + len(seg)] += seg[:max(0, n - p)]
    # bruitages
    for (t, name, db, kw) in all_events():
        sig = sfx.get(name, **kw)
        if db is not None: sig = sfx.norm(sig, db)
        p = int(F.omap(max(0, t)) * SR)
        if F.locate(F.omap(max(0, t)))[0] == 'insert': continue
        fx[p:p + len(sig)] += sig[:max(0, n - p)]
    for (t, name) in REACT:
        r = load(os.path.join(PV.OV, name + '.wav')) * 0.6
        p = int(F.omap(t) * SR)
        fx[p:p + len(r)] += r[:max(0, n - p)]
    # inserts (intros, outro) avec leur propre musique
    acc = 0.0
    for a, name, d in F.INSERTS:
        start = a + acc; acc += d
        if name.startswith('CHAP'):
            for (tt, nm, db) in [(0.0, 'whoosh', -16), (0.42, 'impact', -11), (F.CHAP_DUR - 0.25, 'whoosh', -18)]:
                sig = sfx.norm(sfx.get(nm), db); p = int((start + tt) * SR); fx[p:p + len(sig)] += sig[:max(0, n - p)]
            continue
        i0 = int(F.PACK_IN[name] * SR)
        x = load(F.PACK[name])[i0:i0 + int(d * SR)].copy()
        if i0 > 0:
            fi = int(0.08 * SR); x[:fi] *= np.linspace(0, 1, fi)
        fo = int({'INTRO_1': 0.25, 'OUTRO': 1.2}.get(name, 0.12) * SR); x[-fo:] *= np.linspace(1, 0, fo)
        p = int(start * SR)
        ins[p:p + len(x)] += x[:max(0, n - p)] * (10 ** (-1.5 / 20))
    mix = voice + fx + ins
    music = music_bus(n, voice)
    if music is not None: mix += music
    mix = mix[:int(F.OUT_END * SR)]
    tmp = f'{WORK}/mix_raw.f32'
    mix.astype('<f4').tofile(tmp)
    # normalisation en deux passes : −14 LUFS intégrés, crête vraie < −1,5 dBTP
    r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', tmp, '-af',
                        'loudnorm=I=-14:TP=-1.6:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    js = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
    flt = (f"loudnorm=I=-14:TP=-1.6:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
           f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,alimiter=limit=0.82:attack=1:release=60:level=false")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', tmp, '-af', flt, '-ar', '48000', '-ac', '2',
                    '-c:a', 'pcm_s16le', dst], check=True)
    # passe de correction : le limiteur fait perdre quelques dixièmes, on recale à −14 LUFS pile
    def mesure(p):
        e = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                           capture_output=True, text=True).stderr
        tail = e[e.rindex('Summary:'):]
        I = float(tail.split('I:')[1].split('LUFS')[0]); P = float(tail.split('Peak:')[1].split('dBFS')[0])
        return I, P
    I, P = mesure(dst)
    if abs(I + 14) > 0.15:
        tmp2 = dst + '.corr.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', dst, '-af',
                        f'volume={-14 - I:.2f}dB,alimiter=limit=0.83:attack=1:release=60:level=false',
                        '-c:a', 'pcm_s16le', tmp2], check=True)
        os.replace(tmp2, dst)
        I, P = mesure(dst)
    print('son ok', dst, 'entrée', js['input_i'], 'LUFS → sortie', I, 'LUFS, crête vraie', P, 'dBTP')

MUSIC_DIR = '/home/user/rooblox/MUSIQUE'
MUSIC_LUFS = -38.4   # musique baissée de 40 % à la demande de la chaîne (−4,4 dB) : ≈ −38 LUFS seule, ≈ −44 sous la voix

# plan musical (temps de sortie) : (début, fin, morceau, départ dans le morceau)
# Rubberband = explications · Once Upon A Time = suspense · Mirror Mirror = révélations · Death Duel = scandale
def music_plan():
    o = lambda k: F.omap(F.TS[k])
    out = []   # bornes des inserts en sortie
    acc = 0.0
    for a, name, d in F.INSERTS:
        out.append((name, a + acc, a + acc + d)); acc += d
    I = {n: (x, y) for n, x, y in out}
    return [
        (0.0, I['INTRO_1'][0], 'Once', 0.0),
        (I['INTRO_1'][1], o('02_21'), 'Rubberband', 0.0),
        (o('02_21'), I['INTRO_3'][0], 'Once', 40.0),
        (I['INTRO_3'][1], o('04_01'), 'Rubberband', 60.0),
        (o('04_01'), o('04_13'), 'Mirror', 0.0),
        (o('04_13'), o('05_01'), 'Rubberband', 70.0),
        (o('05_01'), I['INTRO_2'][0], 'Mirror', 70.0),
        (I['CHAP_2'][1], o('06_26'), 'Once', 0.0),
        (o('06_26'), o('07_01'), 'Mirror', 0.0),
        (o('07_01'), o('08_01'), 'Death', 0.0),
        (o('08_01'), o('09_01'), 'Once', 70.0),
        (o('09_01'), I['OUTRO'][0], 'Rubberband', 120.0),
    ]

def _lufs(x):
    tmp = f'{WORK}/_m.f32'; x.astype('<f4').tofile(tmp)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', tmp, '-af', 'ebur128', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    return float(r[r.rindex('I:'):].split()[1])

def music_bus(n, voice):
    """Musique de la bibliothèque audio YouTube (dossier MUSIQUE/), sous la voix :
    très légère : ≈ −34 LUFS par morceau, −6 dB quand la voix parle (retour en 0,4 s), coupée pendant les silences avant les révélations,
    fondus 0,3 s / 0,6 s. Tant que les fichiers ne sont pas là : pas de musique."""
    files = {k: sorted(glob.glob(f'{MUSIC_DIR}/*{k}*')) for k in ('Rubberband', 'Once', 'Mirror', 'Death')}
    if not all(files.values()):
        print('musique absente :', [k for k, v in files.items() if not v]); return None
    tracks = {}
    for k, fl in files.items():
        x = load(fl[0])
        g = 10 ** ((MUSIC_LUFS - _lufs(x)) / 20)
        tracks[k] = x * g
    bus = np.zeros(n, np.float32)
    for a, b, k, off in music_plan():
        x = tracks[k]; L = int((b - a) * SR)
        if L <= 0: continue
        i0 = min(int(off * SR), max(0, len(x) - L))      # pas de retour au début du morceau en plein passage
        seg = np.resize(np.roll(x, -i0), L).astype(np.float32)
        fi, fo = int(0.3 * SR), int(0.6 * SR)
        seg[:fi] *= np.linspace(0, 1, fi); seg[-fo:] *= np.linspace(1, 0, fo)
        p = int(a * SR); bus[p:p + L] += seg[:max(0, n - p)]
    # ducking : enveloppe de la voix (fenêtres de 50 ms)
    w = int(0.05 * SR); m = n // w
    rms = np.sqrt(np.mean(voice[:m * w].reshape(m, w) ** 2, axis=1) + 1e-12)
    act = (20 * np.log10(rms) > -40).astype(np.float32)
    g = np.ones(m, np.float32); cur = 1.0
    duck = 10 ** (-6 / 20)
    for i in range(m):
        tgt = duck if act[i] else 1.0
        k = 0.6 if tgt < cur else 0.05 / 0.4
        cur += (tgt - cur) * min(1.0, k); g[i] = cur
    # silences avant les révélations : la musique se tait aussi
    for a, d in F.HOLDS:
        s0 = F.omap(F.vmap(a - 1e-4)); i0, i1 = int((s0 - 0.3) * SR / w), int((s0 + d + 0.1) * SR / w)
        g[max(0, i0):min(m, i1)] *= 0.05
    gs = np.repeat(g, w)
    bus[:len(gs)] *= gs
    return bus

def final(a, b, dst, audio_path=None):
    cs = list(range(int(a // CHUNK), int(math.ceil(min(b, F.OUT_END) / CHUNK))))
    lst = f'{WORK}/list_{int(a)}_{int(b)}.txt'
    with open(lst, 'w') as f:
        for c in cs: f.write(f"file '{WORK}/seg/{c:04d}.mp4'\n")
    vid = f'{WORK}/video_{int(a)}_{int(b)}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', vid], check=True)
    audio_path = audio_path or f'{WORK}/mix.wav'
    t0 = cs[0] * CHUNK
    dur = min(b, F.OUT_END) - t0
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-ss', str(t0), '-t', str(dur), '-i', audio_path,
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', str(dur), '-movflags', '+faststart', dst], check=True)
    print('ok', dst)

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'stills':
        prep_pack()
        od = sys.argv[3] if len(sys.argv) > 3 else f'{SCR}/stills'
        os.makedirs(od, exist_ok=True)
        for x in sys.argv[2].split(','):
            o = float(x)
            render_out(o, int(o * FPS)).save(f'{od}/o_{o:07.2f}.jpg', quality=85)
    elif cmd == 'render':
        render(float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 4)
    elif cmd == 'audio':
        os.makedirs(WORK, exist_ok=True)
        audio(f'{WORK}/mix.wav')
    elif cmd == 'final':
        final(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
    elif cmd == 'beat':
        # instant de SORTIE du début d'une phrase
        for k in sys.argv[2].split(','): print(k, round(F.omap(F.TS[k]), 2))
