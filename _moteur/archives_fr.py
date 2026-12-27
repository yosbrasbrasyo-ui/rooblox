# archives_fr.py — extraits du domaine public mis en français : chaque panneau anglais est suivi image par image
# (le film tremble un peu) puis recouvert de la même couleur et réécrit en français.
import os, sys, shutil
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rbx import font

EP = '/tmp/claude-0/s/493166595728/scratchpad/archives/ep'
OUTD = '/tmp/claude-0/s/493166595728/scratchpad/archives/ep_fr'

# nom : (dossier source, première image, [ (image de référence, boîte du panneau, boîte à repeindre, lignes, couleur du texte, police) ])
JOBS = {
    'argent': ('clip0', 0, []),
    'vol': ('clip3', 0, []),
    'paye': ('clip1', 2, [(118, (486, 422, 760, 500), (497, 437, 746, 489), ['CAISSE DE PAIE'], (95, 52, 30), 'lilita'),
                          (118, (160, 58, 368, 122), (200, 74, 340, 112), ['SORTIE'], (225, 228, 200), 'lilita')]),
    'profits': ('clip4', 0, [(40, (370, 488, 662, 612), (383, 503, 648, 600), ['RÉINVESTIR', 'LES PROFITS'], (30, 40, 95), 'lilita')]),
}

def gray(im): return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2GRAY)

def locate(g, tpl, box, search=70):
    x0, y0, x1, y1 = box
    best = (-1, 0, 0, 1.0)
    for sc in (0.96, 0.98, 1.0, 1.02, 1.04):
        t = cv2.resize(tpl, None, fx=sc, fy=sc) if sc != 1.0 else tpl
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        ax, ay = int(max(0, cx - t.shape[1] / 2 - search)), int(max(0, cy - t.shape[0] / 2 - search))
        bx, by = int(min(g.shape[1], cx + t.shape[1] / 2 + search)), int(min(g.shape[0], cy + t.shape[0] / 2 + search))
        win = g[ay:by, ax:bx]
        if win.shape[0] < t.shape[0] or win.shape[1] < t.shape[1]: continue
        r = cv2.matchTemplate(win, t, cv2.TM_CCOEFF_NORMED)
        _, mv, _, ml = cv2.minMaxLoc(r)
        if mv > best[0]:
            nx, ny = ax + ml[0], ay + ml[1]
            best = (mv, nx + t.shape[1] / 2 - cx, ny + t.shape[0] / 2 - cy, sc)
    return best

def paint(im, fill_box, lines, col, fname, dx, dy, sc):
    x0, y0, x1, y1 = fill_box
    cx, cy = (x0 + x1) / 2 + dx, (y0 + y1) / 2 + dy
    w, h = (x1 - x0) * sc, (y1 - y0) * sc
    bx = (int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))
    a = np.asarray(im)
    reg = a[bx[1]:bx[3], bx[0]:bx[2]].reshape(-1, 3)
    lum = reg.mean(1)
    bg = tuple(int(v) for v in np.median(reg[lum >= np.percentile(lum, 60)], axis=0))
    d = ImageDraw.Draw(im)
    d.rectangle(bx, fill=bg)
    n = len(lines)
    lh = h / n
    for i, ln in enumerate(lines):
        size = lh * 0.82
        while size > 8:
            f = font(fname, size)
            if f.getlength(ln) <= w * 0.94: break
            size *= 0.94
        d.text((cx, cy - h / 2 + lh * (i + 0.5)), ln, font=font(fname, size), anchor='mm', fill=col)
    return im

def run():
    for name, (src, first, patches) in JOBS.items():
        od = f'{OUTD}/{name}'
        shutil.rmtree(od, ignore_errors=True); os.makedirs(od)
        fs = sorted(os.listdir(f'{EP}/{src}'))
        tpls = []
        for ref, box, fill, lines, col, fn in patches:
            g = gray(Image.open(f'{EP}/{src}/{fs[ref]}').convert('RGB'))
            tpls.append(g[box[1]:box[3], box[0]:box[2]])
        scores = []
        for i, f in enumerate(fs[first:]):
            im = Image.open(f'{EP}/{src}/{f}').convert('RGB')
            g = gray(im)
            for (ref, box, fill, lines, col, fn), tpl in zip(patches, tpls):
                mv, dx, dy, sc = locate(g, tpl, box)
                scores.append(mv)
                paint(im, fill, lines, col, fn, dx, dy, sc)
            im.save(f'{od}/{i + 1:04d}.jpg', quality=93)
        print(name, len(fs) - first, 'images', 'score min %.2f' % min(scores) if scores else '')

if __name__ == '__main__':
    run()
