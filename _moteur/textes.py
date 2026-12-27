"""Passe automatique sur les plans de jeu (déjà en miroir) :
- tout texte détecté est EFFACÉ (pseudos, noms de jeux, noms d'objets, chiffres de dégâts, étiquettes « Source »…)
- sauf les mots d'interface d'un dictionnaire fermé, réécrits en français à la même place (rien d'inventé).
La lecture se fait sur l'image remise à l'endroit, les positions sont reconverties dans l'image miroir.
"""
import os, re, json
import numpy as np
import cv2
from multiprocessing import Pool
from PIL import Image, ImageOps, ImageDraw
from rbx import font

UI = {
    'shop': 'Boutique', 'items': 'Objets', 'inventory': 'Inventaire', 'cash': 'Argent', 'buycash': "Acheter de l'argent",
    'passes': 'Pass', 'view': 'Voir', 'skipstage': "Passer l'étape", 'removehats': 'Enlever les chapeaux',
    'clickhere': 'Clique ici', 'superspeed': 'Super vitesse', 'swap': 'Échanger', 'invite': 'Inviter',
    'music': 'Musique', 'musicoff': 'Musique : non', 'musicon': 'Musique : oui', 'teleport': 'Téléport', 'pets': 'Animaux',
    'codes': 'Codes', 'settings': 'Paramètres', 'play': 'Jouer', 'sell': 'Vendre', 'upgrade': 'Améliorer',
    'range': 'Portée', 'damage': 'Dégâts', 'workout': 'Entraînement', 'dropitem': 'Lâcher', 'online': 'En ligne',
    'friends': 'Amis', 'emotes': 'Émotes', 'profile': 'Profil', 'nothanks': 'Non merci', 'starterpack': 'Pack de départ',
    'onetimeoffer': 'Offre unique', 'killstreak': 'Série', 'health': 'Vie', 'coins': 'Pièces', 'gems': 'Gemmes',
    'rebirths': 'Renaissances', 'rebirth': 'Renaissance', 'strength': 'Force', 'gamepassstore': 'Boutique de pass',
    'store': 'Magasin', 'dance': 'Danse', 'sprint': 'Sprint', 'vip': 'VIP', 'youwin': 'Gagné !',
    'roundstartingin': 'La manche commence dans', 'timeleft': 'Temps restant', 'enemiesleft': 'Ennemis restants',
    'wavesuntilboss': 'Vagues avant le boss', 'version': 'Version', 'speedrun': 'Course chrono', 'exit': 'Sortie',
    'back': 'Retour', 'close': 'Fermer', 'buy': 'Acheter', 'free': 'Gratuit', 'owned': 'Possédé', 'equip': 'Équiper',
    'equipped': 'Équipé', 'loading': 'Chargement', 'leaderboard': 'Classement', 'quests': 'Quêtes', 'daily': 'Quotidien',
}
NUM = {'wave': 'VAGUE', 'level': 'NIVEAU', 'lvl': 'NIV', 'exp': 'XP', 'timeleft': 'Temps restant',
       'enemiesleft': 'Ennemis restants', 'wavesuntilboss': 'Vagues avant le boss'}


def norm(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())


FR_KEEP = {norm(v) for v in UI.values()} | {norm(v) for v in NUM.values()}   # interface déjà en français : on garde

def translate(text, conf):
    n = norm(text)
    if not n: return None
    if n in UI and conf >= 0.75: return UI[n]
    m = re.match(r'^([a-z]+?)(\d{1,6})$', n)
    if m and m.group(1) in NUM and conf >= 0.85:
        return f'{NUM[m.group(1)]} : {m.group(2)}'
    return None


_OCR = None


def _ocr_one(args):
    path, scale, mirror = (args + (True,))[:3]
    global _OCR
    if _OCR is None:
        from rapidocr_onnxruntime import RapidOCR
        _OCR = RapidOCR(intra_op_num_threads=1, inter_op_num_threads=1)
    im = Image.open(path).convert('RGB')
    w = im.width
    small = im.resize((int(im.width / scale), int(im.height / scale))) if scale != 1 else im
    res, _ = _OCR(np.asarray(ImageOps.mirror(small) if mirror else small))
    out = []
    for box, text, conf in res or []:
        pts = np.array(box, dtype=np.float32) * scale
        if mirror: pts[:, 0] = w - pts[:, 0]            # retour dans l'image miroir
        x0, y0 = pts.min(axis=0); x1, y1 = pts.max(axis=0)
        out.append([float(x0), float(y0), float(x1), float(y1), text, float(conf)])
    return out


def overlaps(b, prot, margin=4):
    for p in prot:
        if b[0] < p[2] + margin and b[2] > p[0] - margin and b[1] < p[3] + margin and b[3] > p[1] - margin:
            return True
    return False


def draw_fr(im, b, text):
    x0, y0, x1, y1 = b
    h, w = y1 - y0, x1 - x0
    size = h * 0.85
    while size > 7:
        f = font('fred', size, 650)
        if f.getlength(text) <= max(w * 1.15, h * 2): break
        size *= 0.92
    f = font('fred', size, 650)
    ImageDraw.Draw(im).text(((x0 + x1) / 2, (y0 + y1) / 2), text, font=f, fill=(255, 255, 255), anchor='mm',
                            stroke_width=max(1, int(size * 0.12)), stroke_fill=(25, 25, 30))


_EN = re.compile(r"(?i)\b(order|new|is on now|skip|tutorial|the|your|you|shop|tip|improve|building|power)\b")


def keep_fr(text, conf):
    """Jeu déjà en français : on garde l'interface, on efface les pseudos (lettres + chiffres) et l'anglais."""
    t = text.replace(' ', '')
    if re.search(r'[A-Za-z]{2,}\d{2,}|\d{2,}[A-Za-z]{3,}', t): return False
    if re.search(r'(?i)coiffurede|lucie', t): return False
    if _EN.search(text): return False
    return True


def process(od, protect=(), scale=1.0, workers=4, log=None, mirror=True, keep=None):
    """Efface / traduit les textes de tous les JPEG de od (en place). protect : zones déjà traitées à la main."""
    files = sorted(f for f in os.listdir(od) if f.endswith('.jpg'))
    with Pool(workers) as p:
        dets = p.map(_ocr_one, [(f'{od}/{f}', scale, mirror) for f in files], chunksize=4)
    stats = {'efface': 0, 'traduit': 0}
    for i, f in enumerate(files):
        im = Image.open(f'{od}/{f}').convert('RGB')
        a = np.asarray(im).copy()
        mask = np.zeros(a.shape[:2], np.uint8)
        fr_items = []
        for j in range(max(0, i - 2), min(len(files), i + 3)):        # voisins : pas de clignotement
            for x0, y0, x1, y1, text, conf in dets[j]:
                b = (x0, y0, x1, y1)
                if overlaps(b, protect): continue
                if not mirror and norm(text) in FR_KEEP and conf >= 0.8: continue   # mot d'interface déjà en français
                if keep is not None and keep(text, conf): continue
                pad = max(3, int((y1 - y0) * 0.25))
                cv2.rectangle(mask, (int(x0) - pad, int(y0) - pad), (int(x1) + pad, int(y1) + pad), 255, -1)
                tr = translate(text, conf)
                if tr and abs(j - i) <= 1 and not any(abs(b[0] - c[0][0]) + abs(b[1] - c[0][1]) < 12 for c in fr_items):
                    fr_items.append((b, tr))
                if j == i:
                    stats['traduit' if tr else 'efface'] += 1
                    if log is not None: log.append((f, text, tr))
        if mask.any():
            a = cv2.inpaint(a, mask, 5, cv2.INPAINT_TELEA)
        im = Image.fromarray(a)
        for b, tr in fr_items: draw_fr(im, b, tr)
        im.save(f'{od}/{f}', quality=92)
    return stats
