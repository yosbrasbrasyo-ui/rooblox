# shorts.py — les 8 Shorts découpés dans la vidéo longue (voix + animations de la vidéo), format 1080×1920
#   python3 shorts.py plan              → affiche les morceaux de chaque Short
#   python3 shorts.py rendu [n ...]     → fabrique les Shorts (tous, ou ceux demandés)
import os, sys, json, subprocess
os.environ.setdefault('TIMING', '/tmp/claude-0/s/493166595728/scratchpad/prev/timing_real.json')
from PIL import Image
import frise as F
from rbx import txt, rich, panel, paste, WHITE, GOLD, GREEN, RED

ROOT = '/home/user/rooblox'
SRC = f'{ROOT}/RENDUS/VIDEO_COMPLETE.mp4'
DEST = f'{ROOT}/SHORTS'
WORK = '/tmp/claude-0/s/493166595728/scratchpad/shorts'
AVATAR = '/root/.claude/uploads/7b536bcd-7bac-5ccf-a31e-476df304ed23/bfe990f4-18_3D_vertical_pour_shorts_fond_vert_original.mp4'
BLEND = 0.24      # fondu d'entrée de scène dans la vidéo longue : on fige la 1re image propre à la place

# (numéro, nom de fichier, titre ligne 1, titre ligne 2 [(texte, couleur)…], morceaux [(1re phrase, dernière phrase)…], source)
SHORTS = [
    (1, 'ado_16_ans_bat_fortnite', "LE JEU D'UN ADO DE 16 ANS", (('BAT ', WHITE), ('FORTNITE', GOLD)), [('01_02', '01_08')], None),
    (2, 'sur_10_dollars', 'SUR 10 $ DÉPENSÉS', (('LE CRÉATEUR TOUCHE ', WHITE), ('?', GOLD)), [('03_03', '03_13')], None),
    (3, 'monnaie_qui_perd_70', 'LA MONNAIE QUI', (('PERD ', WHITE), ('70 %', RED)), [('03_14', '03_18'), ('03_25', '03_29')], None),
    (4, 'milliards_et_en_perte', '6,8 MILLIARDS', (('ET ', WHITE), ('EN PERTE ?', RED)), [('02_18', '02_18'), ('05_03', '05_05'), ('05_09', '05_12')], None),
    (5, 'de_1000_joueurs_au_record', 'DE 1 000 JOUEURS', (('AU ', WHITE), ('RECORD DU MONDE', GOLD)), [('04_34', '04_41')], None),
    (6, 'roblox_perd_des_joueurs', 'ROBLOX', (('PERD DES ', WHITE), ('JOUEURS', RED)), [('08_11', '08_19')], None),
    (7, '200000_robux_et_0_dollar', '200 000 ROBUX', (('ET ', WHITE), ('0 $', RED), (' À 13 ANS', WHITE)), [('07_04', '07_05'), ('07_07', '07_12'), ('07_14', '07_16')],
     'Source : People Make Games (2021)'),
    (8, 'chapeau_15000_dollars', 'UN CHAPEAU', (('À ', WHITE), ('15 000 $', GOLD), (' ?', WHITE)), [('06_27', '06_28'), ('06_30', '06_38')],
     'Source : People Make Games (2021)'),
    # — série 2 : 11 Shorts de plus —
    (9, 'page_supprimee', 'LA PAGE QUE ROBLOX', (('A ', WHITE), ('SUPPRIMÉE', RED)), [('02_22', '02_22'), ('02_26', '02_31')],
     'Source : People Make Games (2021)'),
    (10, 'paye_en_jetons', 'PAYÉS EN JETONS', (('IL Y A ', WHITE), ('100 ANS', GOLD)), [('04_01', '04_07'), ('04_09', '04_11')],
     'Comparaison : People Make Games (2021)'),
    (11, 'millionnaires_roblox', 'LES MILLIONNAIRES', (('DE ', WHITE), ('ROBLOX', GOLD)), [('04_13', '04_21')], 'Source : Roblox (2026)'),
    (12, '45000_par_mois', '45 000 $ PAR MOIS', (('AVEC UN ', WHITE), ('PETIT JEU', GOLD)), [('04_22', '04_32')], 'Source : Starter Story (2025)'),
    (13, 'emil_11_ans', 'IL CRÉE SON JEU', (('À ', WHITE), ('11 ANS', GOLD)), [('06_08', '06_20')], 'Source : People Make Games (2021)'),
    (14, 'la_moitie_1500', 'LA MOITIÉ DES CRÉATEURS', (('MOINS DE ', WHITE), ('1 500 $', RED), (' PAR AN', WHITE)), [('04_16', '04_16'), ('06_02', '06_07')],
     'Source : Roblox (2026)'),
    (15, 'marche_noir', 'LE MARCHÉ NOIR', (('DES ', WHITE), ('ROBUX', GOLD)), [('07_25', '07_29')], 'Source : People Make Games (2021)'),
    (16, 'parents_28000', '28 000 $ CANADIENS', (('DÉPENSÉS À ', WHITE), ('9 ANS', RED)), [('08_01', '08_08')], 'Source : CTV News (2026)'),
    (17, 'vrai_business', 'LE VRAI BUSINESS', (('DE ', WHITE), ('ROBLOX', GOLD)), [('09_01', '09_09')], None),
    (18, 'pas_un_jeu', "ROBLOX N'EST PAS", (('UN ', WHITE), ('JEU', RED)), [('02_07', '02_16')], None),
    (19, 'compte_pirate', 'COMPTE PIRATÉ', (('ET JEU ', WHITE), ('SUPPRIMÉ', RED)), [('07_14', '07_24')], 'Source : People Make Games (2021)'),
]

def insert_windows():
    w, acc = [], 0.0
    for a, n, d in F.INSERTS:
        w.append((a + acc, a + acc + d)); acc += d
    return w

def piece(k0, k1):
    """morceau (début, fin) en temps de la vidéo finale, de la phrase k0 à la phrase k1 incluse"""
    a = F.omap(F.TS[k0])
    i1 = F.IDS.index(k1)
    end = F.omap(F.TE[k1]) + 0.45
    if i1 + 1 < len(F.IDS):
        end = min(end, F.omap(F.TS[F.IDS[i1 + 1]]) - 0.02)
    for x, y in insert_windows():          # jamais à cheval sur une intro / un chapitre
        if a < x < end: end = x
    return round(a, 3), round(end, 3)

def plan():
    for n, name, l1, l2, parts, src in SHORTS:
        ps = [piece(*p) for p in parts]
        tot = sum(b - a for a, b in ps)
        print(f'#{n} {name:28s} {tot:5.1f} s  ' + '  '.join(f'{a:.2f}→{b:.2f}' for a, b in ps))

def overlay_png(l1, l2, src, path):
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    # pastille ROBLOX
    paste(im, panel(250, 64, top=(255, 90, 90), bot=(205, 30, 40), r=20, lip=6), 540, 236)
    paste(im, txt('ROBLOX', WHITE, 'lucky', 40), 540, 232)
    # titre (2 lignes, gros)
    t1 = txt(l1, WHITE, 'lucky', 104)
    t2 = rich(l2, 'lucky', 104)
    for t, y in ((t1, 360), (t2, 478)):
        sc = min(1.0, 1000 / t.width)
        paste(im, t, 540, y, scale=sc)
    # bas : appel vers la vidéo complète (hors des boutons YouTube à droite)
    paste(im, panel(470, 150, top=(255, 232, 100), bot=(250, 165, 20), r=30, lip=12), 700, 1352)
    paste(im, txt('VIDÉO COMPLÈTE', WHITE, 'lucky', 50), 700, 1318)
    paste(im, txt('SUR LA CHAÎNE', WHITE, 'lucky', 50), 700, 1378)
    paste(im, txt('@Redpoull', WHITE, 'lucky', 44), 700, 1478)
    if src:
        paste(im, txt(src, (225, 232, 245), 'fred', 30, wght=650, sw=3), 540, 1222)
    im.save(path)

def run(cmd):
    subprocess.run(cmd, check=True)

def render(n):
    _, name, l1, l2, parts, src = [s for s in SHORTS if s[0] == n][0]
    os.makedirs(WORK, exist_ok=True); os.makedirs(DEST, exist_ok=True)
    segs = []
    for i, p in enumerate(parts):
        a, b = piece(*p)
        seg = f'{WORK}/s{n}_{i}.mp4'
        d = b - a
        # image : on saute le fondu d'entrée (on fige la 1re image propre) ; son : intact, avec micro-fondus
        run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-t', f'{d:.3f}', '-i', SRC,
             '-filter_complex',
             f'[0:v]trim=start={BLEND},setpts=PTS-STARTPTS,tpad=start_duration={BLEND}:start_mode=clone,fps=30[v];'
             f'[0:a]afade=t=in:d=0.03,afade=t=out:st={d - 0.06:.3f}:d=0.06[a]',
             '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-c:a', 'pcm_s16le', '-ar', '48000', seg])
        segs.append(seg)
    lst = f'{WORK}/s{n}.txt'
    open(lst, 'w').write(''.join(f"file '{s}'\n" for s in segs))
    cat = f'{WORK}/s{n}_cat.mkv'
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', cat])
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', cat],
                               capture_output=True, text=True).stdout)
    png = f'{WORK}/s{n}_over.png'
    overlay_png(l1, l2, src, png)
    # son : −14 LUFS, crête < −1,5 dBTP (deux passes)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', cat, '-vn', '-af', 'loudnorm=I=-14:TP=-1.6:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    js = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
    ln = (f"loudnorm=I=-14:TP=-1.6:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
          f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    out = f'{DEST}/SHORT_{n}_{name}.mp4'
    fc = (
        '[0:v]split[a][b];'
        '[a]scale=-2:1920,crop=1080:1920,boxblur=28:2,eq=brightness=-0.22:saturation=0.8[bg];'
        '[b]scale=1080:-2[fg];'
        '[bg][fg]overlay=0:580[v1];'
        # avatar fond vert, en boucle, en bas à gauche
        '[2:v]fps=30,chromakey=0x00ff00:0.16:0.08,despill=type=green,scale=-2:720[av];'
        '[v1][av]overlay=40:1200:shortest=1[v2];'
        '[v2][1:v]overlay=0:0,format=yuv420p[v]'
    )
    run(['ffmpeg', '-v', 'error', '-y', '-i', cat, '-loop', '1', '-i', png, '-stream_loop', '-1', '-i', AVATAR,
         '-filter_complex', fc, '-map', '[v]', '-map', '0:a', '-af', ln, '-t', f'{dur:.3f}',
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
         '-movflags', '+faststart', out])
    print('ok', out, round(dur, 1), 's')

if __name__ == '__main__':
    if sys.argv[1] == 'plan': plan()
    else:
        ns = [int(x) for x in sys.argv[2:]] or [s[0] for s in SHORTS]
        for n in ns: render(n)
