"""札 1 種類（指の距離 28.3 mm、指は札の中心から +10.2 mm）・対応 13 機種で、帯 A の長さ、帯 B の長さ、札のケーブル長、指先の逃げ（剛性）を計算し直す。
column_sweep.py の梁の計算を使う。柱 ø11、A は左の根元の下をくぐってよい（L_A ≤ W+12）、B の先は反対の側面線から 10 以上内側。"""
import math, sys
import column_sweep as cs

cs.set_diameter(11.0)
cs.RELAX_CLEAR = 10.0
REACH = float(sys.argv[1]) if len(sys.argv) > 1 else 28.3
DX = 10.2
DROP = {'ws2wd', 'wl1me', 'gbm2ms', 'gbm2m7', 'vlwd623'}
TALK_ONLY = {'vsmge20'}      # 11/24 ユーザー決定: VS-MGE20 は通話キーだけ押す
KIT_A = [92, 134, 155, 177, 222]
ms = [m for m in cs.load_models() if m['id'] not in DROP]
for m in ms:
    sgn = -1.0 if m['mirrored'] else 1.0
    if m['id'] in TALK_ONLY:
        m['push'] = [p for p in m['push'] if p['role'] == 'talk']
        for p in m['push']: p['key_x'] = -p['key_x']      # レールが下側になるので、取り付け部ごと 180° 回す（x 反転）
        m['mirrored'] = True
    m['push'] = sorted([dict(role=p['role'], xp=p['key_x'] - DX, key_x=p['key_x'], reach=REACH, finger=0.0) for p in m['push']], key=lambda q: q['xp'])
    m['la'], _ = cs.req(m['W'], m['push'])
    m['hi'] = m['W'] + 12.0
    m['kit'] = min([k for k in KIT_A if m['la'] - 1e-9 <= k <= m['hi'] + 1e-9], default=None)
out = []
print('| 機種 | W | 札の x | 帯A 下限〜上限 | 採用 A | 帯B 許容 | 採用 B | 逃げ 固定／ピン mm | ケーブル mm（札ごと） | 判定 |')
print('|---|---|---|---|---|---|---|---|---|---|')
for m in ms:
    W, A = m['W'], m['kit']
    ok, lo, hi = cs.lb_allowed(m, A)
    LB = cs.best_lb(m, A) if ok else None
    if LB is None:
        print('| %s | %.0f | %s | %.1f〜%.0f | %s | %s | なし | - | - | ✕ |' % (m['id'], W, ','.join('%+.1f' % p['xp'] for p in m['push']), m['la'], m['hi'], A, (lo, hi)))
        continue
    ev = cs.evaluate(m, A, LB)
    wc = max(e['c'] for e in ev); wp = max(e['p'] for e in ev)
    wires = ' / '.join('%.0f' % cs.wire_len(W, p['xp']) for p in m['push'])
    ok_ = '○' if wp <= cs.ALLOW else ('△固定のみ' if wc <= cs.ALLOW else '✕')
    out.append((m['id'], A, LB, wc, wp, ok_))
    print('| %s | %.0f | %s | %.1f〜%.0f | %s | %d〜%d | %d | %.2f／%.2f | %s | %s |' % (m['id'], W, ','.join('%+.1f' % p['xp'] for p in m['push']), m['la'], m['hi'], A, lo, hi, LB, wc, wp, wires, ok_))
allowed = {}
for m in ms:
    if m['kit'] is None: continue
    ok, lo, hi = cs.lb_allowed(m, m['kit'])
    allowed[m['id']] = set(ok)
k, comb, n = cs.min_cover([i for i in allowed if allowed[i]], allowed)
print('\n帯 B の最少キット長（5 mm 刻み、%d 機種中 %d 機種）: %d 種類 %s' % (len(allowed), n, k, comb))

# ---- 帯 B を 2 種類（70, 110）に絞ったとき、全機種の剛性が足りるか
print('\n帯 B を {70, 110} から選んだ場合（逃げ 固定／ピン、1.5 mm 以下で合格）')
for m in ms:
    if m['kit'] is None: continue
    ok, lo, hi = cs.lb_allowed(m, m['kit'])
    rs = []
    for LB in (70, 110):
        if LB in ok:
            ev = cs.evaluate(m, m['kit'], LB)
            if None in ev: continue
            rs.append((LB, max(e['c'] for e in ev), max(e['p'] for e in ev)))
    print(m['id'], ' '.join('B%d:%.2f／%.2f' % r for r in rs) if rs else '許容なし')
# ---- ケーブル長: 札ごとの必要長を、余りが X 以内の少ない種類でまとめる
need = sorted(cs.wire_len(m['W'], p['xp']) for m in ms if m['id'] != 'gbm2mka' for p in m['push'])
print('\nケーブルの必要長（mm）:', [round(x) for x in need])
for X in (20, 40, 60):
    pts, i = [], 0
    while i < len(need):
        top = need[i] + X
        pts.append(math.ceil(top / 5) * 5 if False else math.floor((need[i] + X) / 5) * 5)
        while i < len(need) and need[i] <= pts[-1]: i += 1
    print('余り %d 以内: %d 種類 %s' % (X, len(pts), pts))

# ---- 帯 B の最少キット長（トンネルの禁止帯と、ピン＋ねじりの逃げ ≤ 1.5 mm の両方を満たす長さ）
ok_set = {}
for m in ms:
    if m['kit'] is None or m['id'] == 'gbm2mka': continue
    ok, lo, hi = cs.lb_allowed(m, m['kit'])
    good = set()
    for LB in range(30, 201, 5):
        if LB in ok:
            ev = cs.evaluate(m, m['kit'], LB)
            if None not in ev and max(e['p'] for e in ev) <= cs.ALLOW:
                good.add(LB)
    ok_set[m['id']] = good
print('\n帯 B の許容（逃げ ≤ 1.5）:', {k: (min(v), max(v)) if v else None for k, v in ok_set.items()})
# 許容は連続区間なので、区間の貪欲法（右端で刺す）が厳密解
iv = sorted(((min(v), max(v), i) for i, v in ok_set.items() if v), key=lambda t: t[1])
comb, n = [], 0
for a, b, i in iv:
    if not comb or a > comb[-1]: comb.append(b)
k = len(comb); n = len(iv)
print('帯 B の最少キット長: %d 種類 %s（%d 機種）' % (k, comb, n))
for c in comb:
    print(c, [i for i in ok_set if c in ok_set[i]])
