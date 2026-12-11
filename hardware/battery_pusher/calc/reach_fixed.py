"""札の本体を1種類（指の距離 r を固定）にしたとき、各機種でレールを置ける位置があるか。
前提: 指は押すキーの面の中（縁から M 内側）に当てる。レール（半径 R、中心 y_r = 指の y + r）は、
全ボタンの y 帯とも画面の y 帯とも重ならず（余裕 C）、本体の y 範囲に収まる。"""
import json
R, C, M = 5.5, 1.0, 2.0
f = {x['id']: x for x in json.load(open('results/fit_v20.json'))['blade 5×10']}
ic = json.load(open('intercoms.json'))


def info(mid):
    F = f[mid]['fit']; I = ic[mid]
    keys = [(p['y'], p['h']) for p in F['presses'] if p.get('role') in ('talk', 'end', 'unlock', 'un') or True]
    bands = [(b['cy'] - b['h'] / 2, b['cy'] + b['h'] / 2) for b in I['buttons']]
    sc = I.get('screen')
    if sc: bands.append((sc[1] - sc[3] / 2, sc[1] + sc[3] / 2))
    return keys, bands, float(F['H'])


def feasible(mid, r):
    keys, bands, H = info(mid)
    lo = max(y - h / 2 + M for y, h in keys); hi = min(y + h / 2 - M for y, h in keys)
    if lo > hi: return False, 'キーの y が離れすぎ（指が全部のキーに当たる y がない）'
    y = lo
    while y <= hi + 1e-9:
        yr = y + r
        if abs(yr) + R <= H / 2 - 3 and all(yr + R + C <= b0 or yr - R - C >= b1 for b0, b1 in bands):
            return True, round(yr, 1)
        y += 0.25
    return False, 'レールの置き場がない'


if __name__ == '__main__':
    import sys
    rs = [x / 2 for x in range(16, 90)]
    for mid in f:
        ok = [r for r in rs if feasible(mid, r)[0]]
        rng = (min(ok), max(ok)) if ok else None
        print(mid, rng, '' if ok else feasible(mid, 20)[1], '  fit reach', [p['reach'] for p in f[mid]['fit']['presses']])
