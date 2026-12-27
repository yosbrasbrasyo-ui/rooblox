# align.py — aligne le texte du script sur les mots reconnus par Whisper (horodatage par mot)
import re, json, difflib, sys
from num2words import num2words

def _num_tokens(s):
    out = []
    for part in re.findall(r'\d+(?:[.,]\d+)?|[.,]\d+', s):
        if part[0] in ',.':
            dec = part[1:]
            out += ['virgule'] + (sum(([num2words(int(c), lang='fr')] for c in dec), []) if dec.startswith('0') else [num2words(int(dec), lang='fr')])
            continue
        if ',' in part or '.' in part:
            a, b = re.split(r'[.,]', part)
            out += [num2words(int(a), lang='fr'), 'virgule'] + (sum(([num2words(int(c), lang='fr')] for c in b), []) if b.startswith('0') else [num2words(int(b), lang='fr')])
        else:
            out.append(num2words(int(part), lang='fr'))
    return ' '.join(out)

def toks(text):
    text = text.lower().replace('’', "'")
    text = re.sub(r'\d+(?:[.,]\d+)?|[.,]\d+', lambda m: ' ' + _num_tokens(m.group(0)) + ' ', text)
    return re.findall(r"[a-zà-ÿœæç]+", text)

def align(script_text, words):
    """words : [[mot, début, fin], ...] → liste (token_script, début, fin) pour chaque token du script."""
    st = toks(script_text)
    wt, wtime = [], []
    for w, a, b in words:
        for tk in toks(w):
            wt.append(tk); wtime.append((a, b))
    sm = difflib.SequenceMatcher(None, st, wt, autojunk=False)
    m = [None] * len(st)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            m[blk.a + k] = wtime[blk.b + k]
    # interpolation des tokens non trouvés
    known = [i for i, v in enumerate(m) if v]
    for i in range(len(st)):
        if m[i] is None:
            prv = max([k for k in known if k < i], default=None)
            nxt = min([k for k in known if k > i], default=None)
            if prv is None and nxt is None: m[i] = (0, 0)
            elif prv is None: m[i] = (m[nxt][0], m[nxt][0])
            elif nxt is None: m[i] = (m[prv][1], m[prv][1])
            else:
                f = (i - prv) / (nxt - prv)
                t = m[prv][1] + f * (m[nxt][0] - m[prv][1]); m[i] = (t, t)
    ratio = sum(1 for v in m if v) and len(known) / len(st)
    return st, m, ratio

def find(st, phrase, start=0):
    p = toks(phrase)
    for i in range(start, len(st) - len(p) + 1):
        if st[i:i + len(p)] == p: return i
    raise ValueError('introuvable : ' + phrase)
