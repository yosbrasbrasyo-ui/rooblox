# sfx.py — effets sonores synthétisés (aucun extrait externe). Crêtes à −6 dBFS au maximum.
import numpy as np

SR = 48000
_rng = np.random.default_rng(7)

def _env(n, a=0.01, r=0.2):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / max(r, 1e-4))
    return e

def _lp(x, fc):
    """Filtre passe-bas à un pôle, avec une fréquence de coupure fixe ou variable (tableau)."""
    fc = np.broadcast_to(np.asarray(fc, dtype=np.float64), x.shape)
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc = (1 - a[i]) * x[i] + a[i] * acc
        y[i] = acc
    return y

def norm(x, peak_db=-6.0):
    m = np.max(np.abs(x)) + 1e-9
    return x / m * (10 ** (peak_db / 20))

def whoosh(d=0.5, peak=-9):
    n = int(SR * d); t = np.arange(n) / n
    noise = _rng.standard_normal(n)
    fc = 300 + 5200 * np.sin(np.pi * t) ** 2
    y = _lp(noise, fc) - _lp(noise, fc * 0.25)
    y *= np.sin(np.pi * t) ** 1.6
    return norm(y, peak)

def pop(peak=-10, f0=520, f1=1100, d=0.09):
    n = int(SR * d); t = np.arange(n) / SR
    f = f0 + (f1 - f0) * (t / d)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) * _env(n, 0.002, 0.03)
    return norm(y, peak)

def click(peak=-12):
    n = int(SR * 0.03)
    y = _rng.standard_normal(n) * _env(n, 0.0005, 0.004) + 0.6 * np.sin(2 * np.pi * 2400 * np.arange(n) / SR) * _env(n, 0.0005, 0.006)
    return norm(y, peak)

def tick(peak=-20):
    n = int(SR * 0.012)
    y = np.sin(2 * np.pi * 3200 * np.arange(n) / SR) * _env(n, 0.0003, 0.003)
    return norm(y, peak)

def coin(peak=-11):
    a = np.sin(2 * np.pi * 1318 * np.arange(int(SR * 0.07)) / SR) * _env(int(SR * 0.07), 0.002, 0.05)
    n = int(SR * 0.35)
    b = np.sin(2 * np.pi * 1975 * np.arange(n) / SR) * _env(n, 0.002, 0.12)
    b += 0.3 * np.sin(2 * np.pi * 3950 * np.arange(n) / SR) * _env(n, 0.002, 0.05)
    return norm(np.concatenate([a, b]), peak)

def impact(peak=-6, d=0.9):
    n = int(SR * d); t = np.arange(n) / SR
    f = 95 * np.exp(-t * 6) + 42
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.2)
    hit = _lp(_rng.standard_normal(n), 2500) * np.exp(-t * 40) * 0.8
    return norm(body + hit, peak)

def stamp(peak=-7):
    n = int(SR * 0.35); t = np.arange(n) / SR
    thud = np.sin(2 * np.pi * (70 + 40 * np.exp(-t * 30)) * t) * np.exp(-t * 14)
    slap = _lp(_rng.standard_normal(n), 3500) * np.exp(-t * 55)
    return norm(thud + 0.9 * slap, peak)

def riser(d=1.6, peak=-12):
    n = int(SR * d); t = np.arange(n) / n
    f = 180 + 900 * t ** 2
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.35
    noise = _lp(_rng.standard_normal(n), 400 + 5000 * t) * 0.8
    y = (tone + noise) * t ** 2.2
    y[-int(SR * 0.02):] *= np.linspace(1, 0, int(SR * 0.02))
    return norm(y, peak)

def flash(peak=-14):
    n = int(SR * 0.25); t = np.arange(n) / SR
    y = _lp(_rng.standard_normal(n), 9000) * np.exp(-t * 18)
    return norm(y, peak)

def scratch(peak=-10):
    """arrêt net « disque rayé » (pour « Mais attends »)"""
    n = int(SR * 0.42); t = np.arange(n) / SR
    f = 900 * np.exp(-t * 7) + 60 + 300 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5)
    saw = 2 * ((np.cumsum(f) / SR) % 1.0) - 1
    y = _lp(saw + 0.5 * _rng.standard_normal(n), 2500 * np.exp(-t * 4) + 200) * _env(n, 0.003, 0.25)
    return norm(y, peak)

def ding(peak=-13):
    """notification (achat sur tablette)"""
    n = int(SR * 0.45); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * 1568 * t) * np.exp(-t * 9) + 0.7 * np.sin(2 * np.pi * 2093 * np.maximum(0, t - 0.08)) * np.exp(-np.maximum(0, t - 0.08) * 8) * (t > 0.08)
    return norm(y, peak)

def buzz(peak=-14):
    """« raté » : son grave et sec"""
    n = int(SR * 0.38); t = np.arange(n) / SR
    sq = np.sign(np.sin(2 * np.pi * 98 * t)) + 0.5 * np.sign(np.sin(2 * np.pi * 103 * t))
    return norm(_lp(sq, 1400) * _env(n, 0.005, 0.3), peak)

def glitch(peak=-15):
    n = int(SR * 0.3)
    y = _rng.standard_normal(n)
    gate = np.repeat(_rng.random(n // 600 + 1) > 0.45, 600)[:n]
    y = _lp(y * gate, 4000) + 0.4 * np.sign(np.sin(2 * np.pi * 440 * np.arange(n) / SR)) * gate
    return norm(y * _env(n, 0.002, 0.2), peak)

BANK = {'whoosh': whoosh, 'pop': pop, 'click': click, 'tick': tick, 'coin': coin,
        'impact': impact, 'stamp': stamp, 'riser': riser, 'flash': flash,
        'scratch': scratch, 'ding': ding, 'buzz': buzz, 'glitch': glitch}

_cache = {}
def get(name, **kw):
    key = (name, tuple(sorted(kw.items())))
    if key not in _cache:
        _cache[key] = BANK[name](**kw).astype(np.float32)
    return _cache[key]
