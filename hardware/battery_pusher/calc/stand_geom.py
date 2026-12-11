# 置き台（子機 4 機種）の配置計算。Fusion を使わない純粋な幾何。fusion/stand.py と同じ値を使う。
# 子機の座標: 前面の中心が原点、x 右、y 上、z が前面から手前（本体は z=-D..0）。単位 mm。
# 世界の座標: X 右、Y 上、Z 手前。子機は後ろへ tau 度傾いて充電台に載る（tau は未測定。既定 15°）。
# 置き台 = 台の板 + 2 本の脚 + 1 本の橋（キー 2 つを通る直線の脇に平行）。札（ランナー）が橋の上を走る。
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(HERE, 'intercoms.json')))
HANDSETS = ['vsmge20', 'vlwd623', 'ws2wd', 'wl1me']
LIFT = 15.0        # 子機の下端の、台の上面からの高さ（資料 stand.lift。他 3 機種は同じと仮定）
CRADLE = dict(W=95.0, D=64.2, H=21.0)   # VS-MGE20 の資料値（W95×D64.2、高さは lift+6 と読んだ）。他 3 機種は不明
D_OFF = 14.0       # 橋とキー列の間隔（v20 と同じ）
MARGIN = 8.0       # 橋の端の脚が、子機の外形から離れる量
LEG_R, BALL_R = 4.0, 5.0
LANE_W, LANE_H, LANE_Z0 = 5.0, 10.0, 0.6       # 橋の断面（v20 のレーンと同じ）: 幅 5、高さ 10、前面から 0.6 浮く
RUN_HALF = 14.0    # 札の幅の半分（28）
RUN_RANGE = (-17.0, 45.0)    # 札の長さ方向: キー列から橋の向き w へ -17〜+45（62）


def to_world(p, tau, yoff, zoff):
    x, y, z = p
    c, s = math.cos(math.radians(tau)), math.sin(math.radians(tau))
    return (x, y * c + z * s + yoff, -y * s + z * c + zoff)


def from_world(p, tau, yoff, zoff):
    X, Y, Z = p
    Y -= yoff
    Z -= zoff
    c, s = math.cos(math.radians(tau)), math.sin(math.radians(tau))
    return (X, Y * c - Z * s, Y * s + Z * c)


def offsets(W, H, D, tau, lift=LIFT):
    """子機の最も低い角（下端の後ろ）が Y=lift になる並進。"""
    lo = min(to_world((x, -H / 2, z), tau, 0, 0)[1] for x in (0,) for z in (-D, 0))
    return lift - lo


def hit_box(p, W, H, D, r):
    """子機の点 p（子機座標）が、外形の箱を r だけ太らせた中にあるか。"""
    return abs(p[0]) < W / 2 + r and abs(p[1]) < H / 2 + r and -D - r < p[2] < r


def layout(key, tau=15.0, d=D_OFF, margin=MARGIN):
    s = DATA[key]
    W, H, D = s['W'], s['H'], s['D']
    kk = {b['role']: b for b in s['buttons'] if b['role'] in ('talk', 'end')}
    kt, ke = (kk['talk']['cx'], kk['talk']['cy']), (kk['end']['cx'], kk['end']['cy'])
    L = math.hypot(ke[0] - kt[0], ke[1] - kt[1])
    u = ((ke[0] - kt[0]) / L, (ke[1] - kt[1]) / L)
    n = (-u[1], u[0])
    w = n if n[1] >= 1e-6 else (-n[0], -n[1])                  # 橋の向き: 画面側（上）優先。下は充電台がある
    if abs(w[1]) < 1e-6:
        w = (1.0, 0.0)
    kext = max(abs(w[0]) * b['w'] / 2 + abs(w[1]) * b['h'] / 2 for b in kk.values())   # キーの、w 方向の半分の大きさ
    d = max(d, kext + LANE_W / 2 + 3.0)                      # 橋はキーに掛からない

    def q(t):                                           # 橋の中心線上の点（キー talk から t だけ u 方向）
        return (kt[0] + t * u[0] + d * w[0], kt[1] + t * u[1] + d * w[1])

    cw = CRADLE['W'] if key == 'vsmge20' else W + 16.0           # 充電台の幅（MGE20 だけ資料値）

    t0 = -(RUN_HALF + LEG_R + 3)                       # 橋の端: 札が端のキーに来たとき、脚に当たらない最小の長さ
    t1 = L + RUN_HALF + LEG_R + 3
    zc = LANE_Z0 + LANE_H / 2
    ends = [q(t0), q(t1)]
    yoff = offsets(W, H, D, tau)
    zoff = 0.0
    # 脚: 端から、子機と充電台の横の外へ出て、真下へ立つ。外へ出る距離が小さければ真下だけ。
    x_out = max(W, cw) / 2 + LEG_R + 3.0
    legs = []
    for e in ends:
        sx = (1 if e[0] > 0 else -1) if abs(e[0]) >= W / 2 else (-1 if w[0] > 0 else 1)      # 子機の横へ出ている端はその側へ。内側の端は札の胴（w 側）と反対へ
        top = (e[0], e[1], zc)
        path = [top]
        if abs(e[0]) < x_out:
            path.append((sx * x_out, e[1], zc))
        wp = [to_world(p, tau, yoff, zoff) for p in path]
        legs.append(dict(kind='elbow' if len(path) > 1 else 'side', path_h=path, path_w=wp, foot=(wp[-1][0], wp[-1][2])))
    # 充電台（世界座標の箱）。子機の後ろ下の角の下から前へ D 方向
    low_back = to_world((0, -H / 2, -D), tau, yoff, zoff)
    cz0 = low_back[2] - 10.0
    cradle = dict(x0=-cw / 2, x1=cw / 2, z0=cz0, z1=cz0 + CRADLE['D'], y0=0.0, y1=LIFT + 6.0, known=(key == 'vsmge20'))
    # 衝突の確認: 脚の線を、子機の外形（脚の半径を足す）と充電台の箱にあてる
    notes, ok = [], True
    for i, lg in enumerate(legs):
        pts = []
        for a, b in zip(lg['path_w'], lg['path_w'][1:] + [(lg['path_w'][-1][0], 0.0, lg['path_w'][-1][2])]):
            for k in range(41):
                pts.append(tuple(a[j] + (b[j] - a[j]) * k / 40.0 for j in range(3)))
        bad = 0
        for p in pts:
            ph = from_world(p, tau, yoff, zoff)
            if p[1] < 0:
                continue
            if hit_box(ph, W, H, D, LEG_R) and (ph[2] <= LEG_R - 0.01) :
                bad += 1
            if cradle['x0'] - LEG_R < p[0] < cradle['x1'] + LEG_R and cradle['z0'] - LEG_R < p[2] < cradle['z1'] + LEG_R and p[1] < cradle['y1']:
                bad += 1
        lg['hits'] = bad
        if bad:
            ok = False
            notes.append('脚%d(%s)が子機か充電台に当たる(%d点)' % (i, lg['kind'], bad))
    span = math.hypot(ends[1][0] - ends[0][0], ends[1][1] - ends[0][1])
    # 橋のたわみ（中央に 10 N。両端支持）。断面 5×10、PLA E=3500 MPa、曲げは高さ 10 の向き
    I = LANE_W * LANE_H ** 3 / 12.0
    sag = 10.0 * span ** 3 / (48 * 3500.0 * I)
    return dict(key=key, name=s['name'], W=W, H=H, D=D, tau=tau, kt=kt, ke=ke, u=u, w=w, d=d, ends=ends, span=span,
                sag10N=sag, legs=legs, yoff=yoff, zoff=zoff, cradle=cradle, ok=ok, notes=notes, zc=zc)


if __name__ == '__main__':
    out = {}
    for k in HANDSETS:
        r = layout(k)
        print('%-8s 橋 %.0f mm  両端 %s %s  脚 %s/%s  たわみ(10N) %.2f mm  %s' % (
            k, r['span'], tuple(round(v, 1) for v in r['ends'][0]), tuple(round(v, 1) for v in r['ends'][1]),
            r['legs'][0]['kind'], r['legs'][1]['kind'], r['sag10N'], 'OK' if r['ok'] else ' / '.join(r['notes'])))
    print('--- 傾きを振る（子機が後ろへ tau 度）')
    for tau in (0, 10, 15, 20, 30):
        print(tau, [(k, layout(k, tau)['ok']) for k in HANDSETS])
