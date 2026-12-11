"""札1種類（指の距離 28.3）の 14 機種で、帯 A に要る長さの範囲（下限＝一番遠い札まで届く、上限＝W+12）と、最少のキット長。"""
import json, math
f = {x['id']: x for x in json.load(open('results/fit_v20.json'))['blade 5×10']}
DROP = {'ws2wd', 'wl1me', 'gbm2ms', 'gbm2m7'}
TALK_ONLY = {'vsmge20'}
FLIP = set()                          # vlx70 は親機が左で、取り付け部ごと 180° 回すので、札は回さない
DX = 10.2
rows = []
for mid, x in f.items():
    if mid in DROP: continue
    F = x['fit']; W = float(F['W']); sgn = -1 if (x.get('main_side') == 'L' or mid in TALK_ONLY) else 1
    pr = [p for p in F['presses'] if mid not in TALK_ONLY or p['role'] == 'talk']
    xs = [sgn * p['x'] + (DX if mid in FLIP else -DX) for p in pr]
    lo = W / 2 - (min(xs) - 20.0)               # 親機は右に統一。A の先は、一番左の札の 20 mm 先まで
    rows.append((mid, W, lo, W + 12.0))
rows.sort(key=lambda r: r[3])
print('機種 W 下限 上限')
for r in rows: print('%-9s %5.0f %6.1f %6.1f %s' % (r[0], r[1], r[2], r[3], '' if r[2] <= r[3] else '✕ 下限>上限'))
ok = [r for r in rows if r[2] <= r[3]]
picks = []
for r in sorted(ok, key=lambda r: r[3]):
    if not picks or r[2] > picks[-1]:
        picks.append(math.floor(r[3]))
print('最少のキット長', picks)
for p in picks: print(p, [r[0] for r in ok if r[2] <= p <= r[3]])
