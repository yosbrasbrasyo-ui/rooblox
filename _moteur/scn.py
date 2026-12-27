# scn.py — registre des scènes « nouvelles » (une scène démarre sur une phrase et dure jusqu'à la scène suivante)
import frise as F

SC = []    # (début récit, id, fonction)
EV = []    # bruitages : (nom, instant récit, niveau dB, options)

def sc(k, off=0.0):
    def deco(fn):
        SC.append((F.TS[k] + off, k, fn))
        return fn
    return deco

def ev(name, t, db=-14, **kw):
    EV.append((name, t, db, kw))

def ordered():
    return sorted(SC, key=lambda x: x[0])
