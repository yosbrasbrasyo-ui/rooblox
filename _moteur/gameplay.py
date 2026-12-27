"""gameplay.py — remplace TOUS les plans de jeu repris des reportages (People Make Games, Starter Story)
par le gameplay Roblox filmé par la chaîne.

  python3 gameplay.py inventaire <dossier>   planche de contrôle + durée de chaque fichier reçu
  python3 gameplay.py prep                   découpe chaque emplacement d'après ../GAMEPLAY/plan.json,
                                             efface pseudos et textes anglais (OCR), écrit les images
  python3 gameplay.py check                  vérifie que les 19 emplacements sont remplis

plan.json : {"clip:champ": ["mon_fichier.mp4", 12.0], "bank:maison": ["autre.mp4", 3.5, 6.0], ...}
            (fichier dans ../GAMEPLAY/, début en secondes, durée facultative : 6 s par défaut)
Pas de miroir : c'est le jeu de la chaîne. Légère retouche couleur pour coller au reste du montage.
"""
import os, sys, json, shutil, subprocess
from PIL import Image

ROOT = '/home/user/rooblox'
GP = f'{ROOT}/GAMEPLAY'
SCR = '/tmp/claude-0/s/493166595728/scratchpad'
OUT_CLIPS = f'{SCR}/plat/clips_moi'       # remplace plat/clips_fr (960×540 + 384×216)
OUT_BANK = f'{SCR}/banque_moi'            # remplace banque_fr (1280×720)
LOOK = 'eq=contrast=1.04:saturation=1.08:gamma=1.02'

# les 19 emplacements utilisés par la vidéo longue (vérifié avec grep « clip: / bank: » + seg_plateforme.CLIPS)
CLIPS = ['champ', 'obby', 'tour', 'arene', 'village', 'chambre', 'cafe', 'boutique']   # 'combat', 'feu', 'neon' ne sont plus utilisés
BANK = ['gratte_ciel', 'gratte_ciel_2', 'concert_neon', 'construction', 'magasin', 'maison', 'ecole', 'arene']


def probe(f):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                        'stream=width,height,r_frame_rate:format=duration', '-of', 'json', f], capture_output=True, text=True)
    j = json.loads(r.stdout); st = j['streams'][0]
    return st['width'], st['height'], st['r_frame_rate'], float(j['format']['duration'])


def inventaire(d):
    vids = sorted(f for f in os.listdir(d) if f.lower().endswith(('.mp4', '.mov', '.mkv', '.webm', '.avi')))
    os.makedirs(f'{SCR}/gp_inv', exist_ok=True)
    for f in vids:
        w, h, r, du = probe(f'{d}/{f}')
        sheet = f'{SCR}/gp_inv/{os.path.splitext(f)[0]}.jpg'
        n = 6; step = max(du / (n + 1), 0.5)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{d}/{f}', '-vf',
                        f'fps=1/{step:.3f},scale=480:-2,tile=3x2', '-frames:v', '1', sheet])
        print(f'{f}\t{w}x{h}\t{r}\t{du:.1f} s\t{sheet}')


def extract(src, start, dur, od, w, h, crop=None):
    shutil.rmtree(od, ignore_errors=True); os.makedirs(od)
    pre = f'crop={crop},' if crop else ''          # crop après la remise à l'endroit automatique de ffmpeg
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{start}', '-t', f'{dur}', '-i', src, '-an', '-vf',
                    f'{pre}fps=30,scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},{LOOK}',
                    '-q:v', '2', f'{od}/%04d.jpg'], check=True)


def prep(only=None):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import textes
    plan = json.load(open(f'{GP}/plan.json'))
    log = []
    for slot, v in plan.items():
        if slot.startswith('_') or (only and slot not in only): continue
        if isinstance(v, dict): f, start, dur, crop = v['f'], float(v['t']), float(v.get('d', 6.0)), v.get('crop')
        else: f, start, dur, crop = v[0], float(v[1]), (float(v[2]) if len(v) > 2 else 6.0), None
        kind, n = slot.split(':')
        keep = textes.keep_fr if isinstance(v, dict) and v.get('ocr') == 'fr' else None
        if kind == 'clip':
            L = f'{OUT_CLIPS}/{n}_L'; S = f'{OUT_CLIPS}/{n}_S'
            extract(f'{GP}/{f}', start, dur, L, 960, 540, crop)
            st = textes.process(L, scale=0.5, mirror=False, log=log, keep=keep)
            shutil.rmtree(S, ignore_errors=True); os.makedirs(S)
            for x in sorted(os.listdir(L)):
                if x.endswith('.jpg'):
                    Image.open(f'{L}/{x}').resize((384, 216), Image.LANCZOS).save(f'{S}/{x}', quality=90)
        else:
            od = f'{OUT_BANK}/{n}'
            extract(f'{GP}/{f}', start, dur, od, 1280, 720, crop)
            st = textes.process(od, scale=2 / 3, mirror=False, log=log, keep=keep)
        print(slot, '←', f, start, dur, st, flush=True)
    with open(f'{SCR}/gp_textes.log', 'w') as fh:
        for x in log: fh.write('\t'.join(map(str, x)) + '\n')


def check():
    bad = []
    for n in CLIPS:
        for sfx in 'LS':
            d = f'{OUT_CLIPS}/{n}_{sfx}'
            if not (os.path.isdir(d) and len(os.listdir(d)) > 30): bad.append(d)
    for n in BANK:
        d = f'{OUT_BANK}/{n}'
        if not (os.path.isdir(d) and len(os.listdir(d)) > 30): bad.append(d)
    print('emplacements manquants :', bad or 'aucun')
    return not bad


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'inventaire': inventaire(sys.argv[2] if len(sys.argv) > 2 else GP)
    elif cmd == 'prep': prep(sys.argv[2].split(',') if len(sys.argv) > 2 else None)
    elif cmd == 'check': check()
