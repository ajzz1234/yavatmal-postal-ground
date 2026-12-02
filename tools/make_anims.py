"""Turns a few Carnegie Mellon motion-capture clips (BVH, free for any use) into src/mocap_data.js:
walk and run cycles, a boxing guard, punches and kicks, as joint positions for the game's 14-ball skeleton.

    python -I tools/make_anims.py <dir with 35_01.bvh 35_17.bvh 13_17.bvh 135_04.bvh 135_07.bvh>

Positions are stored in units of the capture subject's leg length, with the subject turned to face +z, his right side on
+x, the pelvis fixed at x = z = 0 and the ground at y = 0. The game rebuilds each pose with its own character's limb lengths.
"""
import json, os, re, sys
import numpy as np

# game skeleton: 0/1 hips, 2 waist, 3/4 shoulders, 5 head, 6/7 left elbow, wrist, 8/9 right elbow, wrist,
# 10/11 left knee, ankle, 12/13 right knee, ankle
NAMES = ['LeftUpLeg', 'RightUpLeg', 'Spine', 'LeftArm', 'RightArm', 'Head', 'LeftForeArm', 'LeftHand', 'RightForeArm', 'RightHand',
         'LeftLeg', 'LeftFoot', 'RightLeg', 'RightFoot']
OUT = 30


def parse(path):
    txt = open(path).read()
    head, body = txt.split('MOTION')
    joints, stack, cur = [], [], None
    for line in head.splitlines():
        parts = line.split()
        if not parts: continue
        k, rest = parts[0], parts[1:]
        if k == 'End':
            stack.append(None)
        elif k in ('ROOT', 'JOINT'):
            cur = {'name': rest[0], 'parent': stack[-1] if stack else -1, 'off': None, 'ch': []}
            joints.append(cur); stack.append(len(joints) - 1)
        elif k == 'OFFSET' and stack[-1] is not None:
            joints[stack[-1]]['off'] = np.array([float(x) for x in rest[:3]])
        elif k == 'CHANNELS':
            joints[stack[-1]]['ch'] = rest[1:]
        elif k == '}':
            stack.pop()
    lines = body.strip().split('\n')
    n = int(lines[0].split(':')[1]); dt = float(lines[1].split(':')[1])
    data = np.array([[float(x) for x in l.split()] for l in lines[2:2 + n]])
    return joints, data, dt


def rot(axis, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a)
    if axis == 'X': return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == 'Y': return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def fk(joints, data):
    n = len(data); pos = np.zeros((n, len(joints), 3)); R = np.zeros((n, len(joints), 3, 3))
    col = 0; cols = []
    for j in joints:
        cols.append((col, len(j['ch']))); col += len(j['ch'])
    for f in range(n):
        for i, j in enumerate(joints):
            c0, nc = cols[i]; v = data[f, c0:c0 + nc]
            t = j['off'].copy(); M = np.eye(3)
            for ch, val in zip(j['ch'], v):
                if ch.endswith('position'): t[{'X': 0, 'Y': 1, 'Z': 2}[ch[0]]] += val
                else: M = M @ rot(ch[0], val)
            if j['parent'] < 0: pos[f, i] = t; R[f, i] = M
            else:
                p = j['parent']; pos[f, i] = pos[f, p] + R[f, p] @ t; R[f, i] = R[f, p] @ M
    return pos


def skeleton(path):
    joints, data, dt = parse(path)
    names = [j['name'] for j in joints]
    P = fk(joints, data)
    idx = [names.index(n) for n in NAMES]
    toes = [names.index('LeftToeBase'), names.index('RightToeBase')]
    return P[:, idx], P[:, toes], dt


def frame_of(B, T, f0=0, f1=None):
    """Rotation turning the subject to face +z (feet pointing forward), right side on +x."""
    f1 = f1 or f0 + 1
    fwd = (T[f0:f1] - B[f0:f1, [11, 13]]).mean((0, 1)); fwd[1] = 0; fwd /= np.linalg.norm(fwd) + 1e-9
    right = np.cross(fwd, [0, 1, 0])
    return np.array([right, [0, 1, 0], fwd])      # rows: new x, y, z


def legs(B):
    L = np.linalg.norm(B[0, 10] - B[0, 0]) + np.linalg.norm(B[0, 11] - B[0, 10])
    return L


def normalise(B, T, f0, f1, face_at=None, pelvis_fixed=True):
    """Frames f0..f1 as OUT-fps positions in leg-length units, facing +z, pelvis at x = z = 0, lowest ankle on the ground."""
    L = legs(B)
    A = frame_of(B, T, face_at if face_at is not None else f0, (face_at if face_at is not None else f0) + 12)
    seg = B[f0:f1] @ A.T / L
    pel = (seg[:, 0] + seg[:, 1]) / 2
    seg = seg - np.array([1, 0, 1]) * pel[:, None, :]
    return seg


def resample(seg, dt, dur=None):
    n = len(seg); t = np.arange(n) * dt; T = t[-1]
    m = max(2, int(round(T * OUT)) + 1); tt = np.linspace(0, T, m)
    out = np.zeros((m, 14, 3))
    for i in range(14):
        for c in range(3): out[:, i, c] = np.interp(tt, t, seg[:, i, c])
    return out


def ground(seg, level=None):
    lo = seg[:, [11, 13], 1].min() if level is None else level
    seg = seg.copy(); seg[:, :, 1] -= lo
    return seg


def cycle(path, f0=0):
    B, T, dt = skeleton(path)
    # heel strikes of the left foot: forward maxima of the left ankle relative to the pelvis
    A = frame_of(B, T, 0, 12)
    rel = (B[:, 11] - (B[:, 0] + B[:, 1]) / 2) @ A.T
    z = rel[:, 2]; z = np.convolve(z, np.ones(5) / 5, 'same')
    pk = [i for i in range(10, len(z) - 10) if z[i] == z[i - 10:i + 11].max()]
    # use the middle of the clip, where the walk is steady
    mid = [p for p in pk if len(z) * 0.25 < p < len(z) * 0.75] + pk
    a = b = None
    for cand in mid:
        nxt = next((p for p in pk if p > cand + 20), None)
        if nxt is not None: a, b = cand, nxt; break
    if b is None: raise SystemExit('no cycle in %s (%d frames, peaks %s)' % (path, len(z), pk))
    L = legs(B)
    stride = float(np.linalg.norm(((B[b, 0] + B[b, 1]) / 2 - (B[a, 0] + B[a, 1]) / 2) * [1, 0, 1]) / L)
    seg = normalise(B, T, a, b + 1, face_at=a)
    seg = resample(seg, dt)
    # make it loop: pull the last frames onto the first
    k = 4
    for i in range(k): w = (i + 1) / (k + 1); seg[-k + i] = seg[-k + i] * (1 - w) + seg[0] * w
    seg[-1] = seg[0]
    return ground(seg), stride


def peaks(sig, gap):
    out = []
    for i in np.argsort(-sig):
        if sig[i] < sig.max() * 0.7: break
        if all(abs(i - j) > gap for j in out): out.append(int(i))
    return sorted(out)


def window(B, T, dt, centre, before, after, face_back=0.6):
    f0 = max(0, int(centre - before / dt)); f1 = min(len(B), int(centre + after / dt))
    return normalise(B, T, f0, f1, face_at=max(0, f0 - int(face_back / dt))), dt


def punches(path):
    B, T, dt = skeleton(path)
    L = legs(B)
    out = {'L': [], 'R': []}
    for side, w, s in (('L', 7, 3), ('R', 9, 4)):
        reach = np.linalg.norm(B[:, w] - B[:, s], axis=1) / L
        ext = np.convolve(reach, np.ones(9) / 9, 'same')
        for p in peaks(ext, int(0.8 / dt))[:3]:
            seg, _ = window(B, T, dt, p, 0.32, 0.38)
            out[side].append(ground(resample(seg, dt)))
    return out


def kicks(path):
    B, T, dt = skeleton(path)
    foot = 11 if B[:, 11, 1].max() > B[:, 13, 1].max() else 13      # the kicking foot is the one that goes higher
    h = np.convolve(B[:, foot, 1], np.ones(9) / 9, 'same')
    seg, _ = window(B, T, dt, int(np.argmax(h)), 0.55, 0.55)
    return [ground(resample(seg, dt))]


def guard(path):
    """A short bouncing guard: a quiet stretch of the boxing clip where the hands stay up and no punch is thrown."""
    B, T, dt = skeleton(path)
    L = legs(B); v = np.linalg.norm(np.diff(B[:, [7, 9]], axis=0), axis=2).sum(1) / L / dt
    v = np.convolve(v, np.ones(15) / 15, 'same'); n = int(1.2 / dt)
    best = min(range(int(2 / dt), len(v) - n, 6), key=lambda i: v[i:i + n].mean() + 0.5 * abs(B[i, 7, 1] - B[i + n, 7, 1]))
    seg = ground(resample(normalise(B, T, best, best + n, face_at=best), dt))
    k = 6
    for i in range(k): w = (i + 1) / (k + 1); seg[-k + i] = seg[-k + i] * (1 - w) + seg[0] * w
    seg[-1] = seg[0]
    return seg


def pack(seg):
    return [round(float(v), 3) for v in seg.reshape(-1)]


def main():
    d = sys.argv[1]
    P = lambda n: os.path.join(d, n + '.bvh')
    clips = {}
    walk, ws = cycle(P('35_01')); clips['marche'] = {'fps': OUT, 'n': len(walk), 'loop': 1, 'stride': round(ws, 3), 'f': pack(walk)}
    run, rs = cycle(P('35_17')); clips['course'] = {'fps': OUT, 'n': len(run), 'loop': 1, 'stride': round(rs, 3), 'f': pack(run)}
    g = guard(P('13_17')); clips['garde'] = {'fps': OUT, 'n': len(g), 'loop': 1, 'stride': 0, 'f': pack(g)}
    pu = punches(P('13_17'))
    for side in 'LR':
        for i, s in enumerate(pu[side][:2]): clips[f'poing{side}{i + 1}'] = {'fps': OUT, 'n': len(s), 'loop': 0, 'f': pack(s)}
    for i, f in enumerate(('135_04', '135_07', '135_11')):
        for s in kicks(P(f)): clips[f'pied{i + 1}'] = {'fps': OUT, 'n': len(s), 'loop': 0, 'f': pack(s)}
    js = json.dumps(clips, separators=(',', ':'))
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'mocap_data.js')
    open(out, 'w', encoding='utf-8', newline='\n').write(
        '// Generated by tools/make_anims.py from Carnegie Mellon University motion-capture clips (BVH conversion by Bruce Hahne).\n'
        '// CMU places no restrictions on the use of the original dataset. See THIRD_PARTY_NOTICES.md.\n'
        'export const CLIPS = ' + js + ';\n')
    print({k: (v['n'], len(v['f'])) for k, v in clips.items()}, len(js) // 1024, 'KB')


if __name__ == '__main__':
    main()
