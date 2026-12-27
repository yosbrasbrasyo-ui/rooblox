# nettoyage.py — 2e passe « petits textes » (lecture agrandie ×2) sur les plans de jeu,
# et préparation des 20 scènes de la banque (images 1280×720, pseudos et noms effacés).
import os, sys, subprocess, shutil
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import textes, fr_patch

SCR = '/tmp/claude-0/s/493166595728/scratchpad'
CL = f'{SCR}/plat/clips_fr'
BANK_SRC = '/home/user/rooblox/BANQUE_SCENES'
BANK = f'{SCR}/banque_fr'

def second_pass(names):
    for n in names:
        od = f'{CL}/{n}_L'
        flag = f'{od}/.passe2'
        if os.path.exists(flag): continue
        st = textes.process(od, protect=fr_patch.boxes(n), scale=0.5)
        for fn in sorted(f for f in os.listdir(od) if f.endswith('.jpg')):
            Image.open(f'{od}/{fn}').resize((384, 216), Image.LANCZOS).save(f'{CL}/{n}_S/{fn}', quality=92)
        open(flag, 'w').write(str(st))
        print('passe 2', n, st, flush=True)

FIRST = ['gratte_ciel', 'gratte_ciel_2', 'construction', 'ecole', 'magasin', 'combat_anime']

def bank():
    fs = sorted(f for f in os.listdir(BANK_SRC) if f.endswith('.mp4'))
    fs.sort(key=lambda f: (f[3:-4] not in FIRST, f))
    for f in fs:
        name = f[3:-4]
        od = f'{BANK}/{name}'
        if os.path.exists(f'{od}/.ok'): continue
        shutil.rmtree(od, ignore_errors=True); os.makedirs(od)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{BANK_SRC}/{f}', '-vf', 'fps=30,scale=1280:720:flags=lanczos',
                        '-q:v', '2', f'{od}/%04d.jpg'], check=True)
        st = textes.process(od, scale=2 / 3)
        open(f'{od}/.ok', 'w').write(str(st))
        print('banque', name, st, flush=True)

if __name__ == '__main__':
    what = sys.argv[1]
    if what in ('clips', 'tout'): second_pass(['obby', 'tour', 'arene', 'boutique', 'village', 'champ', 'chambre', 'cafe'])
    if what in ('banque', 'tout'): bank()
