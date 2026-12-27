"""Banque des plus belles scènes de jeu (vidéos d'inspiration), au look de la chaîne.

Chaque scène : miroir + zoom 8 % + filtre cinéma léger (LOOK), sans son.
Sorties : BANQUE_SCENES/NN_nom.mp4 (plans propres, prêts pour le montage)
          APERCUS/APERCU_4_banque_scenes.mp4 (bobine numérotée pour choisir).
Exclus d'office : visages réels, caméras de streamers, vrais enfants, PMG2 10:01–19:40, vidéo RICH.
"""
import os, sys, subprocess
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rbx import font, bg_frame, W, H
from scenes_mine import VIDS, INTERDIT

ROOT = '/home/user/rooblox'
LOOK = ('hflip,crop=iw/1.08:ih/1.08,scale=1920:1080:flags=lanczos,'
        'eq=contrast=1.07:saturation=0.88:brightness=-0.015,'
        'colorbalance=rs=-0.04:bs=0.05:rh=0.05:bh=-0.04,vignette=angle=PI/6,noise=alls=5:allf=t')

# (nom de fichier, source, début, durée, titre affiché, crédit du créateur)
SCENES = [
    ('concert_neon', 'PMG2', 1923.0, 4.5, 'Concert géant dans Roblox', 'LIL NAS X'),
    ('gratte_ciel', 'PMG1', 1057.0, 4.0, 'Funambule entre deux gratte-ciel', 'ItsFunneh'),
    ('gratte_ciel_2', 'PMG1', 1063.0, 3.0, 'Funambule (2e plan)', 'ItsFunneh'),
    ('arcade_neon', 'PMG1', 190.0, 4.0, "Salle d'arcade néon", 'Biggs'),
    ('arcade_neon_2', 'PMG1', 195.6, 2.4, "Salle d'arcade (2e plan)", 'Biggs'),
    ('obby_arc_en_ciel', 'PMG1', 1118.4, 3.0, 'Obby arc-en-ciel', 'GamingWithJen'),
    ('combat_anime', 'PMG2', 498.0, 3.6, 'Combat style manga', 'MAYRUSHART'),
    ('combat_lave', 'PMG1', 7.0, 4.5, 'Combat dans la lave', 'iBeMaine'),
    ('boss_foret', 'PMG1', 899.5, 4.0, 'Boss de la forêt', 'PastelAura'),
    ('village', 'PMG1', 1165.0, 3.0, 'Village à défendre', 'Noclypso'),
    ('ecole', 'PMG1', 909.6, 3.0, 'École (jeu de rôle)', 'ItsFunneh'),
    ('construction', 'PMG1', 1160.4, 3.6, "Construction d'une maison", 'PeetahBread'),
    ('arene', 'PMG1', 1108.6, 3.5, 'Arène de combat', 'KonekoKitten'),
    ('magasin', 'PMG1', 12.2, 3.5, 'Magasin (jeu de gestion)', 'Phoeberry'),
    ('tour_obby', 'PMG2', 2004.0, 3.5, "Tour d'obby", 'People Make Games'),
    ('brookhaven', 'PMG2', 224.2, 3.5, 'Maison de Brookhaven', "LET'S DO THIS GAMING"),
    ('zombies_rue', 'PMG1', 1266.6, 3.0, 'Défense contre les zombies', 'Tofuu'),
    ('zombies_fps', 'PMG1', 23.6, 3.0, 'Zombies à la première personne', 'ItsFunneh'),
    ('simulateur_force', 'PMG2', 2026.0, 3.0, 'Simulateur de force', 'People Make Games'),
    ('maison', 'PMG1', 180.4, 3.0, 'Maison (jeu de rôle)', 'Amberry'),
]


def overlay(n, title, credit, path):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f1, f2 = font('lucky', 46), font('fred', 30, 600)
    tw = f1.getlength(title)
    # bandeau titre (couvre aussi l'étiquette « Source » passée à gauche par le miroir)
    d.rounded_rectangle((-20, -20, 150 + tw + 40, 96), radius=22, fill=(20, 24, 38, 235))
    d.ellipse((22, 12, 98, 88), fill=(255, 200, 40))
    d.text((60, 52), str(n), font=font('lucky', 44), fill=(40, 30, 10), anchor='mm')
    d.text((124, 54), title.upper(), font=f1, fill=(255, 255, 255), anchor='lm')
    # crédit en bas à droite (couvre l'étiquette « YouTube | … » passée à droite par le miroir)
    c = 'Images : ' + credit
    cw = f2.getlength(c)
    d.rounded_rectangle((W - cw - 60, H - 74, W + 20, H + 20), radius=18, fill=(20, 24, 38, 225))
    d.text((W - 30, H - 36), c, font=f2, fill=(235, 240, 250), anchor='rm')
    im.save(path)


def card(path, sub):
    im = bg_frame(3.0).convert('RGB')
    d = ImageDraw.Draw(im)
    d.text((W / 2, 430), 'BANQUE DE SCÈNES', font=font('lucky', 150), fill=(255, 255, 255), anchor='mm',
           stroke_width=10, stroke_fill=(25, 30, 45))
    d.text((W / 2, 590), sub, font=font('lucky', 64), fill=(255, 215, 60), anchor='mm', stroke_width=7, stroke_fill=(25, 30, 45))
    im.save(path)


if __name__ == '__main__':
    tmp = sys.argv[1]; os.makedirs(tmp, exist_ok=True)
    bank = f'{ROOT}/BANQUE_SCENES'; os.makedirs(bank, exist_ok=True)
    parts = []
    card(f'{tmp}/carte.png', f'{len(SCENES)} PLANS DE JEU · À TOI DE CHOISIR')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-t', '2.0', '-i', f'{tmp}/carte.png', '-vf', 'fps=30,format=yuv420p',
                    '-c:v', 'libx264', '-crf', '20', f'{tmp}/p000.mp4'], check=True)
    parts.append(f'{tmp}/p000.mp4')
    for n, (name, src, t, dur, title, credit) in enumerate(SCENES, 1):
        assert not any(t < y and t + dur > x for x, y in INTERDIT.get(src, [])), name
        clean = f'{bank}/{n:02d}_{name}.mp4'
        if not os.path.exists(clean):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-t', str(dur), '-i', VIDS[src], '-an',
                            '-vf', 'fps=30,' + LOOK + ',format=yuv420p', '-c:v', 'libx264', '-crf', '19', clean], check=True)
        overlay(n, title, credit, f'{tmp}/ov{n:02d}.png')
        out = f'{tmp}/p{n:03d}.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', clean, '-i', f'{tmp}/ov{n:02d}.png',
                        '-filter_complex', '[0:v][1:v]overlay=0:0,format=yuv420p', '-c:v', 'libx264', '-crf', '20', out], check=True)
        parts.append(out)
        print(n, name, flush=True)
    with open(f'{tmp}/list.txt', 'w') as f:
        for p in parts: f.write(f"file '{p}'\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/list.txt',
                    '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest', '-c:v', 'copy', '-c:a', 'aac',
                    f'{ROOT}/APERCUS/APERCU_4_banque_scenes.mp4'], check=True)
    print('ok')
