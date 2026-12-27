# frise.py — la frise complète de la vidéo longue
# Trois horloges :
#   voix   : temps dans le mp3 ElevenLabs (829,65 s)
#   récit  : temps des animations = voix + silences ajoutés (révélations, fins de séquence)
#   sortie : temps de la vidéo finale = récit + inserts (intros, cartes de chapitre, outro)
import os, json, glob

HERE = os.path.dirname(os.path.abspath(__file__))
_B = json.load(open(f'{HERE}/data/beats_voix.json'))
VOICE = _B['src']
BEATS = {b['id']: b for b in _B['beats']}
IDS = [b['id'] for b in _B['beats']]
VOICE_END = BEATS[IDS[-1]]['to']

U = '/root/.claude/uploads/7b536bcd-7bac-5ccf-a31e-476df304ed23'
PACK = {
    'INTRO_1': glob.glob(f'{U}/*VERT_INTRO_1_bienvenue_8s_AVEC_MUSIQUE.mp4')[0],
    'INTRO_3': glob.glob(f'{U}/*VERT_INTRO_3_mode_enquete_8s_AVEC_MUSIQUE.mp4')[0],
    'INTRO_2': glob.glob(f'{U}/*VERT_INTRO_2_abonne_5s_AVEC_MUSIQUE.mp4')[0],
    'OUTRO': '/mnt/user-data/uploads/77885b5c-336f-4d41-9349-ffed9a84b66d/VERT_OUTRO_31s_AVEC_MUSIQUE.mp4',
}
# inserts raccourcis pour le rythme : (départ dans le fichier, durée gardée)
#   INTRO_1 : « Bienvenue sur Redpoull » seul, coupé avant le bouton « S'abonner » (pas d'appel à l'abonnement avant 5:00)
#   INTRO_3 : la montée en puissance + « MODE ENQUÊTE ACTIVÉ »
#   INTRO_2 : « ABONNÉ ! BIENVENUE DANS LA TEAM »
PACK_IN = {'INTRO_1': 0.0, 'INTRO_3': 4.0, 'INTRO_2': 1.0, 'OUTRO': 0.0}
PACK_DUR = {'INTRO_1': 2.15, 'INTRO_3': 4.3, 'INTRO_2': 4.4, 'OUTRO': 29.5}   # fin ramenée sous 30 s (écran fixe 17 → 29,5 s)
CHAP_DUR = 1.6

# silences ajoutés dans la voix (temps voix, durée) : la scène continue, la voix se tait
HOLDS = [
    (BEATS['02_01']['ss'], 0.7),      # la réaction « choc » finit avant l'intro
    (182.885, 0.3),                   # … ça donne [prix à l'écran tout de suite, petit temps] deux dollars et treize centimes
    (BEATS['04_19']['ss'], 0.8),      # et les dix plus gros… [silence] 65,7 millions
    (BEATS['07_12']['ss'], 0.9),      # devient… [silence] zéro
    (VOICE_END, 0.8),                 # fin avant l'outro
]

def vmap(v):
    """temps voix → temps récit"""
    return v + sum(d for a, d in HOLDS if a <= v + 1e-6)

TS = {k: vmap(BEATS[k]['ss']) for k in IDS}           # début de chaque phrase (récit)
TE = {k: vmap(BEATS[k]['to']) for k in IDS}           # fin de chaque phrase (récit)
STORY_END = vmap(VOICE_END) + 0.0

def cue(k, frag, off=0.0):
    """instant (récit) où le mot qui commence par frag est prononcé dans la phrase k"""
    b = BEATS[k]
    for w, rt in b['words']:
        if w.startswith(frag):
            return vmap(b['ss'] + rt) + off
    return TS[k] + off

def D(k): return TE[k] - TS[k]

# inserts : (instant récit, nom, durée). Même instant : dans l'ordre de la liste.
INSERTS = [
    (TS['02_01'], 'INTRO_1', PACK_DUR['INTRO_1']),
    (TS['02_06'], 'CHAP_1', CHAP_DUR),
    (TS['03_01'], 'INTRO_3', PACK_DUR['INTRO_3']),
    (TS['06_01'], 'INTRO_2', PACK_DUR['INTRO_2']),
    (TS['06_01'], 'CHAP_2', CHAP_DUR),
    (STORY_END, 'OUTRO', PACK_DUR['OUTRO']),
]

def omap(s):
    """temps récit → temps sortie"""
    return s + sum(d for a, _, d in INSERTS if a <= s + 1e-6)

OUT_END = omap(STORY_END)

def locate(o):
    """temps sortie → ('story', s) ou ('insert', nom, temps local)"""
    acc = 0.0
    for a, name, d in INSERTS:
        start = a + acc
        if o < start:
            return ('story', o - acc)
        if o < start + d:
            return ('insert', name, o - start)
        acc += d
    return ('story', o - acc)

# sections (récit) : qui dessine quoi
SECTIONS = [
    ('A', 0.0, TS['02_01']),              # accroche (preview.frame_A)
    ('B', TS['02_01'], TS['02_06']),      # programme en 3 quêtes (preview.frame_B)
    ('P', TS['02_06'], TS['02_21']),      # plateforme, rythme rapide (seg_plateforme)
    ('N', TS['02_21'], TS['03_01']),      # nouvelles scènes
    ('C', TS['03_01'], TS['03_14']),      # le calcul (preview.frame_B)
    ('N', TS['03_14'], STORY_END + 0.01), # nouvelles scènes jusqu'à la fin
]

PART2 = TS['06_01']    # à partir d'ici : mode nuit

def section(s):
    for name, a, b in SECTIONS:
        if a <= s < b: return name
    return 'N'

if __name__ == '__main__':
    def mmss(x): return f'{int(x // 60)}:{x % 60:05.2f}'
    print('fin voix', VOICE_END, '| fin récit', round(STORY_END, 2), '| fin sortie', round(OUT_END, 2), mmss(OUT_END))
    for a, n, d in INSERTS:
        print(f'{n:8s} récit {a:7.2f}  sortie {mmss(omap(a) - d)} → {mmss(omap(a))}')
    for k in ['02_06', '02_21', '03_01', '03_11', '04_01', '05_01', '05_13', '06_01', '07_01', '08_01', '09_01', '09_12']:
        print(k, 'sortie', mmss(omap(TS[k])))
