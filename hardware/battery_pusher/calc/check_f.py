"""v17 F「ランナー」（帯 + 翼 + 走る札 1 枚）を、ベンチ UI の機種表（intercoms.json、19 機種）に当てはめる計算。

機種表の出どころ: firmware/xiao/calibration_ui/scene/monban_scene.js の INTERCOMS。外形は公開値、キー位置は推定（±10 mm 程度）、
rough の付いた機種は説明文だけからの仮置き。側面の断面のデータはない。ここで分かるのは「寸法の上で付くか」だけで、実機の確認ではない。

座標: 機種の中心が原点、x 右、y 上。mm。
使い方: python3 check_f.py  → results/fit_f.json と results/fit_f.md
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))

# --- v17 の形（fusion/cx2.py と同じ値）
L_BAND = 104.0        # 帯の 1 枚が、自分の側の縁から出る長さ
BAND_H = 10.0         # 帯の高さ
PIN, WING_W, WING_H = 6.0, 24.0, 64.0
ROOT = 28.0           # 帯の根元は縁から 28 外（翼の中）
OVERLAP_MIN = 28.0    # 2 枚の帯が重なる長さの下限
TAG_W, TAG_DN, TAG_UP = 30.0, 10.0, 40.0
D_BAND = 22.0         # 押す点から帯の中心まで（ランナーは固定）
TIP_R = 2.6
WING_DEPTH = 12.0     # 翼を全機種で同じ部品にしたときの奥行き
PAD_R = 4.0
PAD_IN = 13.0         # 翼の端からパッドの中心まで
SPEED = 80.0          # ランナーの速さの仮定 mm/s
POST_TRAVEL = 40.0    # 帯を斜めに掛けるとき、左右の留め位置の高さの差の上限（未設計の仮定）


def rect(b):
    return (b['cx'] - b['w'] / 2, b['cy'] - b['h'] / 2, b['cx'] + b['w'] / 2, b['cy'] + b['h'] / 2)


def overlap_1d(a0, a1, b0, b1):
    return max(0.0, min(a1, b1) - max(a0, b0))


def press_point(b):
    return (b.get('px', b['cx']), b.get('py', b['cy']))


def check(mid, s, L_BAND=L_BAND):
    W, H, D = s['W'], s['H'], s['D']
    xl, xr, yb, yt = -W / 2, W / 2, -H / 2, H / 2
    out = {'id': mid, 'name': s['name'], 'group': s['group'], 'W': W, 'H': H, 'D': D, 'rough': bool(s.get('rough')),
           'problems': [], 'cautions': []}
    P, C = out['problems'], out['cautions']
    roles = set(s['press']) | {'unlock'}
    keys = [b for b in s['buttons'] if b['role'] in roles]
    others = [b for b in s['buttons'] if b['role'] not in roles]
    out['keys'] = [dict(label=b['label'], role=b['role'], x=press_point(b)[0], y=press_point(b)[1], w=b['w'], h=b['h']) for b in keys]

    # 1. 幅: 重なりと、帯の先が反対の翼からはみ出さないか
    ov = 2 * L_BAND - W
    stick = L_BAND - (W + ROOT)
    out['overlap'] = ov
    if ov < OVERLAP_MIN:
        P.append('幅が広すぎる: 帯の重なり %.0f mm（下限 %.0f）。帯 1 枚 %.0f mm 以上が要る' % (ov, OVERLAP_MIN, (W + OVERLAP_MIN) / 2))
    if stick > 0:
        P.append('幅が狭すぎる: 帯の先が反対の翼から %.0f mm はみ出す' % stick)

    # 2. キーの高さ: 1 本の水平な帯で全部押せるか
    lo = max(press_point(b)[1] - (b['h'] / 2 - TIP_R - 1.0) for b in keys)     # 押す高さの下限（どのキーにも先が乗る）
    hi = min(press_point(b)[1] + (b['h'] / 2 - TIP_R - 1.0) for b in keys)
    ys = [press_point(b)[1] for b in keys]
    xs = [press_point(b)[0] for b in keys]
    tilt = 0.0
    if lo <= hi:
        yk = min(max(sum(ys) / len(ys), lo), hi)
        out['rows'] = 1
    else:
        out['rows'] = 2
        dx, dy = max(xs) - min(xs), ys[xs.index(max(xs))] - ys[xs.index(min(xs))]
        if dx < 20:
            P.append('キーが縦に並ぶ（高さの差 %.0f mm、横の差 %.0f mm）: 水平の帯 1 本と札 1 枚では押せない' % (max(ys) - min(ys), dx))
            yk = sum(ys) / len(ys)
        else:
            tilt = math.degrees(math.atan2(dy, dx))
            rise = abs(dy / dx) * (W + 2 * 26.0)
            msg = '高さの違うキー（差 %.0f mm）: 帯を %.0f° 傾ける。左右の留め位置の差 %.0f mm' % (max(ys) - min(ys), abs(tilt), rise)
            (P if (abs(tilt) > 25 or rise > POST_TRAVEL) else C).append(msg)
            yk = sum(ys) / len(ys)
    out['tilt_deg'] = round(tilt, 1)

    # 3. 帯をキーの上に通すか下に通すか: 隠すものが少ない方
    def band_option(sign):
        yr = yk + sign * D_BAND
        hit = []
        if yr - BAND_H / 2 < yb + 3 or yr + BAND_H / 2 > yt - 3:
            return yr, None
        sc = s.get('screen')
        if sc:
            o = overlap_1d(yr - BAND_H / 2, yr + BAND_H / 2, sc[1] - sc[3] / 2, sc[1] + sc[3] / 2)
            if o > 0:
                hit.append('画面 %.0f mm' % o)
        g = s.get('grille')
        if g and overlap_1d(yr - BAND_H / 2, yr + BAND_H / 2, g[1] - g[3] / 2, g[1] + g[3] / 2) > 0:
            hit.append('スピーカーの穴')
        for b in s['buttons']:
            r = rect(b)
            if overlap_1d(yr - BAND_H / 2, yr + BAND_H / 2, r[1], r[3]) > 0:
                hit.append('キー「%s」' % b['label'])
        for led in s.get('leds', []):
            if abs(led[1] - yr) < BAND_H / 2 + 1.5:
                hit.append('ランプ')
        cam = s.get('camera')
        if cam and abs(cam[1] - yr) < BAND_H / 2 + cam[2]:
            hit.append('カメラ')
        return yr, hit
    opts = {name: band_option(sign) for name, sign in (('上', +1), ('下', -1))}
    usable = {k: v for k, v in opts.items() if v[1] is not None}
    if not usable:
        P.append('帯を通す場所がない（上も下も本体からはみ出す）')
        side, yr, hit = '上', opts['上'][0], []
    else:
        side = min(usable, key=lambda k: (len(usable[k][1]), k != '上'))
        yr, hit = usable[side]
    out['band_side'], out['band_y_from_bottom'] = side, round(yr - yb, 1)
    out['band_covers'] = sorted(set(hit))
    if hit:
        (P if any('画面' in h for h in hit) else C).append('帯が隠す: ' + '、'.join(sorted(set(hit))))

    # 4. 走る札が通る帯状の範囲にある出っ張り（キーの高さ）
    sgn = 1 if side == '上' else -1
    s0, s1 = sorted((yk - sgn * TAG_DN, yk + sgn * TAG_UP))
    ups = [b.get('h_up', 1.6) for b in s['buttons'] if overlap_1d(s0, s1, rect(b)[1], rect(b)[3]) > 0]
    out['runner_floor_z'] = round(max(ups) + 0.5, 1) if ups else 0.5
    swept = [b['label'] for b in others if overlap_1d(s0, s1, rect(b)[1], rect(b)[3]) > 0]
    out['runner_passes_over'] = swept
    sc = s.get('screen')
    if sc and overlap_1d(s0, s1, sc[1] - sc[3] / 2, sc[1] + sc[3] / 2) > 0:
        C.append('札は、押すあいだ画面の下 %.0f mm にかかる' % overlap_1d(s0, s1, sc[1] - sc[3] / 2, sc[1] + sc[3] / 2))

    # 5. 翼とパッド: 側面のまっすぐな部分に当たるか
    y0 = max(yb + 2.0, yr - WING_H / 2 - 2.0)
    y1 = y0 + WING_H
    if y1 > yt - 2.0:
        y1 = yt - 2.0
        y0 = y1 - WING_H
    rc = s.get('rc', 7)
    pads = (y0 + PAD_IN, y1 - PAD_IN)
    out['wing_y_from_bottom'] = [round(y0 - yb, 1), round(y1 - yb, 1)]
    if y0 < yb + 2.0 - 1e-6:
        P.append('翼（高さ %.0f）が本体の高さ %.0f に収まらない' % (WING_H, H))
    for py in pads:
        if py - PAD_R < yb + rc or py + PAD_R > yt - rc:
            C.append('パッドが角の丸み（R%.0f）にかかる' % rc)
            break
    st = s.get('stand')
    if st:
        lip = yb - st['lift'] + 21.0                      # 充電台の前の縁の高さ（推定値、未実測）
        if y0 < lip + 3.0 and st['W'] > W + 2 * PIN:
            P.append('翼が充電台（幅 %.0f）に当たる' % st['W'])
        C.append('充電台に立てる子機: 取り外して使う機種では、付けたままにできない')

    # 6. 奥行き
    if D < WING_DEPTH + 3.0:
        (P if D < 13.0 else C).append('奥行き %.1f mm: 翼（奥行き %.0f）が壁に当たるか、すき間が %.1f mm しかない' % (D, WING_DEPTH, D - WING_DEPTH))
    edge = s.get('edge', 3)
    out['pad_flat_depth'] = round(D - edge - 2.0, 1)       # 前の角の丸みと背面 2 mm を除いた、当てられる奥行き
    if D - edge - 2.0 < 2 * PAD_R:
        C.append('側面の平らな奥行きが %.1f mm で、パッド（ø%.0f）より狭い' % (D - edge - 2.0, 2 * PAD_R))

    # 7. タッチ式のキー
    if s.get('touch'):
        C.append('画面か静電式のキー: 樹脂の先では反応しない。導電の先が要る（未設計）')

    # 8. 押す精度と時間
    out['min_key_w'] = min(b['w'] for b in keys)
    out['min_key_h'] = min(b['h'] for b in keys)
    dock = xl - PIN - WING_W / 2
    out['travel_max_mm'] = round(max(x - dock for x in xs), 0)
    out['travel_s'] = round(out['travel_max_mm'] / SPEED, 1)
    if out['min_key_h'] < 12 or out['min_key_w'] < 12:
        C.append('小さいキー（%.0f×%.0f）: 止まる位置の誤差は ±%.1f mm まで' % (out['min_key_w'], out['min_key_h'], min(out['min_key_w'], out['min_key_h']) / 2 - TIP_R))
    if s.get('rough'):
        C.append('キー位置は説明文だけからの仮置き')
    out['verdict'] = '✕' if P else ('△' if len([c for c in C if '仮置き' not in c and '充電台に立てる' not in c]) else '○')
    return out


def main(L=L_BAND, tag=''):
    specs = json.load(open(os.path.join(HERE, 'intercoms.json')))
    res = [check(k, v, L) for k, v in specs.items()]
    os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
    json.dump(res, open(os.path.join(HERE, 'results', 'fit_f%s.json' % tag), 'w'), ensure_ascii=False, indent=1)
    lines = ['| 見込み | 機種 | W×H×D | 重なり | 帯 | 走行 | 問題・注意 |', '|---|---|---|---|---|---|---|']
    for r in res:
        notes = ['**%s**' % p for p in r['problems']] + r['cautions']
        lines.append('| %s | %s | %g×%g×%g | %.0f | キーの%s、下端から %.0f | %.0f mm・%.1f 秒 | %s |' % (
            r['verdict'], r['name'], r['W'], r['H'], r['D'], r['overlap'], r['band_side'], r['band_y_from_bottom'],
            r['travel_max_mm'], r['travel_s'], '<br>'.join(notes) or '—'))
    open(os.path.join(HERE, 'results', 'fit_f%s.md' % tag), 'w').write('\n'.join(lines) + '\n')
    for r in res:
        print(r['verdict'], r['name'][:44].ljust(44), 'ov %4.0f' % r['overlap'], 'rows', r['rows'], 'band', r['band_side'], r['band_y_from_bottom'],
              'floor', r['runner_floor_z'])
        for p in r['problems']:
            print('     ✕', p)
        for c in r['cautions']:
            print('     ・', c)
    from collections import Counter
    print(Counter(r['verdict'] for r in res))


if __name__ == '__main__':
    print('=== 帯 104 mm（v17 のまま）')
    main()
    print('=== 帯 120 mm（壁掛け 92〜212 mm 用）')
    main(120.0, '_L120')
