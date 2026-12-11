"""v18「ランナー」を、ベンチ UI の機種表（intercoms.json、19 機種）に当てはめる計算。

v17 の F からの変更（check_f.py で不可だった 8 機種の原因をつぶす）:
  1. 帯は 2 サイズ。S = 70 mm × 2 枚（幅 42〜112）、L = 120 mm × 2 枚（幅 92〜212）。2 枚をすれ違わせる帯は、
     最大幅 / 最小幅が (2L − 28) / (L − 28) にしかならない。機種表は 52〜210（4 倍）で、1 サイズでは覆えない。
  2. 札の指は 2 本（左右に ±5 mm）。サーボ 1 個のシーソーで、回す向きによってどちらか 1 本だけが押す。
     指の先（玉）は、帯から 10〜38 mm の範囲で 1 本ずつ動かせる。キーが 2 段でも、縦に並んでいても押せる。
  3. 帯の高さは固定しない。画面・ほかのキー・ランプを隠さない高さを、機種ごとに探す。
  4. 札と帯は、キーの出っ張り + 0.5 mm だけ前面から離す。
  5. タッチ式のキーは、導電の先を帯（USB の GND につながる金属）に導通させて押す想定（未検証）。

機種表: 外形は公開値、キー位置は推定（±10 mm 程度）、rough は説明文だけからの仮置き。側面の断面は入っていない。
ここで分かるのは「寸法の上で付くか」だけで、実機の確認ではない。座標: 機種の中心が原点、x 右、y 上、mm。
使い方: python3 check_v18.py → results/fit_v18.json と results/fit_v18.md
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

BANDS = {'S': 70.0, 'L': 120.0}
BAND_H = 10.0
PIN, WING_W, WING_H = 6.0, 24.0, 64.0
ROOT = 28.0
OVERLAP_MIN = 28.0
REACH_MIN, REACH_MAX = 10.0, 38.0
TAG_W, TAG_UP, TAG_DN = 28.0, 14.0, REACH_MAX + 10.0     # 札: 帯の中心から上へ 14、指の側へ 48
FING_DX = 5.0
TIP_R = 2.6
WING_DEPTH = 12.0
PAD_R, PAD_IN = 4.0, 13.0
PAD_SEATS = ((13.0, 51.0), (13.0, 32.0), (32.0, 51.0))   # 翼のパッドの座は 3 か所。部品をよける 2 か所を使う（外の 2 か所が基本）
SPEED = 80.0
STAND_LIP = 21.0          # 充電台の前の縁の高さ（台の底から。推定値、未実測）


def rect(b):
    return (b['cx'] - b['w'] / 2, b['cy'] - b['h'] / 2, b['cx'] + b['w'] / 2, b['cy'] + b['h'] / 2)


def ov(a0, a1, b0, b1):
    return max(0.0, min(a1, b1) - max(a0, b0))


def pp(b):
    return (b.get('px', b['cx']), b.get('py', b['cy']))


def rows_of(keys):
    """指の先が全部のキーに乗る高さがあるキーどうしを、同じ段にまとめる。戻り値: [(押す高さ, [キー])]"""
    rows = []
    for b in sorted(keys, key=lambda b: pp(b)[1]):
        lo, hi = pp(b)[1] - max(b['h'] / 2 - TIP_R - 1.0, 0.0), pp(b)[1] + max(b['h'] / 2 - TIP_R - 1.0, 0.0)
        if rows and max(rows[-1][0], lo) <= min(rows[-1][1], hi):
            rows[-1] = [max(rows[-1][0], lo), min(rows[-1][1], hi), rows[-1][2] + [b]]
        else:
            rows.append([lo, hi, [b]])
    out = []
    for lo, hi, ks in rows:
        m = sum(pp(b)[1] for b in ks) / len(ks)
        out.append((min(max(m, lo), hi), ks))
    return out


SIDE = json.load(open(os.path.join(HERE, 'side_data.json')))


def check(mid, s):
    W, H, D = s['W'], s['H'], s['D']
    xl, yb, yt = -W / 2, -H / 2, H / 2
    out = {'id': mid, 'name': s['name'], 'group': s['group'], 'W': W, 'H': H, 'D': D, 'problems': [], 'cautions': []}
    P, C = out['problems'], out['cautions']
    roles = set(s['press']) | {'unlock'}
    keys = [b for b in s['buttons'] if b['role'] in roles]
    st = s.get('stand')
    floor_y = yb + (st['lift'] * -1 + STAND_LIP if st else 0.0)       # 充電台の縁の上端（子機の下端から）
    if st:
        floor_y = yb - st['lift'] + STAND_LIP

    # 1. 帯のサイズ
    kits = [k for k, L in BANDS.items() if L - ROOT <= W <= 2 * L - OVERLAP_MIN]
    if not kits:
        P.append('どの帯でも幅 %g に合わない' % W)
        kit = 'L'
    else:
        kit = min(kits, key=lambda k: abs((BANDS[k] - ROOT + 2 * BANDS[k] - OVERLAP_MIN) / 2 - W))
    L = BANDS[kit]
    out['band_kit'], out['overlap'] = kit, 2 * L - W

    # 2. 段
    rows = rows_of(keys)
    out['rows'] = len(rows)
    if len(rows) > 2:
        P.append('押すキーが %d 段ある（指は 2 本）' % len(rows))
        rows = rows[:2]

    # 3. 帯の高さを探す
    sc = s.get('screen')

    def cost(yr, sg):
        y0, y1 = yr - BAND_H / 2, yr + BAND_H / 2
        if y0 < max(yb + 3, floor_y + 2) or y1 > yt - 3:
            return None
        rs = [sg * (yr - ry) for ry, _ in rows]
        if min(rs) < REACH_MIN - 1e-6 or max(rs) > REACH_MAX + 1e-6:
            return None
        hit, c = [], 0.0
        if sc:
            o = ov(y0, y1, sc[1] - sc[3] / 2, sc[1] + sc[3] / 2)
            if o > 0:
                hit.append('画面 %.1f mm' % o)
                c += 1000 * o
        for b in s['buttons']:
            o = ov(y0, y1, rect(b)[1], rect(b)[3])
            if o > 0:
                hit.append('キー「%s」%.1f mm' % (b['label'], o))
                c += (200 if b in keys else 30) * o
        g = s.get('grille')
        if g and ov(y0, y1, g[1] - g[3] / 2, g[1] + g[3] / 2) > 0:
            hit.append('スピーカーの穴')
            c += 300
        for led in s.get('leds', []):
            if abs(led[1] - yr) < BAND_H / 2 + 1.5:
                hit.append('ランプ')
                c += 100
        cam = s.get('camera')
        if cam and abs(cam[1] - yr) < BAND_H / 2 + cam[2]:
            hit.append('カメラ')
            c += 100
        m = s.get('mic')
        if m and abs(m[1] - yr) < BAND_H / 2 + 2:
            hit.append('マイク')
            c += 300
        far = yr - sg * TAG_DN                                # 札の、指の側の端
        over = max(0.0, max(yb, floor_y) - far) if sg > 0 else max(0.0, far - yt)
        c += 20 * over + 0.5 * (REACH_MAX - max(rs))
        return c, sorted(set(hit)), rs, over

    best = None
    for sg in (+1, -1):                                       # +1: 帯がキーの上、札は下がる
        y = yb
        while y <= yt:
            r = cost(y, sg)
            if r and (best is None or r[0] < best[0][0] - 1e-9):
                best = (r, y, sg)
            y += 0.5
    if best is None:
        P.append('帯を通せる高さがない（段の高さの差 %.0f mm、指の範囲 %g〜%g）' % (rows[-1][0] - rows[0][0], REACH_MIN, REACH_MAX))
        out['verdict'] = '✕'
        return out
    (c, hit, rs, over), yr, sg = best
    out['band_side'] = '上' if sg > 0 else '下'
    out['band_y_from_bottom'] = round(yr - yb, 1)
    out['band_y'] = yr
    out['sg'] = sg
    out['reach'] = [round(r, 1) for r in rs]
    out['band_covers'] = hit
    if hit:
        (P if any('画面' in h and float(h.split()[1]) > 1.0 for h in hit) else C).append('帯が隠す: ' + '、'.join(hit))
    if over > 0.05:
        C.append('札の端が本体の%sから %.0f mm はみ出す' % ('下' if sg > 0 else '上', over))

    # 4. 押す位置（段ごとに指 1 本）
    fing = [-FING_DX, +FING_DX] if len(rows) == 2 else [0.0]
    out['presses'] = []
    for (ry, ks), fx in zip(rows, fing):
        for b in ks:
            out['presses'].append(dict(label=b['label'], role=b['role'], x=pp(b)[0], y=ry, runner_x=pp(b)[0] - fx, finger=fx,
                                       reach=round(sg * (yr - ry), 1), w=b['w'], h=b['h']))
    # 2 段のとき、押さない方の指の下に別のキーがないか（シーソーなので下りないが、休みの位置で当たらないか）
    s0, s1 = sorted((yr - sg * TAG_DN, yr + sg * TAG_UP))
    ups = [b.get('h_up', 1.6) for b in s['buttons'] if ov(s0, s1, rect(b)[1], rect(b)[3]) > 0]
    out['floor_z'] = round(max(ups) + 0.5, 1) if ups else 0.5
    if sc and ov(s0, s1, sc[1] - sc[3] / 2, sc[1] + sc[3] / 2) > 0:
        out['tag_over_screen'] = round(ov(s0, s1, sc[1] - sc[3] / 2, sc[1] + sc[3] / 2), 0)

    # 5. 翼とパッド
    lowest = max(yb, floor_y + 1.0 if st else yb) + 2.0
    if yt - 2.0 - lowest < WING_H:
        P.append('翼（高さ %g）が側面の使える高さ %.0f に収まらない' % (WING_H, yt - 2.0 - lowest))
    rc = s.get('rc', 7)
    y0 = min(max(yr - WING_H / 2, lowest), yt - 2.0 - WING_H)
    # パッドが角の丸みにかからない位置へ寄せる
    y0 = min(max(y0, yb + rc + PAD_R - PAD_IN), yt - rc - PAD_R + PAD_IN - WING_H)
    y0 = min(max(y0, lowest), yt - 2.0 - WING_H)
    y1 = y0 + WING_H
    # 5b. 側面の SD・リセット・スイッチ（side_data.json）。翼は左右で別の高さにできる。
    #     パッドが部品に乗るのは不可。翼が部品の前にかぶるだけなら、翼と側面のすき間（6 mm）に収まるので注意にとどめる
    sd = SIDE.get(mid, {})
    out['side'] = dict(profile=sd.get('profile', '未調査'), shell=sd.get('shell'), inset=sd.get('inset'))
    wy = {}
    for tag in ('L', 'R'):
        feats = [(p0 + yb, p1 + yb) for ps, p0, p1 in sd.get('pocket', []) if ps == tag]
        best_w = None
        c0 = lowest
        while c0 <= yt - 2.0 - WING_H + 1e-6:
            if c0 + 6 <= yr <= c0 + WING_H - 6:
                for n, seats in enumerate(PAD_SEATS):
                    pads_y = (c0 + seats[0], c0 + seats[1])
                    on = sum(1 for py in pads_y for f0, f1 in feats if ov(py - PAD_R - 1, py + PAD_R + 1, f0, f1) > 0)
                    cover = sum(ov(c0, c0 + WING_H, f0, f1) for f0, f1 in feats)
                    corner = sum(1 for py in pads_y if py - PAD_R < yb + rc or py + PAD_R > yt - rc)
                    cst = 1000 * on + 10 * cover + 50 * corner + 0.1 * abs(c0 + WING_H / 2 - yr) + 5 * (n > 0)
                    if best_w is None or cst < best_w[0] - 1e-9:
                        best_w = (cst, c0, on, cover, pads_y, corner)
            c0 += 1.0
        if best_w is None:
            best_w = (0, y0, 0, 0, (y0 + 13.0, y0 + 51.0), 0)
        _, a0, on, cover, pads_y, corner = best_w
        out['pads_' + tag] = list(pads_y)
        if corner:
            C.append('%sのパッドが角の丸み（R%g）にかかる' % ('右' if tag == 'R' else '左', rc))
        name = '右' if tag == 'R' else '左'
        if on:
            P.append('%sのパッドが側面の部品に乗る' % name)
        elif cover > 0:
            C.append('%sの翼が側面の部品の前にかぶる（%.0f mm。すき間 6 mm の中）' % (name, cover))
        wy[tag] = [a0, a0 + WING_H]
    out['wing_y'] = [y0, y1]
    out['wing_yL'], out['wing_yR'] = wy['L'], wy['R']
    # 5c. 親機（スピーカー）を、インターホンのマイクに近い側の翼に入れる
    mic = sd.get('mic')
    if mic:
        mx = {'L': xl + mic[1], 'R': -xl - mic[1], 'C': 0.0}[mic[0]]
        my = yb + mic[2]
        best_d = None
        for tag, wx in (('L', xl - PIN - WING_W / 2), ('R', -xl + PIN + WING_W / 2)):
            a0, a1 = wy[tag]
            d = ((mx - wx) ** 2 + (my - min(max(my, a0 + 9), a1 - 9)) ** 2) ** 0.5
            if best_d is None or d < best_d[1]:
                best_d = (tag, d)
        out['main_side'], out['mic_dist'] = best_d[0], round(best_d[1], 0)
        if best_d[1] > 120:
            C.append('インターホンのマイクまで %.0f mm（%sの翼から）' % (best_d[1], '右' if best_d[0] == 'R' else '左'))
    else:
        out['main_side'], out['mic_dist'] = None, None
    out['wing_y_from_bottom'] = [round(y0 - yb, 1), round(y1 - yb, 1)]
    if not (y0 - 0.01 <= yr <= y1 + 0.01):
        P.append('帯の高さが翼の範囲の外')
    if st:
        dock_low = yr - sg * TAG_DN if sg > 0 else yr - TAG_UP
        if dock_low < floor_y + 1.0 and st['W'] / 2 > W / 2 + 4:
            P.append('止まっている札が充電台の縁に当たる（%.1f mm 重なる）' % (floor_y + 1.0 - dock_low))
        C.append('充電台に立てる子機: 手に持って使うなら、帯ごと持ち上げることになる')

    # 6. 奥行き
    if D < WING_DEPTH + 1.5:
        P.append('奥行き %g mm に翼（奥行き %g）が入らない' % (D, WING_DEPTH))
    elif D < WING_DEPTH + 3.0:
        C.append('奥行き %g mm: 翼と壁のすき間が %.1f mm' % (D, D - WING_DEPTH))
    edge = s.get('edge', 3)
    if D - edge - 2.0 < 2 * PAD_R:
        C.append('側面の平らな奥行き %.1f mm がパッド（ø%g）より狭い' % (D - edge - 2.0, 2 * PAD_R))

    # 7. タッチ式、小さいキー、時間
    if s.get('touch'):
        C.append('タッチ式のキー: 導電の先が要る（未検証）')
    mk = min(min(p['w'], p['h']) for p in out['presses'])
    if mk < 12:
        C.append('小さいキー（短い辺 %g mm）: 止まる位置の誤差は ±%.1f mm まで' % (mk, mk / 2 - TIP_R))
    dock = (xl - PIN - WING_W / 2) if out.get('main_side') != 'R' else (-xl + PIN + WING_W / 2)
    out['dock_x'] = dock
    out['travel_max_mm'] = round(max(abs(p['runner_x'] - dock) for p in out['presses']), 0)
    out['travel_s'] = round(out['travel_max_mm'] / SPEED, 1)
    if s.get('rough'):
        out['rough'] = True
    out['verdict'] = '✕' if P else ('△' if [c for c in C if '充電台に立てる' not in c and 'かぶる' not in c] else '○')
    return out


def main():
    specs = json.load(open(os.path.join(HERE, 'intercoms.json')))
    res = [check(k, v) for k, v in specs.items()]
    json.dump(res, open(os.path.join(HERE, 'results', 'fit_v18.json'), 'w'), ensure_ascii=False, indent=1)
    lines = ['| 見込み | 機種 | W×H×D | 帯 | 帯の高さ（下端から） | 指の長さ | 床 | 問題・注意 |', '|---|---|---|---|---|---|---|---|']
    for r in res:
        notes = ['**%s**' % p for p in r['problems']] + r['cautions'] + (['キー位置は仮置き'] if r.get('rough') else [])
        lines.append('| %s | %s | %g×%g×%g | %s | キーの%s・%s | %s | %s | %s |' % (
            r['verdict'], r['name'], r['W'], r['H'], r['D'], r.get('band_kit', '—'), r.get('band_side', '—'), r.get('band_y_from_bottom', '—'),
            ' / '.join('%g' % x for x in r.get('reach', [])), r.get('floor_z', '—'), '<br>'.join(notes) or '—'))
    open(os.path.join(HERE, 'results', 'fit_v18.md'), 'w').write('\n'.join(lines) + '\n')
    for r in res:
        print(r['verdict'], r['name'][:40].ljust(40), r.get('band_kit'), 'main', r.get('main_side'), r.get('mic_dist'), 'ov %3.0f' % r.get('overlap', 0), 'rows', r.get('rows'),
              'band', r.get('band_side'), r.get('band_y_from_bottom'), 'reach', r.get('reach'), 'floor', r.get('floor_z'))
        for p in r['problems']:
            print('     ✕', p)
        for c in r['cautions']:
            print('     ・', c)
    from collections import Counter
    print(Counter(r['verdict'] for r in res))


if __name__ == '__main__':
    main()
