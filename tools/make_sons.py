"""Builds the fight, footstep and RX100 sound files in sons/fx and sons/moto from free sample packs.

Download the packs yourself (licences in THIRD_PARTY_NOTICES.md), unpack them, then run:

    python -I tools/make_sons.py --kenney <Impact Sounds dir> --swishes <swishes dir> \
        --yells <"yelling sounds" dir> --moto <dklon dir>

Needs numpy, soundfile and lameenc. Every file is mixed to mono, trimmed, normalised and written as MP3.
"""
import argparse, glob, json, os
import numpy as np, soundfile as sf, lameenc

SR = 44100
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sons')


def lire(path):
    y, sr = sf.read(path, always_2d=True)
    m = y.mean(1).astype(np.float64)
    if sr != SR:
        n = int(len(m) * SR / sr)
        m = np.interp(np.linspace(0, len(m) - 1, n), np.arange(len(m)), m)
    return m


def rogner(m, seuil=0.02, fin=0.004):
    pic = np.abs(m).max() or 1
    idx = np.where(np.abs(m) > pic * seuil)[0]
    if not len(idx):
        return m
    a = max(0, idx[0] - int(0.004 * SR))
    b = min(len(m), idx[-1] + int(fin * SR) + 1)
    return m[a:b]


def fondu(m, entree=0.004, sortie=0.03):
    m = m.copy(); a = int(entree * SR); b = int(sortie * SR)
    if a: m[:a] *= np.linspace(0, 1, a)
    if b: m[-b:] *= np.linspace(1, 0, b)
    return m


def norme(m, crete=0.89):
    pic = np.abs(m).max() or 1
    return m * (crete / pic)


def mp3(m, chemin, debit=96):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    e = lameenc.Encoder(); e.set_bit_rate(debit); e.set_in_sample_rate(SR); e.set_channels(1); e.set_quality(2)
    pcm = (np.clip(m, -1, 1) * 32767).astype('<i2').tobytes()
    open(chemin, 'wb').write(e.encode(pcm) + e.flush())


def boucle(m, xf=0.5):
    """Loop that closes on itself: the tail is cross-faded into the head (equal power)."""
    X = int(xf * SR); L = len(m) - X
    out = m[:L].copy()
    t = np.linspace(0, np.pi / 2, X)
    out[:X] = m[:X] * np.sin(t) + m[L:L + X] * np.cos(t)
    return out


def groupes(m, seuil=0.33, lisse=0.12, vide=0.25):
    """Bursts of sound: (start, end) in samples where the smoothed level stays above a share of the peak."""
    k = int(lisse * SR); env = np.sqrt(np.convolve(m * m, np.ones(k) / k, 'same'))
    on = env > env.max() * seuil; out = []; i = 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and (on[j] or (j + int(vide * SR) < len(on) and on[j:j + int(vide * SR)].any())):
                j += 1
            out.append((i, j)); i = j
        else:
            i += 1
    return out


def main():
    ap = argparse.ArgumentParser()
    for n in ('kenney', 'swishes', 'yells', 'moto'):
        ap.add_argument('--' + n)
    a = ap.parse_args()
    fx = os.path.join(ROOT, 'fx'); mo = os.path.join(ROOT, 'moto')
    liste = {'fx': [], 'moto': []}

    def ecrire(dossier, nom, m, cle):
        mp3(fondu(norme(rogner(m))), os.path.join(dossier, nom + '.mp3')); liste[cle].append(nom)

    if a.kenney:
        K = lambda n, i: lire(os.path.join(a.kenney, 'Audio', f'{n}_{i:03d}.ogg'))
        for i in range(4): ecrire(fx, f'poing_{i + 1}', K('impactPunch_medium', i), 'fx')
        for i in range(3): ecrire(fx, f'pied_{i + 1}', K('impactPunch_heavy', i), 'fx')
        for i in range(3): ecrire(fx, f'corps_{i + 1}', K('impactSoft_heavy', i), 'fx')
        for i in range(2): ecrire(fx, f'chute_{i + 1}', K('impactSoft_heavy', i + 3), 'fx')
        for i in range(5): ecrire(fx, f'pas_{i + 1}', K('footstep_concrete', i), 'fx')
        for i in range(5): ecrire(fx, f'pas_terre_{i + 1}', K('footstep_grass', i), 'fx')
    if a.swishes:
        for i, n in enumerate((1, 3, 5, 7, 9)): ecrire(fx, f'swish_{i + 1}', lire(os.path.join(a.swishes, f'swish-{n}.wav')), 'fx')
    if a.yells:
        for i in range(1, 7): ecrire(fx, f'grunt_{i}', lire(os.path.join(a.yells, f'3grunt{i}.wav')), 'fx')
        for i, n in enumerate(('1yell6', '1yell9', '2yell1', '2yell3', '3yell7', '3yell8')): ecrire(fx, f'cri_{i + 1}', lire(os.path.join(a.yells, n + '.wav')), 'fx')
    if a.moto:
        M = lambda n: lire(os.path.join(a.moto, n + '.mp3'))
        ralenti = M('090912-001')[int(1.0 * SR):int(9.9 * SR)]
        mp3(norme(boucle(ralenti)), os.path.join(mo, 'ralenti.mp3'), 112); liste['moto'].append('ralenti')
        marche = M('090912-000')[int(1.5 * SR):int(15.5 * SR)]
        mp3(norme(boucle(marche)), os.path.join(mo, 'marche.mp3'), 112); liste['moto'].append('marche')
        demarrage = M('090913-001')[:int(2.4 * SR)]
        mp3(fondu(norme(demarrage), 0.005, 0.25), os.path.join(mo, 'demarrage.mp3'), 112); liste['moto'].append('demarrage')
        rev = M('090912-003')
        for i, (d, f) in enumerate(sorted(groupes(rev[:int(9 * SR)]), key=lambda g: g[0] - g[1])[:4]):
            d = max(0, d - int(0.1 * SR)); f = min(len(rev), min(f + int(0.3 * SR), d + int(2.6 * SR)))
            mp3(fondu(norme(rev[d:f]), 0.01, 0.2), os.path.join(mo, f'rev_{i + 1}.mp3'), 112); liste['moto'].append(f'rev_{i + 1}')
        mp3(fondu(norme(rogner(M('kickstand_on_concrete_01'))), 0.004, 0.05), os.path.join(mo, 'bequille.mp3')); liste['moto'].append('bequille')
    for cle, dossier in (('fx', fx), ('moto', mo)):
        if liste[cle]:
            json.dump(sorted(liste[cle]), open(os.path.join(dossier, 'liste.json'), 'w'), indent=1)
    print({k: len(v) for k, v in liste.items()})


if __name__ == '__main__':
    main()
