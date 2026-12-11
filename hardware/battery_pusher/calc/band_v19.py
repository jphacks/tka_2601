# v19: 帯を「入れ子の平たい角パイプ」（外 1 本の中を内 1 本が滑る）で作るときの計算
# 比べる相手は v18 の「すれ違う 2 枚のアルミ平棒 3×10」。寸法は公称値（部品の調査で確かめる）。
import json, os

E = {'brass': 100e3, 'al': 70e3}        # MPa
G_BRASS = 38e3
T_CLAMP, ARM = 30.0, 12.2               # 挟む力 N、帯の中心からパッドの中心まで mm（v18 の配置）
F_KEY, FINGER = 5.0, 38.0               # 押す力 N、帯から指先まで mm（最長）


def rect_tube(h, t, w):
    """h: 高さ（y）、t: 厚み（z）、w: 肉厚。曲げは弱い向き（z へたわむ）。"""
    hi, ti = h - 2 * w, t - 2 * w
    i_weak = (h * t ** 3 - hi * ti ** 3) / 12.0
    area_mid = (h - w) * (t - w)
    j = 4 * area_mid ** 2 * w / (2 * ((h - w) + (t - w)))
    return dict(h=h, t=t, w=w, I=i_weak, J=j, bore=(round(hi, 2), round(ti, 2)))


def flat(h, t):
    return dict(h=h, t=t, I=h * t ** 3 / 12.0, J=h * t ** 3 / 3.0 * (1 - 0.63 * t / h))


def bow(ei, span, m):
    return m * span ** 2 / (8 * ei)      # 両端に同じ曲げがかかるときの中央のたわみ


def main():
    in2mm = 25.4
    outer = rect_tube(3 / 8 * in2mm, 3 / 16 * in2mm, 0.014 * in2mm)
    inner = rect_tube(5 / 16 * in2mm, 5 / 32 * in2mm, 0.014 * in2mm)
    al = flat(10.0, 3.0)
    m = T_CLAMP * ARM
    out = {'moment_Nmm': m, 'parts': {}}
    for name, sec, mat in (('outer', outer, 'brass'), ('inner', inner, 'brass'), ('v18_al_flat', al, 'al')):
        ei = E[mat] * sec['I']
        out['parts'][name] = dict(size='%.2f×%.2f' % (sec['h'], sec['t']), bore=sec.get('bore'), EI=round(ei), bow_165=round(bow(ei, 165, m), 2),
                                  bow_210=round(bow(ei, 210, m), 2), stress=round(m * sec['t'] / 2 / sec['I'], 1))
    # 段差（札が外のパイプから内のパイプへ移るとき）
    out['step'] = dict(y=round((outer['h'] - inner['h']) / 2, 2), z=round((outer['t'] - inner['t']) / 2, 2))
    # はめ合いのすき間（内の外形と外の穴）と、重なり 30 mm でのがた
    cy, cz = outer['bore'][0] - inner['h'], outer['bore'][1] - inner['t']
    out['fit'] = dict(clear_y=round(cy, 2), clear_z=round(cz, 2), slop_deg_overlap30=round(cz / 30 * 57.3, 2))
    # 押す反力で帯がねじれる量（スパン中央、両端固定）と、指先の逃げ
    tq = F_KEY * FINGER
    th = tq * 210 / (4 * G_BRASS * inner['J'])
    out['twist'] = dict(torque_Nmm=tq, deg=round(th * 57.3, 2), tip_loss_mm=round(th * FINGER, 2),
                        joint_slop_tip_mm=round(cz / outer['bore'][0] * FINGER, 2))
    # 届く幅: 外の長さ Lo（親機側の縁から）、内は外に全部入る。外の先は反対の翼の前へ 20 まで、重なりは 30 以上
    out['range'] = {k: dict(Lo=lo, W_min=lo - 20, W_max=2 * lo - 10) for k, lo in (('long', 112), ('short', 62))}
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'band_v19.json')
    json.dump(out, open(p, 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
