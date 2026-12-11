# 2 本のレーンの曲げ（押す向き z）。札が右のレーン（A）に固定され、10 N でキーを押したときの札の位置の沈み（逃げ）。
# 梁は 1 次元。A は右の翼で固定、B は左の翼で固定。重なる範囲は、あり溝でつながるので同じ沈みとする（すき間 0）。
# 根元の固定は、完全固定（楽観）と、ピン（回転が自由。悲観）の 2 通り。ねじり（指がレーンから 32 mm 離れている分）は含まない。
import json, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
fit = {x['id']: x for x in json.load(open(os.path.join(H, 'results/fit_v20.json')))['blade 5×10']}
ics = json.load(open(os.path.join(H, 'intercoms.json')))
E, I = 3500.0, 5 * 10 ** 3 / 12.0
EI = E * I
F = 10.0
L = 150.0


def beam_k(le):
    k = EI / le ** 3
    return k * np.array([[12, 6 * le, -12, 6 * le], [6 * le, 4 * le ** 2, -6 * le, 2 * le ** 2],
                         [-12, -6 * le, 12, -6 * le], [6 * le, 2 * le ** 2, -6 * le, 4 * le ** 2]])


def solve(W, xp, clamped=True, n_el=2.0):
    xl, xr = -W / 2, W / 2
    ra, rb = xr + 19.0, xl - 19.0                       # 根元（翼の中心）
    ta, tb = xr - L, xl + L                              # 先端
    xs = sorted(set([round(v, 3) for v in np.arange(rb, ra + 0.01, n_el)] + [xp, ta, tb]))
    xs = np.array(xs)
    n = len(xs)
    idxA = [i for i, x in enumerate(xs) if x >= ta - 1e-6]     # A は x ≥ ta
    idxB = [i for i, x in enumerate(xs) if x <= tb + 1e-6]
    N = 2 * n * 2
    K = np.zeros((N, N))
    off = {'A': 0, 'B': 2 * n}
    for key, idx in (('A', idxA), ('B', idxB)):
        for a, b in zip(idx[:-1], idx[1:]):
            le = xs[b] - xs[a]
            dofs = [off[key] + 2 * a, off[key] + 2 * a + 1, off[key] + 2 * b, off[key] + 2 * b + 1]
            K[np.ix_(dofs, dofs)] += beam_k(le)
    big = 1e9
    for i in set(idxA) & set(idxB):                       # 重なり: 沈みと傾きが同じ
        for d in (0, 1):
            a, b = off['A'] + 2 * i + d, off['B'] + 2 * i + d
            K[a, a] += big; K[b, b] += big; K[a, b] -= big; K[b, a] -= big
    fixed = []
    ia = int(np.argmin(abs(xs - ra))); ib = int(np.argmin(abs(xs - rb)))
    fixed += [off['A'] + 2 * ia] + ([off['A'] + 2 * ia + 1] if clamped else [])
    fixed += [off['B'] + 2 * ib] + ([off['B'] + 2 * ib + 1] if clamped else [])
    # 使われない節点（A の ta より左、B の tb より右）を固定
    for i in range(n):
        if i not in idxA:
            fixed += [off['A'] + 2 * i, off['A'] + 2 * i + 1]
        if i not in idxB:
            fixed += [off['B'] + 2 * i, off['B'] + 2 * i + 1]
    free = [d for d in range(N) if d not in set(fixed)]
    f = np.zeros(N)
    ip = int(np.argmin(abs(xs - xp)))
    f[off['A'] + 2 * ip] = F
    u = np.zeros(N)
    u[free] = np.linalg.solve(K[np.ix_(free, free)] + 1e-9 * np.eye(len(free)), f[free])
    return u[off['A'] + 2 * ip], (xp >= ta - 1e-6), (tb - 0 >= xp)


def torsion(W, xp, reach=32.0):
    """札の指がレーンから reach 離れている分のねじり。10 N × reach のトルクを、右の根元（固定）で受ける。重なりの中は 2 本が一体（10×10）。"""
    G = 1300.0
    J1 = 0.229 * 10 * 5 ** 3          # 5×10 の長方形（β≈0.229）
    J2 = 0.141 * 10 ** 4              # 10×10
    xl, xr = -W / 2, W / 2
    ra, ta, tb = xr + 19.0, xr - L, xl + L
    T = F * reach
    rb = xl - 19.0

    def comp(x0, x1):
        c, x = 0.0, x0
        while x < x1 - 1e-9:
            dx = min(1.0, x1 - x)
            mid = x + dx / 2
            c += dx / (G * (J2 if ta <= mid <= tb else J1))
            x += dx
        return c
    cl, cr = comp(rb, xp), comp(xp, ra)                  # 左の根元から札まで、札から右の根元まで（根元はどちらも固定）
    th = T * cl * cr / (cl + cr)
    return th * reach


rows = []
for k, x in fit.items():
    s = ics[k]
    if s['group'] == '子機':
        continue
    W = s['W']
    keys = [p['runner_x'] for p in x['fit']['presses']]
    xl, xr = -W / 2, W / 2
    for xp in keys:
        on_A = xp - 14 >= xr - L
        if not on_A:
            rows.append((k, W, xp, None, None, False, False))
            continue
        dc = solve(W, xp, True)[0]
        dp = solve(W, xp, False)[0]
        in_overlap = xp + 14 <= xl + L
        rows.append((k, W, xp, dc, dp, in_overlap, True))
lines = ['| 機種 | 幅 | 札の x | 重なりの中 | 沈み 完全固定 mm | 沈み ピン mm | ねじりの逃げ mm | 合計（ピン＋ねじり）mm |', '|---|---|---|---|---|---|---|---|']
for k, W, xp, dc, dp, ov, onA in rows:
    if not onA:
        lines.append('| %s | %d | %.0f | — | 右のレーンが届かない | — | — | — |' % (k, W, xp))
    else:
        tw = torsion(W, xp)
        lines.append('| %s | %d | %.0f | %s | %.2f | %.2f | %.2f | %.2f%s |' % (k, W, xp, '○' if ov else '✕（片方だけ）', dc, dp, tw, dp + tw, ' ✕' if dp + tw > 1.5 else ''))
lines.append('')
lines.append('F=10 N、レーン 5×10 の PLA（E=3500 MPa）、L=150。許容は v20 と同じ 1.5 mm（ねじりを含めた逃げ）。')
open(os.path.join(H, 'results/lane_press.md'), 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
