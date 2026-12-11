# v20（PLA の印刷だけで作る帯）を、機種表の 19 機種に当てる。
#   配置（帯の高さ、翼の位置、親機の側）は check_v18 の探索を、v20 の寸法に差し替えて使う。
#   そのうえで、押す力によるたわみとねじれ、挟む力の余裕、留めの歯、設置に要る空き、給電ケーブルの通り道を機種ごとに出す。
# 仮定（未測定）: キーを押す力 5 N、パッドの摩擦 0.4〜0.6、PLA E = 3300 MPa・G = 1200 MPa、TPU のパッドのばね 6 N/mm（1 個）。
import json, os, sys, math
import check_v18 as c18

HERE = os.path.dirname(os.path.abspath(__file__))
LANES = {'L': 126.0, 'S': 62.0}
OVER_MIN = 40.0
E_PLA, G_PLA = 3300.0, 1200.0
F_KEY, T_CLAMP, MU = 5.0, 30.0, (0.4, 0.6)
PITCH = 0.75 * math.pi
K_PAD = 6.0                     # TPU のパッド 1 個のばね N/mm（設計値。印刷して測る）
LOSS_MAX = 1.5                  # 指先の逃げの許容 mm（サーボの行程 6 から、すき間と沈み 2.5、余裕 2 を引いた残り）
PLUG_DROP = 35.0                # USB-C のプラグと、ケーブルの曲がりに要る長さ mm
SIDE_FREE = 24.0 + 6.0 + 5.0    # 翼 24 + すき間 6 + 取り付けのときに開く 5


def section(h, t):
    a, b = max(h, t), min(h, t)
    beta = {1.0: 0.141, 1.5: 0.196, 2.0: 0.229, 2.5: 0.249, 3.0: 0.263}[min((1.0, 1.5, 2.0, 2.5, 3.0), key=lambda r: abs(r - a / b))]
    return dict(EI=E_PLA * h * t ** 3 / 12.0, GJ=G_PLA * beta * a * b ** 3, I=h * t ** 3 / 12.0, h=h, t=t)


def lanes_at(x, W, L, sec):
    """左の縁から x の位置にあるレーンの本数ぶんの硬さ（上は左から 0..L、下は右から W-L..W）。"""
    n = (1 if x <= L else 0) + (1 if x >= W - L else 0)
    return max(n, 1) * sec['EI'], max(n, 1) * sec['GJ']


def press(W, L, a, reach, sec, n=400):
    """左の縁から a の位置で 5 N。両端は翼で単純支持（安全側）。戻り値: たわみ、ねじれによる指先の逃げ。"""
    S = W
    d, kl, kr = 0.0, 0.0, 0.0
    for i in range(n):
        x = (i + 0.5) * S / n
        ei, gj = lanes_at(x, W, L, sec)
        m = F_KEY * (x * (S - a) / S if x < a else a * (S - x) / S)
        mu = (x * (S - a) / S if x < a else a * (S - x) / S)
        d += m * mu / ei * S / n
        if x < a:
            kl += S / n / gj
        else:
            kr += S / n / gj
    th = F_KEY * reach / (1.0 / kl + 1.0 / kr)
    return d, th * reach


def check(mid, s, sec, band_h=8.0, drop=PLUG_DROP):
    c18.BANDS, c18.BAND_H, c18.OVERLAP_MIN, c18.WING_H = dict(LANES), band_h, OVER_MIN, 70.0
    f = c18.check(mid, s)
    W, D = s['W'], s['D']
    L = LANES[f['band_kit']]
    P, C = list(f['problems']), list(f['cautions'])
    # 帯の根元は、翼の前の縦レールの上（翼の下端から 8〜62）に来ないと止められない。外れる機種は翼をずらし、パッドが本体と側面の部品に対して成り立つか見る
    for tg in 'LR':
        y0, y1 = f.get('wing_y' + tg, f['wing_y'])
        rel = f['band_y'] - y0
        d = rel - 8.0 if rel < 8.0 else (rel - 62.0 if rel > 62.0 else 0.0)
        pads = [q + d for q in f.get('pads_' + tg, (y0 + 13.0, y1 - 13.0))]
        f['wing_y' + tg], f['pads_' + tg] = [y0 + d, y1 + d], pads
        for q in pads:
            yb_ = q + s['H'] / 2.0
            if d and (yb_ - 4.5 < 0 or yb_ + 4.5 > s['H']):
                P.append('%s の翼をずらすと、パッドが本体の高さから外れる' % tg)
            for pk in (c18.SIDE.get(mid, {}).get('pocket') or []):
                if d and pk[0] == tg and pk[1] - 4.5 < yb_ < pk[2] + 4.5:
                    P.append('%s の翼をずらすと、パッドが側面の部品に乗る' % tg)
    ms_ = f.get('main_side') or 'L'
    relm = f['band_y'] - f['wing_y' + ms_][0]
    out_rel = round(relm, 1)
    side = f.get('side') or {}
    zp = 5.0 if side.get('shell') else min(6.5, D / 2.0)          # パッドの中心の深さ（段付きは前の殻の中）
    arm = 0.6 + 5.0 + zp
    m_band = T_CLAMP * arm
    out = dict(id=mid, name=f['name'], W=W, kit=f['band_kit'], overlap=2 * L - W, band=f.get('band_y_from_bottom'), side_of_keys=f.get('band_side'),
               reach=f.get('reach'), main_side=f.get('main_side'))
    # 1) 押したときの逃げ（いちばん悪いキー）
    worst = (0.0, 0.0, None)
    for p in f['presses']:
        d, t = press(W, L, p['x'] + W / 2.0, p['reach'], sec)
        if d + t > worst[0] + worst[1]:
            worst = (d, t, p['label'])
    out['deflect'], out['twist_loss'], out['loss'] = round(worst[0], 2), round(worst[1], 2), round(worst[0] + worst[1], 2)
    if out['loss'] > LOSS_MAX:
        P.append('押すと指先が %.1f mm 逃げる（許容 %.1f）' % (out['loss'], LOSS_MAX))
    # 2) 挟む力: 帯の根元の応力（かかり続ける）と、押したときに足がずれない余裕
    out['root_stress'] = round(m_band * sec['t'] / 2.0 / sec['I'], 1)
    tq = max(F_KEY * p['reach'] for p in f['presses'])
    need = F_KEY + tq / 38.0                                       # 片方の足が受ける最悪: 押す力の全部 + ねじりをパッド 2 個（38 mm 間隔）で受ける分
    out['need_N'] = round(need, 1)
    out['hold_use'] = [round(need / (m * T_CLAMP), 2) for m in MU]
    out['T_min'] = round(need / MU[0], 1)
    if out['hold_use'][0] > 1.0:
        (P if out['hold_use'][1] > 1.0 else C).append('挟む力 30 N では足がずれる（摩擦 %.1f で使用率 %.0f%%）' % (MU[0], out['hold_use'][0] * 100))
    # 3) 設置: 開いたときの重なり、左右の空き、奥行き
    out['overlap_open'] = round(2 * L - W - 10.0, 1)
    if out['overlap_open'] < 30.0:
        C.append('取り付けで開くと重なりが %.0f mm（30 未満）' % out['overlap_open'])
    out['side_free'] = SIDE_FREE
    out['wall_gap'] = round(D - 12.0, 1)
    # 4) 給電ケーブル: 親機の翼の下の端から下へ PLUG_DROP
    ms = f.get('main_side') or 'L'
    wy = f.get('wing_y' + ms, f.get('wing_y'))
    bottom = wy[0] + s['H'] / 2.0
    out['wing_bottom'] = round(bottom, 1)
    st = s.get('stand')
    if st:
        clear = bottom + st.get('lift', 0.0) - c18.STAND_LIP
        out['cable_clear'] = round(clear, 1)
        if clear < drop:
            P.append('親機の翼の下が充電台まで %.0f mm（プラグに %.0f 要る）' % (clear, drop))
    out['problems'], out['cautions'], out['fit'] = P, C, f
    out['verdict'] = '✕' if P else ('△' if C else '○')
    return out


def main():
    specs = json.load(open(os.path.join(HERE, 'intercoms.json')))
    res = {}
    for name, (h, t, drop) in (('thin 6×4', (6.0, 4.0, PLUG_DROP)), ('blade 4×10', (4.0, 10.0, PLUG_DROP)), ('blade 5×10', (5.0, 10.0, PLUG_DROP)),
                               ('v20', (5.0, 10.0, 15.0))):
        sec = section(h, t)
        res[name] = [check(k, v, sec, band_h=2 * h, drop=drop) for k, v in specs.items()]
    json.dump(res, open(os.path.join(HERE, 'results', 'fit_v20.json'), 'w'), ensure_ascii=False, indent=1)
    for name, rows in res.items():
        print('==', name, {v: sum(r['verdict'] == v for r in rows) for v in '○△✕'})
        for r in rows:
            continue
            print(r['verdict'], r['id'], r['W'], r['kit'], 'ov', r['overlap'], 'reach', r['reach'], 'loss', r['deflect'], '+', r['twist_loss'], 'root', r['root_stress'],
                  'hold', r['hold_use'], 'cable', r.get('cable_clear', '-'), '|', '; '.join(r['problems']), '/', '; '.join(r['cautions'])[:90])


if __name__ == '__main__':
    main()
