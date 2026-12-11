# 丸い柱（直径 10 の D 形 2 本が伸縮）の全機種スイープ。Fusion を使わない。結果は results/column_sweep.md に書く。
#
# 柱: 半円 A（右の翼の根元から伸びる。札が固定）と半円 B（左の翼から伸びる）。重なる範囲は 1 本の丸い断面になる。
# 札（砂利の形のプッシャー、x 方向 28 mm）は A に固定。B は札のトンネルを通る。
# 長さ L は、インターホンの側面線（XL=-W/2, XR=+W/2）から測る。A の先は XR-L、B の先は XL+L。
#
# lane_press.py は import すると results/lane_press.md を書き換えるので、import しない。梁の要素行列だけ同じ式を写した。
import json
import math
import os

import numpy as np

H = os.path.dirname(os.path.abspath(__file__))

# ---- 前提（依頼文の値）----
D = 10.0
R = D / 2
E, G = 3500.0, 1300.0          # PLA
F = 10.0                        # 押す力 N
ALLOW = 1.5                     # 指先の逃げの許容 mm
PEB = 28.0                      # 札の x 幅
PEB_H = PEB / 2
MARGIN = 6.0                    # 札の端から柱の先までの余裕
WING = 24.0                     # 翼の幅
ROOT = WING / 2                 # 根元（翼の中心）は側面線から 12 外
PRINT_BED = 180.0
LANE_EXTRA = 30.0               # 翼つきレーンの印刷長 = L + 30
L_ONE = PRINT_BED - LANE_EXTRA  # 一体の上限 150
TIP_CLEAR = 10.0                # 先が反対側の側面線から内側に残す量
TAB_W, TAB_OFF = 8.0, 4.0       # B の先のタブ: 幅 8、中心が先から 4 左
TUNNEL_ROOF = 11.0
TAB_TOP = 15.0
WIRE_ROOT, WIRE_IN = 25.0, 15.0
RATCHET = 8.0
GRID = 5

# ---- 断面 ----
I_FULL = math.pi * D ** 4 / 64          # 丸（直径まわり）491
J_FULL = math.pi * D ** 4 / 32          # 982
I_HALF = math.pi * R ** 4 / 8           # 半円。平らな辺（直径 10）が z（押す向き）に沿う向き。柱の軸（円の中心）まわり。対称なので図心まわりと同じ。
I_HALF_ALT = (math.pi / 8 - 8 / (9 * math.pi)) * R ** 4   # 平らな辺が z に直交する向きだった場合（参考）。図心まわり
J_HALF = 0.296 * R ** 4                  # 半円の中実断面のねじり定数（Roark）。2 本合算でも丸の 38 %
J_NOCOMP = 2 * J_HALF                    # 重なりでも継ぎ目がずれ方向に力を渡さない場合の 2 本合算


def set_diameter(d):
    """柱の直径を変えて、断面の定数を作り直す（deflect などは実行時にこれらを読む）。"""
    global D, R, I_FULL, J_FULL, I_HALF, I_HALF_ALT, J_HALF, J_NOCOMP
    D = float(d)
    R = D / 2
    I_FULL = math.pi * D ** 4 / 64
    J_FULL = math.pi * D ** 4 / 32
    I_HALF = math.pi * R ** 4 / 8
    I_HALF_ALT = (math.pi / 8 - 8 / (9 * math.pi)) * R ** 4
    J_HALF = 0.296 * R ** 4
    J_NOCOMP = 2 * J_HALF

fit = json.load(open(os.path.join(H, 'results/fit_v20.json')))['blade 5×10']
ics = json.load(open(os.path.join(H, 'intercoms.json')))


def load_models():
    out = []
    for m in fit:
        f = m['fit']
        ms = f.get('main_side')
        sign = -1.0 if ms == 'L' else 1.0           # 親機（右の翼）に統一。L は x を反転
        push = []
        for p in f['presses']:
            push.append(dict(role=p['role'], xp=sign * p['runner_x'], key_x=sign * p['x'], reach=p['reach'],
                             finger=sign * p['finger']))
        push.sort(key=lambda q: q['xp'])
        out.append(dict(id=m['id'], name=m['name'], group=ics[m['id']]['group'], W=float(m['W']), main_side=ms,
                        mirrored=(ms == 'L'), push=push, press_use=ics[m['id']].get('press')))
    return out


def req(W, push):
    xl, xr = -W / 2, W / 2
    xmin = min(p['xp'] for p in push)
    xmax = max(p['xp'] for p in push)
    la = xr - (xmin - (PEB_H + MARGIN))
    lb = (xmax + PEB_H + MARGIN) - xl
    return la, lb


# ---- 梁（単一の可変断面の梁。重なりは丸 1 本。A 側の片方、B 側の片方は半円）----
def beam_k(EI, le):
    k = EI / le ** 3
    return k * np.array([[12, 6 * le, -12, 6 * le], [6 * le, 4 * le ** 2, -6 * le, 2 * le ** 2],
                         [-12, -6 * le, 12, -6 * le], [6 * le, 2 * le ** 2, -6 * le, 4 * le ** 2]])


def sec_at(x, ta, tb, I_half, J_half, J_full):
    """x の断面。ta..tb は A と B の重なり（ta<tb のとき）。それ以外は半円 1 本。"""
    if ta <= x <= tb:
        return I_FULL, J_full
    return I_half, J_half


def deflect(W, L, xp, reach, clamped=True, I_half=None, J_half=None, J_full=None, LB=None):
    I_half = I_HALF if I_half is None else I_half
    J_half = J_HALF if J_half is None else J_half
    J_full = J_FULL if J_full is None else J_full
    xl, xr = -W / 2, W / 2
    ra, rb = xr + ROOT, xl - ROOT
    ta, tb = xr - L, xl + (L if LB is None else LB)
    pts = set(np.round(np.arange(rb, ra + 1e-6, 1.0), 3)) | {round(xp, 3), round(ta, 3), round(tb, 3), round(ra, 3), round(rb, 3)}
    xs = np.array(sorted(pts))
    n = len(xs)
    K = np.zeros((2 * n, 2 * n))
    for i in range(n - 1):
        le = xs[i + 1] - xs[i]
        if le < 1e-6:
            continue
        mid = 0.5 * (xs[i] + xs[i + 1])
        I, _ = sec_at(mid, ta, tb, I_half, J_half, J_full)
        d = [2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 3]
        K[np.ix_(d, d)] += beam_k(E * I, le)
    fixed = [0, 2 * (n - 1)] + ([1, 2 * (n - 1) + 1] if clamped else [])
    free = [d for d in range(2 * n) if d not in fixed]
    f = np.zeros(2 * n)
    ip = int(np.argmin(abs(xs - xp)))
    f[2 * ip] = F
    u = np.zeros(2 * n)
    u[free] = np.linalg.solve(K[np.ix_(free, free)], f[free])
    w = u[2 * ip]
    # ねじり: 10 N × reach のトルク。両根元はねじれ固定。区間ごとに 1/(G J) を足す
    T = F * reach

    def comp(x0, x1):
        c, x = 0.0, x0
        while x < x1 - 1e-9:
            dx = min(0.5, x1 - x)
            mid = x + dx / 2
            _, J = sec_at(mid, ta, tb, I_half, J_half, J_full)
            c += dx / (G * J)
            x += dx
        return c
    cl, cr = comp(rb, xp), comp(xp, ra)
    th = T * cl * cr / (cl + cr)
    return w, th * reach


# ---- 札ごとの位置関係 ----
def status(W, L, xp):
    xl, xr = -W / 2, W / 2
    ta, tb = xr - L, xl + L
    a_cov = ta <= xp - PEB_H + 1e-9            # A が札の下に全幅ある
    a_mar = ta <= xp - PEB_H - MARGIN + 1e-9
    b_cov = tb >= xp + PEB_H - 1e-9
    b_mar = tb >= xp + PEB_H + MARGIN - 1e-9
    if not a_cov:
        return 'A欠'
    if a_mar and b_mar:
        return '丸'
    if not b_cov:
        return 'Aのみ'
    if not b_mar or not a_mar:
        return '丸(余裕<6)'
    return '丸'


def tab_clash(W, L, push):
    xl, xr = -W / 2, W / 2
    tb = xl + L
    t0, t1 = tb - TAB_W, tb
    hits = [p['xp'] for p in push if t1 > p['xp'] - PEB_H and t0 < p['xp'] + PEB_H]
    need = None
    xmax = max(p['xp'] for p in push)
    if hits:
        need = (xmax + PEB_H + TAB_W) - tb          # タブの左端が最も右の札の右端に届くための L の増分
    wing_gap = xr - tb
    return hits, need, wing_gap, (t0, t1)


def wire_len(W, xp):
    return (W / 2 + ROOT - xp) + WIRE_ROOT + WIRE_IN


def stab(intervals, lo_pts, hi_pts):
    """区間（ids, lo, hi）を最少の点（GRID の倍数）で突く。区間の右端が小さい順の貪欲法。"""
    iv = [x for x in intervals if math.floor(x[2] / GRID) * GRID >= x[1] - 1e-9]
    iv.sort(key=lambda x: x[2])
    pts, covered = [], set()
    for k, lo, hi in iv:
        if k in covered:
            continue
        p = math.floor(hi / GRID) * GRID
        pts.append(p)
        for k2, lo2, hi2 in iv:
            if lo2 - 1e-9 <= p <= hi2 + 1e-9:
                covered.add(k2)
    return pts, covered


def shorts(W, L, xp):
    """札の両端の余裕 20 に対する、A / B の先の不足量 mm（0 なら足りている）。"""
    xl, xr = -W / 2, W / 2
    ta, tb = xr - L, xl + L
    return max(0.0, ta - (xp - PEB_H - MARGIN)), max(0.0, (xp + PEB_H + MARGIN) - tb)


def grade(W, L, xp):
    sa, sb = shorts(W, L, xp)
    xl, xr = -W / 2, W / 2
    ta, tb = xr - L, xl + L
    if ta > xp + 1e-9:
        return 'A が札の中心に届かない'
    if sa == 0 and sb == 0:
        return '丸（余裕 6 以上）'
    if sa <= MARGIN and sb <= MARGIN:
        return '丸（余裕 %.1f）' % (MARGIN - max(sa, sb))
    if tb < xp:
        return '札の位置は半円 A だけ（B が札の中心の %.0f mm 手前で終わる）' % (xp - tb)
    return '札の端がはみ出す（A %.1f / B %.1f 不足）' % (max(0, sa - MARGIN), max(0, sb - MARGIN))


def build():
    ms = load_models()
    for m in ms:
        W = m['W']
        la, lb = req(W, m['push'])
        m.update(la=la, lb=lb, lreq=max(la, lb), lreq_tab=max(la, lb + 2.0), hi=W - TIP_CLEAR)
        # 翼の間隔が公称 W から ±RATCHET 動く場合（札と A は右の側面に固定なので、B 側の要求だけ +RATCHET、上限は −RATCHET）
        m['tol_lo'] = max(m['la'], m['lb'] + RATCHET + 2.0)
        m['tol_hi'] = m['hi'] - RATCHET
        m['feasible'] = m['lreq'] <= m['hi'] + 1e-9
        m['feasible_tab'] = m['lreq_tab'] <= m['hi'] + 1e-9
        xs = [p['xp'] for p in m['push']]
        m['spacing'] = min([b - a for a, b in zip(xs[:-1], xs[1:])], default=None)
        # 札が talk/end のみ（ics の press）のときの要求長（3 キー機種の感度）
        use = m['press_use']
        sub = [p for p in m['push'] if p['role'] in use]
        if sub and len(sub) != len(m['push']):
            a2, b2 = req(W, sub)
            m['lreq_sub'] = max(a2, b2)
            m['sub_xs'] = [p['xp'] for p in sub]
    return ms


def cover_sets(ms, key='lreq', margin_shift=0.0, cap=200.0):
    """区間 [lo, hi]。margin_shift は札の端の余裕を減らす量（MARGIN→0 なら 6）。"""
    iv = []
    for m in ms:
        lo = m[key] - margin_shift
        hi = min(m['hi'], cap)
        if lo <= hi + 1e-9:
            iv.append((m['id'], lo, hi))
    return iv


def best_k(ms, iv, kmax=7):
    import itertools
    grid = list(range(100, 201, GRID))
    out = []
    for k in range(1, kmax + 1):
        best = (-1, None)
        for comb in itertools.combinations(grid, k):
            c = sum(1 for _, lo, hi in iv if any(lo - 1e-9 <= p <= hi + 1e-9 for p in comb))
            if c > best[0] or (c == best[0] and best[1] is not None and sum(comb) > sum(best[1])):
                best = (c, comb)
        out.append((k, best[0], best[1]))
    return out


def f1(x):
    return '%.1f' % x


def main():
    ms = build()
    byid = {m['id']: m for m in ms}
    L_lines = []
    P = L_lines.append

    # ---- キット ----
    iv = cover_sets(ms, 'lreq')
    iv_tab = cover_sets(ms, 'lreq_tab')
    iv_m0 = cover_sets(ms, 'lreq', MARGIN)
    pts, cov = stab(iv, None, None)
    pts_tab, cov_tab = stab(iv_tab, None, None)
    pts_m0, cov_m0 = stab(iv_m0, None, None)
    # 採用セット: ±8 を許せる機種は ±8 込みの区間、許せない機種はタブ込みの区間
    iv_fin = []
    for m in ms:
        if not m['feasible_tab']:
            continue
        lo, hi = m['tol_lo'], min(m['tol_hi'], 200.0)
        if lo > hi + 1e-9:
            lo, hi = m['lreq_tab'], min(m['hi'], 200.0)
        iv_fin.append((m['id'], lo, hi))
    pts_fin, _ = stab(iv_fin, None, None)
    pts1, cov1 = stab(cover_sets(ms, 'lreq', 0, L_ONE), None, None)   # 一体（≤150）だけ
    kit = sorted(pts_tab)       # 採用: タブ込みの最少セット（右端の点 = 重なりが最大）
    # 比較用に近い 5 刻みでなく、各機種の許容範囲内の最大キット長を割り当て
    for m in ms:
        ok = [p for p in kit if m['lreq_tab'] - 1e-9 <= p <= m['hi'] + 1e-9]
        m['kitL'] = max(ok) if ok else None
        m['Luse'] = m['kitL'] if m['kitL'] is not None else m['hi']
        m['tol_ok'] = (m['kitL'] is not None and m['tol_lo'] - 1e-9 <= m['kitL'] <= m['tol_hi'] + 1e-9)
    # ---- 剛性 ----
    for m in ms:
        W, L = m['W'], m['Luse']
        xl, xr = -W / 2, W / 2
        ta, tb = xr - L, xl + L
        m['defl'] = []
        for p in m['push']:
            xp = p['xp']
            if ta > xp + 1e-9:
                m['defl'].append(None)
                continue
            wc, tw = deflect(W, L, xp, p['reach'], True)
            wp, _ = deflect(W, L, xp, p['reach'], False)
            _, tw_n = deflect(W, L, xp, p['reach'], True, J_full=J_NOCOMP)
            m['defl'].append(dict(wc=wc, wp=wp, tw=tw, tw_n=tw_n, tot_c=wc + tw, tot_p=wp + tw, tot_pn=wp + tw_n,
                                  ov=(ta <= xp - 0 <= tb)))
    return ms, byid, dict(pts_fin=pts_fin, iv=iv, iv_tab=iv_tab, iv_m0=iv_m0, pts=pts, pts_tab=pts_tab, pts_m0=pts_m0, pts1=pts1,
                          cov=cov, cov_tab=cov_tab, cov_m0=cov_m0, kit=kit)


def md(ms, byid, K):
    out = []
    P = out.append
    fe = [m for m in ms if m['feasible']]
    nf = [m for m in ms if not m['feasible']]
    kit = K['kit']
    P('# 丸い柱（直径 10 の D 形 2 本）の全機種スイープ')
    P('')
    P('`calc/column_sweep.py` が生成する。Fusion は使わない。データは `results/fit_v20.json` の `blade 5×10`（19 機種）と `intercoms.json`。')
    P('')
    P('## 0. 前提と、データから決めたこと')
    P('')
    P('- 札の位置 xp は `runner_x`（札の本体の x）。キーの x（`x`）とは、子機 4 機種（vsmge20、vlwd623、ws2wd、wl1me）だけ最大 5 mm 違う。依頼文は「キー x に札を置く」だが、fit は指のずらし（finger）で押しているので `runner_x` を採った。')
    P('- 親機は右の翼に統一した。`main_side` が L の機種（%s）は x の符号を反転。`main_side` が None の %s はキーが左右対称なので R として扱った（データに値がない）。' % ('、'.join(m['id'] for m in ms if m['mirrored']), '、'.join(m['id'] for m in ms if m['main_side'] is None)))
    P('- 札は fit のすべての `presses` に置いた。dearis、gbm2mka、gbm2ms（3 本）と gbm2m7（2 本）は、`intercoms.json` の `press`（通話・終了だけ）とは別に「解錠」の札が入っている。依頼文の「札 2 本」とは数が合わない。通話・終了だけに絞った場合の L_req は §1 の注に書いた。')
    P('- 根元は翼の中心 = 側面線から 12 mm 外（依頼文）。`lane_press.py` は 19 mm、`wire_route.py` は 19 mm 外を使っている。ここでは依頼文の 12 を使う。')
    P('- 札の幅 28（xp ± 14）、柱の先の余裕 6、翼の幅 24、柱の先は反対の側面線から 10 以上内側（L ≤ W − 10）、一体のレーンは L ≤ 150（L + 30 ≤ 180）。L > 150 は「XL キット」（2 分割をはり合わせ）として印を付けた。')
    P('- 断面（直径 D = 10、R = 5）。丸: I = πD⁴/64 = %.0f mm⁴、J = πD⁴/32 = %.0f mm⁴。半円（平らな辺 10 が押す向き z に沿う向き）: I = πR⁴/8 = %.1f mm⁴（円の中心まわり。上下対称なので図心まわりと同じ。丸の半分ちょうど）、J = 0.296 R⁴ = %.0f mm⁴（Roark の半円の中実断面の式。厳密式ではなく表の近似）。E = 3500、G = 1300 MPa、押す力 10 N、許容 1.5 mm。' % (I_FULL, J_FULL, I_HALF, J_HALF))
    P('- 曲げは、2 本の半円が同じ中立軸（円の中心）まわりに曲がるので、継ぎ目でずれ方向の力を受けなくても重なりの I は 2 本の和 = 丸の 491 になる。つまり曲げでは、あり溝の効きに頼らない。')
    P('- ねじりは違う。重なりを丸 1 本（J = 982）とみなす（依頼どおり）には、継ぎ目で柱の軸方向のずれ力を渡す必要がある。滑る継ぎ目はそれを摩擦と歯でしか渡せない。渡せない場合の J は 2 本の和 = 370（丸の 38 %）。両方を出した（表の「ねじりなし複合」）。')
    P('- 梁は、右の根元から左の根元までの 1 本の可変断面の梁（B のみ = 半円、重なり = 丸、A のみ = 半円）。根元は「固定」（沈みも傾きも 0）と「ピン」（沈みだけ 0）の両方。ねじりは両根元で固定。指先の逃げ = 札位置の沈み + ねじり角 × reach（キーまでの y 方向の距離、fit の `reach`）。札の 28 mm 殻による補強は見込まない（安全側）。梁は一様断面の厳密解（固定・ピン）と一致することを確認した。')
    P('- 比較: `lane_press.py` の 5×10 角（2 本を重ねて 833 mm⁴）に対し、この丸い柱は 491 mm⁴ で、曲げの硬さは 0.59 倍。')
    P('')
    # ---- 総合表 ----
    P('## 1. 総合表')
    P('')
    P('L_A = XR − (最も左の札 − 20)、L_B = (最も右の札 + 20) − XL、L_req = max(L_A, L_B)。採用キットは §2 の最少セット %s のうち、許容範囲（L_req+タブの 2 から W−10 まで）に入る最大のもの。許容範囲に入るものがない機種は L = W − 10 で計算した（「—」は採用キットなし）。' % ('{' + ', '.join(str(k) for k in kit) + '}'))
    P('')
    P('| 機種 | W | キー x（札、親機を右に統一） | L_A / L_B / L_req | W−10 | 窓幅 W−10−L_req | 判定 | 採用 L | 配線長 mm（札ごと） | 指先の逃げ最大 mm（固定／ピン） | タブ |')
    P('|---|---|---|---|---|---|---|---|---|---|---|')
    for m in ms:
        W = m['W']
        xs = ', '.join('%+.0f' % p['xp'] for p in m['push'])
        win = m['hi'] - m['lreq']
        if m['feasible']:
            if m['kitL'] is None:
                verdict = '△ L_req≤W−10 だが、タブ込みの下限が超える'
            else:
                verdict = '○ 一体' if m['kitL'] <= L_ONE else '○ XL キット（L_req>150）' if m['lreq'] > L_ONE else '○ XL キット'
        else:
            verdict = '✕ L_req > W−10'
        wires = ' / '.join('%.0f' % wire_len(W, p['xp']) for p in m['push'])
        dd = [d for d in m['defl'] if d]
        if dd:
            dc = max(d['tot_c'] for d in dd)
            dp = max(d['tot_p'] for d in dd)
            dtxt = '%.2f／%.2f%s' % (dc, dp, ' ✕' if dp > ALLOW else '')
        else:
            dtxt = '—'
        hits, need, gap, rng = tab_clash(W, m['Luse'], m['push'])
        if hits:
            tab = '衝突 xp=%s（L+%.0f が要るが W−10 が上限）' % (','.join('%+.0f' % h for h in hits), need)
        else:
            tab = 'なし'
        nm = m['id'] + ('（子機）' if m['group'] == '子機' else '')
        P('| %s | %d | %s | %.1f / %.1f / %.1f | %.0f | %.1f | %s | %s | %s | %s | %s |' % (
            nm, W, xs, m['la'], m['lb'], m['lreq'], m['hi'], win, verdict,
            ('%.0f' % m['Luse']) + ('' if m['kitL'] is not None else '（W−10）'), wires, dtxt, tab))
    P('')
    sub = [m for m in ms if 'lreq_sub' in m]
    same = all(abs(m['lreq_sub'] - m['lreq']) < 1e-9 for m in sub)
    P('注（札を通話・終了だけにした場合の L_req）: ' + '、'.join('%s は %.1f（札 %s）' % (m['id'], m['lreq_sub'], ','.join('%+.0f' % x for x in m['sub_xs'])) for m in sub) + '。' + ('どれも 3 本（2 本）の場合と変わらない（両端の札が残るため）。札の本数は L_req に効かない。' if same else '札の本数で L_req が変わる機種がある。'))
    P('')
    P('札の間隔（x 方向）が殻の幅 28 mm を下回る機種: ' + '、'.join('%s（%.0f mm）' % (m['id'], m['spacing']) for m in ms if m['spacing'] is not None and m['spacing'] < PEB) + '。2 つの札の殻が同じ柱の上で重なる。fit は y 方向（別の行）にずらしているが、柱は 1 本なので、この幅の殻のままでは置けない（殻の幅が間隔以下でないと入らない。間隔 10 mm には 28 mm の殻は入らない）。')
    P('')
    # ---- 被覆 ----
    P('## 2. キット長の被覆（L = 100〜200、5 刻み）')
    P('')
    P('各行は、L_req ≤ L ≤ W − 10 を満たす機種。L > 150 は XL キット（一体では印刷できない）。')
    P('')
    P('| L | 印刷 | 成立する機種 |')
    P('|---|---|---|')
    for L in range(100, 201, GRID):
        ok = [m['id'] for m in ms if m['lreq'] - 1e-9 <= L <= m['hi'] + 1e-9]
        P('| %d | %s | %s |' % (L, '一体' if L <= L_ONE else 'XL', '、'.join(ok) if ok else '—'))
    P('')
    P('### 最少のキット長セット（5 mm 刻みの点で、全機種の許容範囲を貫く最少数）')
    P('')
    P('| 条件 | セット | 本数 | 一体で足りる範囲 |')
    P('|---|---|---|---|')
    P('| L_req（依頼どおり、札の端の余裕 6） | %s | %d | %s |' % (K['pts'], len(K['pts']), K['pts1']))
    P('| L_req + タブがトンネルに入らない（B 側 +2） | %s | %d | — |' % (K['pts_tab'], len(K['pts_tab'])))
    P('| 札の端の余裕を 0（札の端まで A、B があればよい） | %s | %d | — |' % (K['pts_m0'], len(K['pts_m0'])))
    P('')
    P('成立する機種（余裕 6）: %d / 19。成立しない機種: %s。' % (len(K['iv']), '、'.join(m['id'] for m in nf)))
    P('余裕 0 にすると成立する機種: %d / 19（追加: %s）。' % (len(K['iv_m0']), '、'.join(sorted(set(i for i, _, _ in K['iv_m0']) - set(i for i, _, _ in K['iv'])) ) or 'なし'))
    P('')
    P('### 本数を絞ったときの被覆（5 mm 刻み、最大の機種数）')
    P('')
    P('| 本数 k | 被覆できる機種数（余裕 6） | その L の組 |')
    P('|---|---|---|')
    for k, c, comb in best_k(ms, K['iv_tab']):
        P('| %d | %d | %s |' % (k, c, list(comb)))
    P('')
    P('割り当て（採用セット %s、各機種の許容範囲に入る最大の L）:' % kit)
    P('')
    for L in kit:
        who = [m['id'] for m in ms if m['kitL'] == L]
        P('- L = %d%s: %s' % (L, '（XL）' if L > L_ONE else '', '、'.join(who)))
    P('')
    P('どの L でも成立しない機種: %s。' % '、'.join(m['id'] for m in nf))
    P('')
    # ---- 剛性 ----
    P('## 3. 丸い柱の剛性（採用 L、10 N）')
    P('')
    P('「固定」「ピン」は両根元の曲げの拘束。「ねじり」は J = 982（重なり）／185（半円）。「ねじりなし複合」はピンの沈み + 重なりも 2 本の和（J = 370）でねじった場合。許容 1.5 mm。')
    P('')
    P('| 機種 | L | xp | reach | 札の下 | 沈み固定 | 沈みピン | ねじり | 逃げ 固定 | 逃げ ピン | 逃げ ピン＋ねじりなし複合 |')
    P('|---|---|---|---|---|---|---|---|---|---|---|')
    worst_c = worst_p = worst_pn = (0, None)
    for m in ms:
        W, L = m['W'], m['Luse']
        ta, tb = W / 2 - L, -W / 2 + L
        for p, d in zip(m['push'], m['defl']):
            if d is None:
                P('| %s | %.0f | %+.0f | %.1f | A が届かない | — | — | — | — | — | — |' % (m['id'], L, p['xp'], p['reach']))
                continue
            where = '丸' if ta <= p['xp'] <= tb else ('A のみ（半円）' if p['xp'] > tb else 'B のみ')
            P('| %s | %.0f | %+.0f | %.1f | %s | %.2f | %.2f | %.2f | %.2f | %.2f%s | %.2f%s |' % (
                m['id'], L, p['xp'], p['reach'], where, d['wc'], d['wp'], d['tw'], d['tot_c'], d['tot_p'],
                ' ✕' if d['tot_p'] > ALLOW else '', d['tot_pn'], ' ✕' if d['tot_pn'] > ALLOW else ''))
            if m['kitL'] is not None:
                if d['tot_c'] > worst_c[0]:
                    worst_c = (d['tot_c'], m['id'])
                if d['tot_p'] > worst_p[0]:
                    worst_p = (d['tot_p'], m['id'])
                if d['tot_pn'] > worst_pn[0]:
                    worst_pn = (d['tot_pn'], m['id'])
    P('')
    P('成立する 12 機種（採用キットあり）での最悪値: 固定 %.2f mm（%s）、ピン %.2f mm（%s）、ピン＋ねじりなし複合 %.2f mm（%s）。' % (worst_c[0], worst_c[1], worst_p[0], worst_p[1], worst_pn[0], worst_pn[1]))
    over_p = sorted(set(m['id'] for m in ms if m['kitL'] is not None for d in m['defl'] if d and d['tot_p'] > ALLOW))
    over_pn = sorted(set(m['id'] for m in ms if m['kitL'] is not None for d in m['defl'] if d and d['tot_pn'] > ALLOW))
    P('ピンで 1.5 を超える機種: %s。ピン＋ねじりなし複合で超える機種: %s。' % ('、'.join(over_p) or 'なし', '、'.join(over_pn) or 'なし'))
    P('固定の場合は全機種が 1.5 以下。根元の拘束（翼からの立ち上がり）が固定に近いかが効く。半円の向きが逆（平らな辺が z に直交）なら、半円 1 本の I は 68.6 mm⁴（上の向きの 0.28 倍）になり、この表は成り立たない。')
    P('')
    # ---- 配線 ----
    P('## 4. A の中の配線')
    P('')
    P('配線長 = (XR + 12 − xp) + 25（根元の立ち上がり）+ 15（札の中）。線は A（右の翼につながる半円）の中だけを通り、札も A に固定なので、翼の間隔が ±8 mm 変わっても線は動かず、余長は要らない（B は線に触れない）。確認: 問題なし。ただし、札が A 固定なので、実機の幅が公称から ±8 ずれると札とキーの x が ±4（左右対称にずれる場合）ずれる。キーの短い辺 8〜10 mm の機種（子機）では許容誤差 ±1.4〜2.4 を超える。')
    P('')
    P('| 機種 | W | 札 xp | 配線長 mm |')
    P('|---|---|---|---|')
    allw = []
    for m in ms:
        for p in m['push']:
            w = wire_len(m['W'], p['xp'])
            allw.append(w)
            P('| %s | %d | %+.0f | %.0f |' % (m['id'], m['W'], p['xp'], w))
    P('')
    P('範囲: %.0f〜%.0f mm。半円 D 形（高さ 5）の中に、束 2.4 mm と壁 1.0 の溝を、あり溝の歯と一緒に通せるかは、この計算では見ていない（`wire_route.py` は 5×10 角の溝の前提）。' % (min(allw), max(allw)))
    P('')
    # ---- タブ ----
    P('## 5. B の先の離すタブ')
    P('')
    P('タブは x が [tb − 8, tb]（tb = XL + L）、上へ 15。札のトンネルは xp ± 14、天井 11。x が重なれば衝突。解消するには L を増やす（タブの左端が最も右の札の右端 xp + 14 に届く tb ≥ xp_max + 22）。タブを左へずらすのは逆効果（トンネルに近づく）。右へずらすのは先の外になる。')
    P('')
    P('| 機種 | W | 採用 L | tb | タブの x | 札の x 範囲（最も右） | 衝突 | 右の翼までのすき間（XR − tb） |')
    P('|---|---|---|---|---|---|---|---|')
    for m in ms:
        W, L = m['W'], m['Luse']
        hits, need, gap, rng = tab_clash(W, L, m['push'])
        xmax = max(p['xp'] for p in m['push'])
        tb = -W / 2 + L
        P('| %s | %d | %.0f | %+.1f | %+.1f〜%+.1f | %+.0f〜%+.0f | %s | %.1f%s |' % (
            m['id'], W, L, tb, rng[0], rng[1], xmax - PEB_H, xmax + PEB_H,
            ('あり（xp=%s。L を %.0f 増やす）' % (','.join('%+.0f' % h for h in hits), need)) if hits else 'なし',
            gap, ' 翼に当たる' if gap < 0 else (' 10 未満' if gap < TIP_CLEAR - 1e-9 else '')))
    P('')
    P('L > W − 10 になる機種（上の表で採用 L = W − 10 としたもの）は、W − 10 では札の下に柱が足りない。仮に L = L_req（+ タブの 2）まで伸ばした場合の右の翼との関係（タブの x が [tb−8, tb]、翼は x が XR〜XR+24）:')
    P('')
    P('| 機種 | W | L = L_req+（タブ込み） | tb | XR | tb − XR | 右の翼に入るか |')
    P('|---|---|---|---|---|---|---|')
    for m in nf:
        W = m['W']
        L = m['lreq_tab']
        tb = -W / 2 + L
        d = tb - W / 2
        P('| %s | %d | %.1f | %+.1f | %+.1f | %+.1f | %s |' % (m['id'], W, L, tb, W / 2, d, 'タブが翼に入る' if d > 0 else ('入らないが 10 mm の余裕を切る（すき間 %.1f）' % -d)))
    P('')
    # ---- 狭い機種 ----
    P('## 6. 狭い機種と L = 150')
    P('')
    P('L ≤ W − 10 を満たさない機種（L_req > W − 10）。最大の L = W − 10 のとき、札ごとに何が足りないか（余裕 20 に対する A、B の先の不足 mm。余裕 6 を引いた残りが 0 を超えると、殻が柱からはみ出す）:')
    P('')
    P('| 機種 | W | L_req | 最大 L = W−10 | 札 xp | A の不足 | B の不足 | 状態 |')
    P('|---|---|---|---|---|---|---|---|')
    for m in nf:
        for p in m['push']:
            sa, sb = shorts(m['W'], m['hi'], p['xp'])
            P('| %s | %d | %.1f | %.0f | %+.0f | %.1f | %.1f | %s |' % (m['id'], m['W'], m['lreq'], m['hi'], p['xp'], sa, sb, grade(m['W'], m['hi'], p['xp'])))
    P('')
    P('L = 150 一律のとき、先が反対側の側面線を越える量（L − W）。W − 10 を超える機種は、先が翼にぶつかる（越える量が正なら翼の中、−10〜0 は余裕不足）:')
    P('')
    P('| 機種 | W | L − W | 判定 |')
    P('|---|---|---|---|')
    for m in ms:
        if 150 > m['hi']:
            P('| %s | %d | %+.0f | %s |' % (m['id'], m['W'], 150 - m['W'], '翼にぶつかる' if 150 > m['W'] else '側面線の内だが 10 未満'))
    P('')
    # ---- 設計者向け要約 ----
    P('## 7. 設計者向けの数値')
    P('')
    P('- 成立する 12 機種は、キット長 %s の %d 種類で足りる（L_req を満たしタブも入らない）。一体で印刷できるのは %s。XL キット（L > 150）は %s の長さ。' % (kit, len(kit), [k for k in kit if k <= L_ONE], [k for k in kit if k > L_ONE]))
    P('- 成立しない機種と理由:')
    for m in nf:
        if m['spacing'] is not None and m['spacing'] < PEB:
            why = 'L_req %.1f > W−10 = %.0f。さらに札の間隔 %.0f < 殻 28' % (m['lreq'], m['hi'], m['spacing'])
        else:
            why = 'L_req %.1f > W−10 = %.0f（%.1f 足りない）' % (m['lreq'], m['hi'], m['lreq'] - m['hi'])
        P('  - %s（W %d）: %s' % (m['id'], m['W'], why))
    P('- 成立する機種の窓幅（W−10−L_req）: ' + '、'.join('%s %.1f' % (m['id'], m['hi'] - m['lreq']) for m in fe) + '。')
    tol = [m['id'] for m in fe if m['tol_ok']]
    P('- 翼の間隔の変動 ±8 mm（§8 の仮定）を許すには、採用 L が max(L_A, L_B + 8 + 2) 以上、W − 18 以下に入る必要がある。入る機種: %s。それ以外の %d 機種（%s）は、同じ L のまま幅が公称から +8 動くと B が札に届かず、−8 動くと先が反対の翼に近づきすぎる。' % ('、'.join(tol), len(fe) - len(tol), '、'.join(m['id'] for m in fe if not m['tol_ok'])))
    alt = K['pts_fin']
    if alt != kit:
        w_, tw_ = deflect(byid['ws2med']['W'], alt[0], 0.0, 38.0, True)
        P('- 代案 %s: ±8 を許せる区間の内側に点を取ると、最短キットが %d になり、vlme30、js1me、jq1me、ws2med が ±8 を許す。ただし重なりが短くなり、ws2med の指先の逃げ（固定）が %.2f mm で 1.5 を超える（%d では %.2f mm）。' % (alt, alt[0], w_ + tw_, kit[0], sum(deflect(byid['ws2med']['W'], kit[0], 0.0, 38.0, True))))
    P('- XL キット（L_req > 150、一体で印刷できない）: %s。一体に収まる機種でも、vlmwd505 は一体の上限 150 と L_req 146.5 の差が 3.5 mm しかない。' % '、'.join('%s（L_req %.1f）' % (m['id'], m['lreq']) for m in fe if m['lreq'] > L_ONE))
    P('- 指先の逃げ: 両根元が固定なら全機種 1.5 mm 以下（最悪 %.2f mm、%s）。ピンだと最悪 %.2f mm（%s）で、%s が 1.5 を超える。' % (worst_c[0], worst_c[1], worst_p[0], worst_p[1], '、'.join(over_p) or 'なし'))
    P('- 配線長: %.0f〜%.0f mm（A の中だけ。翼の間隔が変わっても動かない）。' % (min(allw), max(allw)))
    P('- 丸い柱は、`lane_press.py` の 5×10 角に比べて曲げの硬さが 0.59 倍。ねじりは、重なりが丸（J = 982）なら 5×10 角の組を 10×10 角とみなした値（1410）の 0.70 倍、継ぎ目が力を渡さなければ 370 で 0.26 倍。半円 1 本は 185 で、5×10 角 1 本（286）の 0.65 倍。')
    P('')
    P('## 8. データの食い違い・不明点')
    P('')
    P('- 札の数: fit は dearis、gbm2mka、gbm2ms に 3 本、gbm2m7 に解錠と話すの 2 本を置く。`intercoms.json` の `press` は通話・終了（gbm2m7 は話すだけ）。依頼文の「2 本」。fit の本数で計算した。')
    P('- `main_side` は gbm2mka、wk2me が None。R と仮定。')
    P('- 根元の位置: 依頼文は側面線から 12 外、`lane_press.py`・`wire_route.py` は 19 外。12 を使った。根元を 19 にすると、梁が 14 mm 長くなり、採用キットでの最悪の逃げは固定 1.66 mm（1.5 を超える）、ピン 2.67 mm になる（12 では 1.42 / 2.24）。根元の位置が結果を左右するので、翼の実寸で決める必要がある。')
    P('- 子機 4 機種は、札の間隔が 10〜24 mm で、殻 28 mm と衝突する。fit は `reach` が違う（別の行）のでずらしているが、柱が 1 本のこの案では同じ軸に載る。')
    P('- 半円の向き、重なりのねじりが丸 1 本として働くか（継ぎ目の力の受け渡し）、根元の曲げの拘束（固定かピンか）は、データがなく仮定した。')
    P('- 「ラチェット ±8」は、実機の幅（翼の間隔）が公称 W から ±8 動くことと解釈した。札と A は右の側面に固定、B は左の側面に固定と置いたので、B の要求長に +8、上限 W−10 に −8 が効き、札とキーの x は ±4 ずれる。違う意味なら、§7 の ±8 の判断が変わる。')
    P('')
    return '\n'.join(out) + '\n'


# ======================================================================
# relaxed: A は全ての札のトンネルを通り抜ける。B は札まで届かなくてよい（L_B を L_A と別に選ぶ）
# ======================================================================
RELAX_CLEAR = 22.0      # relaxed: 翼の根元の丸い鞍（側面線の内側 10.8 mm まで丸）のため、先は反対の側面線から 22 以上内側
ADJ = 4.0               # 翼の間隔の調整で B の先が札に対して動く量（片側 mm）
OVERLAP_MIN = 40.0      # A と B の重なり（レールのかみ合い）の下限
LB_LIST = [60, 80, 100, 120, 150]


def lb_allowed(m, LA):
    """L_B（整数 mm）の許容集合と、窓の端（重なり ≥ 40、先が W−10 以内）、札のトンネルの禁止帯 tb ∈ (xp−18, xp+26)。"""
    W = m['W']
    xl = -W / 2
    lo = math.ceil(W - LA + OVERLAP_MIN - 1e-9)
    hi = math.floor(W - RELAX_CLEAR + 1e-9)
    out = []
    for LB in range(lo, hi + 1):
        tb = xl + LB
        if all(not (p['xp'] - PEB_H - ADJ < tb < p['xp'] + PEB_H + TAB_W + ADJ) for p in m['push']):
            out.append(LB)
    return out, lo, hi


def lb_reason(m, LA, LB):
    ok, lo, hi = lb_allowed(m, LA)
    if LB in ok:
        return None
    if LB < lo:
        return '重なり<40'
    if LB > hi:
        return '>W−10'
    return '札のトンネル'


def pin_worst(m, LA, LB):
    """ピン＋ねじり（重なり丸）の最悪札。None は A が札に届かない。"""
    W = m['W']
    ta = W / 2 - LA
    w = 0.0
    for p in m['push']:
        if ta > p['xp'] + 1e-9:
            return None
        wp, tw = deflect(W, LA, p['xp'], p['reach'], False, LB=LB)
        w = max(w, wp + tw)
    return w


def evaluate(m, LA, LB):
    W = m['W']
    ta, tb = W / 2 - LA, -W / 2 + LB
    res = []
    for p in m['push']:
        xp = p['xp']
        if ta > xp + 1e-9:
            res.append(None)
            continue
        wc, tw = deflect(W, LA, xp, p['reach'], True, LB=LB)
        wp, _ = deflect(W, LA, xp, p['reach'], False, LB=LB)
        _, twn = deflect(W, LA, xp, p['reach'], True, J_full=J_NOCOMP, LB=LB)
        full = (ta <= xp - PEB_H + 1e-9) and (tb >= xp + PEB_H - 1e-9)
        res.append(dict(xp=xp, reach=p['reach'], wc=wc, wp=wp, tw=tw, twn=twn, c=wc + tw, p=wp + tw, pn=wp + twn, full=full))
    return res


def best_lb(m, LA):
    ok, lo, hi = lb_allowed(m, LA)
    if not ok:
        return None
    cand = ok[::2] if len(ok) > 40 else ok
    scored = []
    for LB in cand:
        v = pin_worst(m, LA, LB)
        if v is None:
            return None
        scored.append((v, -LB, LB))
    v0, _, b0 = min(scored)
    near = [x for x in ok if abs(x - b0) <= 2]
    sc = sorted((pin_worst(m, LA, x), -x, x) for x in near)
    return sc[0][2]


def need_numbers(d, crit):
    """逃げが 1.5 を超える札について、足りない分を数値で。crit: 'p'（ピン＋複合ねじり）か 'pn'（ピン＋ずれ継ぎ目のねじり）。"""
    w = d['wp']
    t = d['tw'] if crit == 'p' else d['twn']
    tot = w + t
    k_all = tot / ALLOW                                   # 曲げとねじりの両方を同じ倍率で硬くする
    k_b = w / (ALLOW - t) if ALLOW > t else None          # 曲げだけ
    k_t = t / (ALLOW - w) if ALLOW > w else None          # ねじりだけ
    r = d['reach'] * math.sqrt((ALLOW - w) / t) if ALLOW > w else None   # ねじりの逃げは reach² に比例（トルク × 腕）
    return dict(tot=tot, k_all=k_all, d_all=D * k_all ** 0.25, k_b=k_b, k_t=k_t, r=r, fixed=d['c'] if crit == 'p' else None)


def relaxed(ms, byid):
    R = {}
    feasA = [m for m in ms if m['la'] <= m['hi'] + 1e-9]
    ivA = [(m['id'], m['la'], min(m['hi'], 200.0)) for m in feasA]
    kitA, _ = stab(ivA, None, None)
    kitA = sorted(kitA)
    for m in ms:
        W = m['W']
        r = dict(id=m['id'], feasA=m['la'] <= m['hi'] + 1e-9)
        okA = [p for p in kitA if m['la'] - 1e-9 <= p <= m['hi'] + 1e-9]
        r['LA'] = max(okA) if okA else None
        LA = r['LA'] if r['LA'] is not None else m['hi']
        r['LAuse'] = LA
        ok, lo, hi = lb_allowed(m, LA)
        r['okB'], r['loB'], r['hiB'] = ok, lo, hi
        r['LB'] = best_lb(m, LA) if ok else None
        r['ev'] = evaluate(m, LA, r['LB']) if r['LB'] is not None else None
        # L_B 候補ごとの最悪（ピン＋複合ねじり）
        r['cand'] = {}
        for LB in LB_LIST:
            why = lb_reason(m, LA, LB)
            r['cand'][LB] = ('x', why) if why else ('v', pin_worst(m, LA, LB))
        # 床: L_A を W−10 まで伸ばしたときの最良（キットの刻みと無関係）
        if r['feasA']:
            okf, _, _ = lb_allowed(m, m['hi'])
            bl = best_lb(m, m['hi'])
            r['floor'] = (m['hi'], bl, pin_worst(m, m['hi'], bl) if bl is not None else None)
        # 5 mm 刻みの L_B ごとの合否（標準 L_B の検討用）
        r['grid'] = {}
        if r['feasA']:
            for LB in range(40, 201, 5):
                if LB in ok:
                    ev = evaluate(m, LA, LB)
                    if None in ev:
                        continue
                    r['grid'][LB] = (max(e['c'] for e in ev), max(e['p'] for e in ev), max(e['pn'] for e in ev))
        R[m['id']] = r
    return kitA, R


def min_cover(models, allowed, kmax=4):
    import itertools
    grid = list(range(40, 201, 5))
    for k in range(1, kmax + 1):
        best = None
        for comb in itertools.combinations(grid, k):
            cov = [i for i in models if any(c in allowed[i] for c in comb)]
            if best is None or len(cov) > best[0] or (len(cov) == best[0] and sum(comb) > sum(best[1])):
                best = (len(cov), comb)
        if best[0] == len(models):
            return k, best[1], best[0]
    return kmax, best[1], best[0]


def md_relaxed(ms_in, byid_in, strict_ms, K, clear=22.0, cmp=None, saddle=10.8, geo_fix=False):
    global RELAX_CLEAR
    RELAX_CLEAR = clear
    ms = [dict(m, hi=m['W'] - clear) for m in ms_in]
    byid = {m['id']: m for m in ms}
    kitA, R = relaxed(ms, byid)
    out = []
    P = out.append
    nf_geo = []
    P('## 【relaxed】A だけが札の下まで届けばよい条件')
    P('')
    P('ユーザー承認の緩和条件。上の strict は、A と B の両方が全ての札のトンネルを通り抜ける条件だった。')
    P('')
    P('- 翼の根元は丸い鞍（丸の断面）で、側面線の内側 %.1f mm まで続き、半割れはそこから始まる。そのため各レーンの先は反対の側面線から %.0f mm 以上内側（L_A ≤ W − %.0f、L_B ≤ W − %.0f）。%s' % (saddle, clear, clear, clear, 'strict の W§10 は上の strict にそのまま残した。' if clear != 10 else ''))
    P('- A（右の翼、札と配線を持つ）: 先 ≤ 最も左の札 − 14 − 6。L_A_req = XR − (xp_left − 20)。L_A ≤ W − %.0f。L_A > 150 は XL キット。' % clear)
    P('- B（左の翼）: L_B は L_A と別に選ぶ。重なり（tb − ta）≥ 40、先 ≤ XR − 10（L_B ≤ W − 10）。B の先とタブ（幅 8、先の 4 左）が、どの札のトンネル（xp ± 14）にも、公称でも翼の間隔の調整 ±%.0f mm でも入らない。つまり tb ∈ (xp − 18, xp + 26) は禁止。L_B > 150 は XL。' % ADJ)
    P('- 札の下が「丸」= A と B の両方が札の殻の全幅（xp ± 14）にある。それ以外は半円 A だけ。')
    P('- 断面・梁・ねじりは strict と同じ式（直径 %g：半円 I = %.1f、重なり I = %.1f、J = %.0f／ずれ継ぎ目 %.0f、E = 3500、根元は翼の中心 = 側面線の 12 外、10 N）。' % (D, I_HALF, I_FULL, J_FULL, J_NOCOMP))
    P('- 逃げの合否は 1.5 mm。3 つの基準を並べた: 固定（両根元固定＋複合ねじり）、ピン（両根元ピン＋複合ねじり。`lane_press.py` と同じ基準で、これを主基準とする）、ピン＋ずれ継ぎ目（ピン＋ねじり J = %.0f）。' % J_NOCOMP)
    P('- L_B は、許容窓の中で、ピン（複合ねじり）の最悪の逃げが最小になる整数 mm を 1 mm 刻みで選んだ（同点なら長い方）。')
    P('')
    # ---- 総合表 ----
    P('### relaxed-1. 総合表')
    P('')
    P('L_A のキットは %s（L_A_req の許容範囲 [L_A_req, W−10] を最少の点で突く。最大の L_A を割り当て）。' % kitA)
    P('')
    P('| 機種 | W | 札 x | L_A_req | W−10 | 採用 L_A | L_B の許容窓（重なり≥40〜W−10、禁止帯を除く） | 選んだ L_B | 札の下 | 逃げ mm 固定 / ピン / ピン＋ずれ継ぎ目（最悪の札） | 判定 |')
    P('|---|---|---|---|---|---|---|---|---|---|---|')
    verdict = {}
    for m in ms:
        r = R[m['id']]
        W = m['W']
        xs = ', '.join('%+.0f' % p['xp'] for p in m['push'])
        reasons = []
        if not r['feasA']:
            reasons.append('L_A_req %.1f > W−10 = %.0f（%.1f 足りない）' % (m['la'], m['hi'], m['la'] - m['hi']))
        if m['spacing'] is not None and m['spacing'] < PEB:
            reasons.append('札の間隔 %.0f < 殻 28' % m['spacing'])
        if r['feasA'] and not r['okB']:
            reasons.append('L_B の許容窓が空')
        if r['okB']:
            segs = []
            a = r['okB'][0]
            prev = a
            for x in r['okB'][1:] + [None]:
                if x is None or x != prev + 1:
                    segs.append('%d〜%d' % (a, prev))
                    a = x
                prev = x if x is not None else prev
            win = '、'.join(segs)
        else:
            win = '空（%d〜%d に入る L_B が禁止帯のみ）' % (r['loB'], r['hiB']) if r['loB'] <= r['hiB'] else '空（重なり 40 と W−10 が両立しない）'
        ev = r['ev']
        pp = c = None
        if ev is None:
            dtxt = '—'
            where = '—'
            LBtxt = '—'
        else:
            LBtxt = '%d%s' % (r['LB'], '（XL）' if r['LB'] > L_ONE else '')
            if None in ev:
                dtxt = '—（A が札に届かない）'
                where = '—'
            else:
                c = max(e['c'] for e in ev)
                pp = max(e['p'] for e in ev)
                pn = max(e['pn'] for e in ev)
                dtxt = '%.2f / %.2f / %.2f' % (c, pp, pn)
                where = ', '.join('%+.0f:%s' % (e['xp'], '丸' if e['full'] else '半円') for e in ev)
                if pp > ALLOW and r['feasA']:
                    reasons.append('逃げ（ピン）%.2f > 1.5' % pp)
        geo_ok = r['feasA'] and r['okB'] and (m['spacing'] is None or m['spacing'] >= PEB)
        passP = geo_ok and ev is not None and None not in ev and max(e['p'] for e in ev) <= ALLOW + 1e-9
        passC = geo_ok and ev is not None and None not in ev and max(e['c'] for e in ev) <= ALLOW + 1e-9
        passN = geo_ok and ev is not None and None not in ev and max(e['pn'] for e in ev) <= ALLOW + 1e-9
        verdict[m['id']] = dict(geo=geo_ok, c=passC, p=passP, n=passN, reasons=reasons, pp=pp, cc=c, LA=r['LA'], LB=r['LB'], feasA=r['feasA'])
        v = '○' if passP else ('△ 固定なら○' if passC else '✕')
        if reasons:
            v += '（' + '；'.join(reasons) + '）'
        LAtxt = ('%d' % r['LA'] + ('（XL）' if r['LA'] > L_ONE else '')) if r['LA'] is not None else '—（W−10 = %.0f で計算）' % m['hi']
        nm = m['id'] + ('（子機）' if m['group'] == '子機' else '')
        P('| %s | %d | %s | %.1f | %.0f | %s | %s | %s | %s | %s | %s |' % (nm, W, xs, m['la'], m['hi'], LAtxt, win, LBtxt, where, dtxt, v))
    P('')
    P('「札の下」の丸／半円は、選んだ L_B での札ごとの状態。判定の ○ は「幾何が成立し、ピン（複合ねじり）の逃げが 1.5 mm 以下」。△ は固定なら 1.5 以下。')
    P('')
    # ---- L_B ごと ----
    P('### relaxed-2. L_B を変えたときの最悪の指先の逃げ（ピン＋複合ねじり、mm）')
    P('')
    P('採用 L_A（上の表）のまま L_B だけを変えた。「x」は許容外（理由つき）。最右列は 1 mm 刻みで探した最良。床 = L_A を W−10 まで伸ばし（キットの刻みを無視し）L_B も最良にした場合のピン最悪値（その L_A / L_B）。')
    P('')
    P('| 機種 | L_A | ' + ' | '.join('L_B=%d' % x for x in LB_LIST) + ' | 最良 L_B（逃げ） | 床（L_A / L_B → 逃げ） |')
    P('|---|---|' + '---|' * len(LB_LIST) + '---|---|')
    for m in ms:
        r = R[m['id']]
        if not r['feasA']:
            continue
        cells = []
        for LB in LB_LIST:
            t, v = r['cand'][LB]
            cells.append('x（%s）' % v if t == 'x' else ('—' if v is None else '%.2f%s' % (v, ' ✕' if v > ALLOW else '')))
        best = '—' if r['LB'] is None else '%d → %.2f' % (r['LB'], pin_worst(m, r['LAuse'], r['LB']))
        fl = r['floor']
        flt = '—' if fl[1] is None else '%d / %d → %.2f' % (fl[0], fl[1], fl[2])
        P('| %s | %d | %s | %s | %s |' % (m['id'], r['LAuse'], ' | '.join(cells), best, flt))
    P('')
    # ---- キット ----
    P('### relaxed-3. キット長のセット')
    P('')
    feas_ids = [m['id'] for m in ms if R[m['id']]['feasA']]
    P('- L_A: %s の %d 種類。割り当て:' % (kitA, len(kitA)))
    for L in kitA:
        P('  - L_A = %d%s: %s' % (L, '（XL）' if L > L_ONE else '', '、'.join(i for i in feas_ids if R[i]['LA'] == L)))
    geo_ids = [i for i in feas_ids if R[i]['okB'] and (byid[i]['spacing'] is None or byid[i]['spacing'] >= PEB)]
    allowed_geo = {i: set(R[i]['grid'].keys()) for i in geo_ids}
    allowed_p = {i: {k for k, v in R[i]['grid'].items() if v[1] <= ALLOW} for i in geo_ids}
    allowed_c = {i: {k for k, v in R[i]['grid'].items() if v[0] <= ALLOW} for i in geo_ids}
    P('- L_B（5 mm 刻み）。B の標準長を何種類で全機種に当てられるか（A が通る %d 機種が対象）:' % len(geo_ids))
    for nm, al in (('幾何だけ', allowed_geo), ('幾何＋固定の逃げ ≤ 1.5', allowed_c), ('幾何＋ピンの逃げ ≤ 1.5', allowed_p)):
        k, comb, cov = min_cover(geo_ids, al)
        single = [x for x in range(40, 201, 5) if all(x in al[i] for i in geo_ids)]
        P('  - %s: 単一の L_B で全機種に当たる値 = %s。最少 %d 種類 %s で %d / %d 機種。' % (nm, single if single else 'なし', k, list(comb), cov, len(geo_ids)))
    P('  - 単一の L_B = 100: 許容外の機種 = %s。' % ('、'.join('%s（%s）' % (i, lb_reason(byid[i], R[i]['LAuse'], 100)) for i in geo_ids if lb_reason(byid[i], R[i]['LAuse'], 100)) or 'なし'))
    P('')
    # ---- 合否 ----
    P('### relaxed-4. 合否と、落ちる機種の理由')
    P('')
    cnt = lambda key: sum(1 for i in verdict if verdict[i][key])
    s_c = sum(1 for m in strict_ms if m['kitL'] is not None and all(d and d['tot_c'] <= ALLOW for d in m['defl']))
    s_p = sum(1 for m in strict_ms if m['kitL'] is not None and all(d and d['tot_p'] <= ALLOW for d in m['defl']))
    s_n = sum(1 for m in strict_ms if m['kitL'] is not None and all(d and d['tot_pn'] <= ALLOW for d in m['defl']))
    s_g = sum(1 for m in strict_ms if m['kitL'] is not None)
    P('| 基準（19 機種中） | strict | relaxed |')
    P('|---|---|---|')
    P('| 幾何が成立（札の下まで届く、札の間隔 ≥ 殻） | %d | %d |' % (s_g, cnt('geo')))
    P('| 固定＋複合ねじり ≤ 1.5 | %d | %d |' % (s_c, cnt('c')))
    P('| ピン＋複合ねじり ≤ 1.5（主基準） | %d | %d |' % (s_p, cnt('p')))
    P('| ピン＋ずれ継ぎ目のねじり ≤ 1.5 | %d | %d |' % (s_n, cnt('n')))
    P('')
    P('strict の数は、成立した 12 機種のうち、基準を満たす機種数（strict の判定は幾何だけで、逃げは別に評価した）。')
    P('')
    P('落ちる機種（主基準 = ピン＋複合ねじり）と理由:')
    P('')
    fails = [m for m in ms if not verdict[m['id']]['p']]
    for m in fails:
        P('- %s（W %d）: %s' % (m['id'], m['W'], '；'.join(verdict[m['id']]['reasons']) or '—'))
    P('')
    worst = (0, None, None)
    worst_c = (0, None)
    for m in ms:
        if verdict[m['id']]['geo'] and R[m['id']]['ev'] and None not in R[m['id']]['ev']:
            for e in R[m['id']]['ev']:
                if e['p'] > worst[0]:
                    worst = (e['p'], m['id'], e['xp'])
                if e['c'] > worst_c[0]:
                    worst_c = (e['c'], m['id'])
    P('幾何が成立する機種での最悪: ピン %.2f mm（%s、札 %+.0f）、固定 %.2f mm（%s）。' % (worst[0], worst[1], worst[2], worst_c[0], worst_c[1]))
    P('')
    # ---- 逃げだけで落ちる ----
    P('### relaxed-5. 逃げだけで落ちる機種の対策（数値）')
    P('')
    defl_only = [m for m in ms if verdict[m['id']]['geo'] and not verdict[m['id']]['p']]
    if not defl_only:
        P('なし（幾何が成立する機種は、主基準のピン＋複合ねじりで全て 1.5 mm 以下）。')
        P('')
    else:
        P('最悪の札について、ピン＋複合ねじり（主基準）が 1.5 mm になるために必要な量。曲げ（EI）とねじり（GJ）は断面の直径 d の 4 乗に比例するので、両方を同じ倍率 k にするのに要る直径 = §D§ × k^(1/4)。曲げだけ・ねじりだけを硬くする倍率（kb、kt）は、もう一方を今のままにした場合。ねじりの逃げは reach の 2 乗に比例（トルクも腕も reach）なので、reach を縮めて足りる値も出した。「—」は、他方の成分だけで 1.5 を超えていて、その手段では届かない。')
        P('')
        P('| 機種 | 最悪の札 xp | reach | 現在 固定 / ピン / ピン＋ずれ継ぎ目 | 必要な硬さ倍率 k（曲げ・ねじり両方） | 直径 d | 曲げだけ kb | ねじりだけ kt | 足りる reach |')
        P('|---|---|---|---|---|---|---|---|---|')
        for m in defl_only:
            ev = R[m['id']]['ev']
            e = max(ev, key=lambda x: x['p'])
            n = need_numbers(e, 'p')
            f = lambda v, fmt='%.2f': '—' if v is None else fmt % v
            P('| %s | %+.0f | %.1f | %.2f / %.2f / %.2f | %.2f | %.1f mm | %s | %s | %s mm |' % (m['id'], e['xp'], e['reach'], e['c'], e['p'], e['pn'], n['k_all'], n['d_all'], f(n['k_b']), f(n['k_t']), f(n['r'], '%.1f')))
        P('')
        P('固定の根元（両根元が曲げに対して固定、複合ねじり）なら、これらのうち固定の逃げが 1.5 以下の機種は上の表の「△ 固定なら○」。固定の根元と複合ねじりが両立するかは、翼の立ち上がりと継ぎ目の実物で確かめる必要がある。')
        P('')
    sl = [m for m in ms if verdict[m['id']]['geo'] and verdict[m['id']]['p'] and not verdict[m['id']]['n']]
    if sl:
        P('ピンの基準は通るが、ずれ継ぎ目のねじり（J = §J§）では 1.5 を超える機種（k は両方を同じ倍率で硬くする倍率）: ' + '、'.join('%s（k = %.2f、d = %.1f mm）' % (m['id'], need_numbers(max(R[m['id']]['ev'], key=lambda x: x['pn']), 'pn')['k_all'], need_numbers(max(R[m['id']]['ev'], key=lambda x: x['pn']), 'pn')['d_all']) for m in sl) + '。')
        P('')
    if geo_fix:
        sf = [m for m in ms if verdict[m['id']]['geo'] and verdict[m['id']]['p'] and not verdict[m['id']]['n']]
        if sf:
            P('ずれ継ぎ目のねじりで 1.5 を超える機種の数値:')
            P('')
            P('| 機種 | ピン＋ずれ継ぎ目 mm | 硬さ倍率 k（曲げ・ねじり両方） | 直径 d | ねじりだけ kt | 足りる reach |')
            P('|---|---|---|---|---|---|')
            for m in sf:
                e = max(R[m['id']]['ev'], key=lambda x: x['pn'])
                n = need_numbers(e, 'pn')
                P('| %s | %.2f | %.2f | %.1f mm | %s | %s |' % (m['id'], e['pn'], n['k_all'], n['d_all'], '—' if n['k_t'] is None else '%.2f' % n['k_t'], '—' if n['r'] is None else '%.1f mm' % n['r']))
            P('')
        gf = [m for m in ms if not verdict[m['id']]['geo']]
        if gf:
            P('幾何が成立しない機種の数値（L_A_req = W/2 − xp_left + 殻幅/2 + 余裕 ≤ W − 10 を成立させるのに要る量）:')
            P('')
            P('| 機種 | W | xp_left | 札の間隔 | L_A_req | W−10 | 足りない mm | 殻幅の上限（余裕 6） | 殻幅の上限（余裕 0） | 殻幅の上限（間隔） | 先の余裕 c（W−c）で足りる値 |')
            P('|---|---|---|---|---|---|---|---|---|---|---|')
            for m in gf:
                xmin = min(p['xp'] for p in m['push'])
                w6 = 2 * (m['hi'] - m['W'] / 2 + xmin - MARGIN)
                w0 = 2 * (m['hi'] - m['W'] / 2 + xmin)
                sp = '%.0f' % m['spacing'] if m['spacing'] is not None else '—'
                P('| %s | %d | %+.0f | %s | %.1f | %.0f | %.1f | %s | %s | %s | %.1f |' % (m['id'], m['W'], xmin, sp, m['la'], m['hi'], m['la'] - m['hi'], ('%.0f' % w6) if w6 > 0 else '不可', ('%.0f' % w0) if w0 > 0 else '不可', sp, m['W'] - m['la']))
            P('')
            P('殻幅の上限は、札の殻を細くして L_A_req を縮める場合の値（「不可」は殻幅 0 でも届かない）。間隔の列は、2 つ以上の札があるとき殻が間隔以下でないと置けない。先の余裕 c は、先が反対の側面線から c mm 内側まで来てよい場合（負は側面線の外へ出る）。L_B 側は、重なり 40 と先 W−10 を両立するには W ≥ 60 が要る。')
            P('')
    P('### relaxed-6. 仮定')
    P('')
    P('- 翼の間隔の調整 ±4 mm は、B の先（とタブ）が札に対して動く量として、禁止帯の幅（前に 4、後ろに 4）にだけ使った。重なり ≥ 40 は公称で見ており、−4 mm 調整時の重なりは 36 になる。')
    P('- B の先が札と札の間、または全ての札の左で止まる解も許した（禁止帯の外なら可）。B が札を通り抜けない札は A の半円だけで押すので、札の下は「半円」と表示される。')
    P('- 札の 28 mm 殻の補強、半円の向き、根元の拘束、ずれ継ぎ目の有無は strict と同じ仮定。')
    P('')
    cl = '%d' % clear
    for k in range(len(out)):
        out[k] = out[k].replace('W−10', 'W−' + cl).replace('W − 10', 'W − ' + cl).replace('XR − 10', 'XR − ' + cl)
    if cmp is not None:
        P('### relaxed-7. 先の余裕 W−10 と W−22 の比較')
        P('')
        P('| 基準（19 機種中） | strict（W−10） | relaxed（W−10） | relaxed（W−22、本節） |')
        P('|---|---|---|---|')
        cv = cmp['verdict']
        for lab, key, sv in (('幾何が成立', 'geo', s_g), ('固定＋複合ねじり ≤ 1.5', 'c', s_c), ('ピン＋複合ねじり ≤ 1.5（主基準）', 'p', s_p), ('ピン＋ずれ継ぎ目のねじり ≤ 1.5', 'n', s_n)):
            P('| %s | %d | %d | %d |' % (lab, sv, sum(1 for i in cv if cv[i][key]), cnt(key)))
        P('')
        P('relaxed（W−10）の L_A キット: %s。relaxed（W−22）: %s。' % (cmp['kitA'], kitA))
        P('')
        P('| 機種 | relaxed W−10: L_A / L_B / 逃げ 固定・ピン | 判定 | relaxed W−22: L_A / L_B / 逃げ 固定・ピン | 判定 |')
        P('|---|---|---|---|---|')
        sym = lambda v: '○' if v['p'] else ('△' if v['c'] else '✕')
        def cell(v):
            if v['LA'] is None or v['pp'] is None:
                return '—'
            return '%d / %s / %.2f・%.2f' % (v['LA'], v['LB'], v['cc'], v['pp'])
        for i in cv:
            P('| %s | %s | %s | %s | %s |' % (i, cell(cv[i]), sym(cv[i]), cell(verdict[i]), sym(verdict[i])))
        P('')
        P('○ = 幾何が成立しピン（複合ねじり）≤ 1.5、△ = 固定なら ≤ 1.5、✕ = 幾何不成立または固定でも超える。「—」は L_A が届かず計算していない。')
        P('')
        lost = [i for i in cv if cv[i]['geo'] and not verdict[i]['geo']]
        P('W−22 にすると幾何が成立しなくなる機種（W−10 では成立）: %s。理由はどれも L_A_req > W−22（足りない量は下の表）。' % ('、'.join(lost) or 'なし'))
        P('')
        P('| 機種 | W | L_A_req | W−10 | W−22 | W−22 に対する不足 |')
        P('|---|---|---|---|---|---|')
        for i in lost:
            m = byid[i]
            P('| %s | %d | %.1f | %d | %d | %.1f |' % (i, m['W'], m['la'], m['W'] - 10, m['W'] - 22, m['la'] - (m['W'] - 22)))
        P('')
    return '\n'.join(out).replace('W§10', 'W − 10').replace('§D§', '%g' % D).replace('§J§', '%.0f' % J_NOCOMP) + '\n', R, kitA, verdict


def combine(strict_text, relaxed_text, ms, R, kitA, verdict, strict_ms):
    lines = strict_text.split('\n')
    body = []
    for ln in lines[1:]:
        if ln.startswith('### '):
            body.append('#### ' + ln[4:])
        elif ln.startswith('## '):
            body.append('### strict-' + ln[3:])
        else:
            body.append(ln)
    head = ['# 丸い柱（直径 10 の D 形 2 本）の全機種スイープ', '', '`calc/column_sweep.py` が生成する。2 つの条件を並べる。', '',
            '- strict: A と B の両方が、全ての札のトンネルを通り抜ける（L_A = L_B = L）。', '- relaxed: A だけが全ての札を通り抜け、B の長さ L_B は別に選ぶ（ユーザー承認）。', '']
    return '\n'.join(head) + '\n## 【strict】旧条件' + '\n' + '\n'.join(body).replace('\n\n\n', '\n\n') + '\n' + relaxed_text


# ======================================================================
# v31b: 柱 ø11、鞍が側面線の内側 4.8 mm まで。先の余裕は W−10 に戻る。strict と relaxed の両方
# ======================================================================
def strict_compact(ms, K):
    """strict（A も B も L で、全ての札の下を通る）の総合表。"""
    out = []
    P = out.append
    P('A と B が同じ L で、全ての札のトンネルを通り抜ける（札の下は全て丸）。L_req = max(L_A, L_B)（札の端の余裕 6）、タブの 2 を足した下限 L_req+、上限 W−10。')
    P('')
    P('| 機種 | W | 札 x | L_req | W−10 | 採用 L | 逃げ mm 固定 / ピン / ピン＋ずれ継ぎ目（最悪の札） | 判定 |')
    P('|---|---|---|---|---|---|---|---|')
    fail = []
    cnt = dict(geo=0, c=0, p=0, n=0)
    for m in ms:
        reasons = []
        if not m['feasible']:
            reasons.append('L_req %.1f > W−10 = %.0f（%.1f 足りない）' % (m['lreq'], m['hi'], m['lreq'] - m['hi']))
        elif m['kitL'] is None:
            reasons.append('L_req+ %.1f > W−10 = %.0f' % (m['lreq_tab'], m['hi']))
        if m['spacing'] is not None and m['spacing'] < PEB:
            reasons.append('札の間隔 %.0f < 殻 28' % m['spacing'])
        geo = not reasons
        dd = [d for d in m['defl'] if d]
        xs = ', '.join('%+.0f' % p['xp'] for p in m['push'])
        if dd and len(dd) == len(m['defl']):
            c = max(d['tot_c'] for d in dd)
            pp = max(d['tot_p'] for d in dd)
            pn = max(d['tot_pn'] for d in dd)
            dtxt = '%.2f / %.2f / %.2f' % (c, pp, pn)
        else:
            c = pp = pn = None
            dtxt = '—'
        ok_c = geo and c is not None and c <= ALLOW + 1e-9
        ok_p = geo and pp is not None and pp <= ALLOW + 1e-9
        ok_n = geo and pn is not None and pn <= ALLOW + 1e-9
        cnt['geo'] += geo
        cnt['c'] += ok_c
        cnt['p'] += ok_p
        cnt['n'] += ok_n
        if geo and not ok_p:
            reasons.append('逃げ（ピン）%.2f > 1.5' % pp)
            fail.append(m)
        v = '○' if ok_p else ('△ 固定なら○' if ok_c else '✕')
        if reasons:
            v += '（' + '；'.join(reasons) + '）'
        L = ('%d' % m['kitL'] + ('（XL）' if m['kitL'] > L_ONE else '')) if m['kitL'] is not None else '—'
        P('| %s | %d | %s | %.1f | %.0f | %s | %s | %s |' % (m['id'] + ('（子機）' if m['group'] == '子機' else ''), m['W'], xs, m['lreq'], m['hi'], L, dtxt, v))
    P('')
    P('L の最少セット（タブ込み）: %s。一体で刷れるのは %s。XL は %s。' % (K['kit'], [k for k in K['kit'] if k <= L_ONE], [k for k in K['kit'] if k > L_ONE]))
    P('')
    return out, cnt, fail


def v31b_text(ms, byid, K):
    cl = 10.0
    out = []
    P = out.append
    P('## 【v31b: ø11, 鞍 4.8 mm】')
    P('')
    P('柱の直径 11 mm（R = 5.5）、翼の根元の丸い鞍は側面線の内側 4.8 mm まで。先の余裕は W − 10 に戻る。strict（B も全ての札の下）と relaxed（A だけが全ての札を通り、L_B は別）の両方を出す。')
    P('')
    P('### v31b-0. 前提')
    P('')
    P('- 断面: 丸 I = πd⁴/64 = %.1f mm⁴、J = πd⁴/32 = %.0f mm⁴。半円 I = πR⁴/8 = %.1f mm⁴（円の中心まわり）、J = 0.296 R⁴ = %.1f mm⁴（Roark の近似）。ずれ継ぎ目（半円 + 半円）の J = %.0f mm⁴。ø10 の旧値は I = 491／245、J = 982／185。' % (I_FULL, J_FULL, I_HALF, J_HALF, J_NOCOMP))
    P('- E = 3500、G = 1300 MPa、10 N、許容 1.5 mm、根元は翼の中心 = 側面線の 12 外、殻 28、先端余裕 6、L_A ≤ 150 は一体（L + 30 ≤ 180）、それ以上は XL。')
    P('- 主基準は、**両根元ピン＋複合ねじり（重なり J = 丸）≤ 1.5**（`lane_press.py` と同じ基準）。固定の基準（両根元固定＋複合ねじり）と、ピン＋ずれ継ぎ目のねじり（J = 半円 + 半円）は、並べて報告する。')
    P('- 札は fit の全 `presses`（3 キーの機種は 3 本）。親機は右に統一（main_side が L の機種は x を反転、None は R と仮定）。札の位置は `runner_x`。')
    P('- 鞍の根元は丸で剛性が増えるが、計算には入れていない（安全側）。梁は、右の根元から左の根元までの 1 本の可変断面（半円／重なり = 丸／半円）。')
    P('')
    P('### v31b-1. strict（A と B が同じ L）')
    P('')
    lines, cnt_s, fail_s = strict_compact(ms, K)
    out.extend(lines)
    if fail_s:
        P('strict で逃げだけで落ちる機種の対策（ピン＋複合ねじり = 1.5 mm にするための量）:')
        P('')
        P('| 機種 | 最悪の札 xp | reach | 現在 固定 / ピン / ピン＋ずれ継ぎ目 | 硬さ倍率 k（曲げ・ねじり両方） | 直径 d | 曲げだけ kb | ねじりだけ kt | 足りる reach |')
        P('|---|---|---|---|---|---|---|---|---|')
        f = lambda v, fmt='%.2f': '—' if v is None else fmt % v
        for m in fail_s:
            worst = max(((d, p) for d, p in zip(m['defl'], m['push'])), key=lambda t: t[0]['tot_p'])
            d, p = worst
            e = dict(wp=d['wp'], tw=d['tw'], twn=d['tw_n'], reach=p['reach'], c=d['tot_c'])
            n = need_numbers(e, 'p')
            P('| %s | %+.0f | %.1f | %.2f / %.2f / %.2f | %.2f | %.1f mm | %s | %s | %s mm |' % (m['id'], p['xp'], p['reach'], d['tot_c'], d['tot_p'], d['tot_pn'], n['k_all'], n['d_all'], f(n['k_b']), f(n['k_t']), f(n['r'], '%.1f')))
        P('')
    P('')
    rtext, R, kitA, verdict = md_relaxed(ms, byid, ms, K, clear=cl, cmp=None, saddle=4.8, geo_fix=True)
    body = []
    for ln in rtext.split('\n'):
        if ln.startswith('### '):
            body.append('#### ' + ln[4:].replace('relaxed-', 'v31b-relaxed-'))
        elif ln.startswith('## '):
            body.append('### v31b-2. relaxed（A だけが全ての札を通る、L_B は別）')
        else:
            body.append(ln)
    out.extend(body)
    # まとめ
    cnt_r = dict(geo=sum(1 for v in verdict.values() if v['geo']), c=sum(1 for v in verdict.values() if v['c']),
                 p=sum(1 for v in verdict.values() if v['p']), n=sum(1 for v in verdict.values() if v['n']))
    P('### v31b-3. まとめ')
    P('')
    P('| 基準（19 機種中） | strict | relaxed |')
    P('|---|---|---|')
    P('| 幾何が成立 | %d | %d |' % (cnt_s['geo'], cnt_r['geo']))
    P('| 固定 ≤ 1.5 | %d | %d |' % (cnt_s['c'], cnt_r['c']))
    P('| ピン ≤ 1.5（主基準） | %d | %d |' % (cnt_s['p'], cnt_r['p']))
    P('| ピン＋ずれ継ぎ目 ≤ 1.5 | %d | %d |' % (cnt_s['n'], cnt_r['n']))
    P('')
    P('- L のキット（strict）: %s。L_A のキット（relaxed）: %s。' % (K['kit'], kitA))
    return '\n'.join(out) + '\n', dict(strict=cnt_s, relaxed=cnt_r, kitA=kitA, R=R, verdict=verdict, fail_s=fail_s)


if __name__ == '__main__':
    set_diameter(10.0)
    ms, byid, K = main()
    strict_text = md(ms, byid, K)
    _t10, _R10, kit10, ver10 = md_relaxed(ms, byid, ms, K, clear=10.0)
    rtext, R, kitA, verdict = md_relaxed(ms, byid, ms, K, clear=22.0, cmp=dict(verdict=ver10, kitA=kit10))
    text = combine(strict_text, rtext, ms, R, kitA, verdict, ms)
    set_diameter(11.0)
    ms2, byid2, K2 = main()
    t31, info31 = v31b_text(ms2, byid2, K2)
    text = text + '\n' + t31
    set_diameter(10.0)
    os.makedirs(os.path.join(H, 'results'), exist_ok=True)
    open(os.path.join(H, 'results/column_sweep.md'), 'w').write(text)
    print(t31)
