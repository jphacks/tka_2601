# MONBAN 伸縮串 v3: 串そのものが 3 段の入れ子（概念モデル）
#
#  - 串は 3 本の角パイプ（8 / 6.2 / 4.4 mm 角、肉厚 0.8）の入れ子。縮めた長さは 1 段ぶん（100 mm）で、インターホンの幅を超えて出ない。
#    A（太い）は左の足、C（細い）は右の足に固定。B は間を滑る。
#  - 足を寄せる力は、串の中を通る細いケーブルと、左の親機の中の渦巻きばね（定荷重ばね）のリール。串が伸びるとケーブルが引き出され、
#    縮むと巻き取られる。力は幅によらず一定。ばねも線も外から見えない。
#  - プッシャーの通り道は最大段（8 mm 角）に合わせ、細い段の上ではスポンジが押さえる。プッシャーは 3 段のどこにでも置ける。
#  - 足は首振りパッド 4 個ずつ（cl.py と同じ）。奥行きに合わせて板とパッドが変わる。
#
# 座標は bp.py と同じ。インターホンの前面は z = -1。
# 未検証: 定荷重ばねの力（15〜30 N は目標値）と寸法、段の継ぎ目の遊び（串の傾き）、段差のうえでのスポンジの押さえ、
#         パッドの摩擦、市販の角パイプの在庫と段の寸法、ケーブルの摩擦。
import math
import adsk.core, adsk.fusion
import capsule as C
import bp
import cl

T = C.tbox
CY = C.tcyl
YR = bp.YRC
ZC = bp.TUN_Z0 + 4.0              # 串の中心 z（最大段が通り道の床に載る）
STAGES = (('A', 8.0), ('B', 6.2), ('C', 4.4))
WALL = 0.8
LS = 100.0                        # A と C の長さ
LSB = 94.0                        # B の長さ（最小幅で右の足の板に当たらない）
OMIN = 15.0                       # 最大幅のときの重なり
INTO_PILL = 6.0                   # A の左端が親機の中へ入る長さ
PLATE_IN, PLATE_OUT = cl.PLATE_IN, cl.PLATE_OUT
XR = cl.XR
ZF = cl.ZF
COL = dict(cl.COL)
COL.update({'railA': (190, 194, 200), 'railB': (168, 172, 178), 'railC': (146, 151, 158), 'cable': (225, 70, 60)})


def tube(x0, x1, size, name):
    b = C.rbar_x(x0, x1, YR - size / 2, ZC - size / 2, YR + size / 2, ZC + size / 2, 0.4)
    i = size / 2 - WALL
    C.sub(b, T(x0 - 1, YR - i, ZC - i, x1 + 1, YR + i, ZC + i))
    return b


def wmax():
    """最大幅: 重なりが OMIN になるとき。"""
    return 2 * LS + LSB - 2 * OMIN - INTO_PILL - 20.0


def paw(s, W, D):
    edge = XR if s > 0 else XR - W
    x_in, x_out = edge + s * PLATE_IN, edge + s * PLATE_OUT
    zmin = ZF - D + 3.0
    plate = C.rbar_x(min(x_in, x_out), max(x_in, x_out), YR - 20, zmin, YR + 20, 13.0, 3.0)
    hs = (STAGES[0][1] if s < 0 else STAGES[2][1]) + 0.1
    C.sub(plate, T(min(x_in, x_out) - 1, YR - hs / 2, ZC - hs / 2, max(x_in, x_out) + 1, YR + hs / 2, ZC + hs / 2))
    out = {'paw_plate_%s' % ('R' if s > 0 else 'L'): (plate, 'paw')}
    r = max(3.0, min(7.0, 0.17 * D))
    n = 0
    for fz in (0.3, 0.7):
        zc = ZF - fz * D
        for yc in (YR - 9.0, YR + 9.0):
            n += 1
            xs = edge + s * (ZF - zc) * cl.TAN
            nrm = (s * math.cos(math.radians(cl.DRAFT)), 0.0, math.sin(math.radians(cl.DRAFT)))
            p0 = (xs, yc, zc)
            p1 = tuple(p0[i] + nrm[i] * 3.0 for i in range(3))
            disc = CY(p0, p1, r)
            C.uni(disc, CY(p1, (x_in + s * 0.5, yc, p1[2]), min(2.2, r * 0.6)))
            out['pad_%s%d' % ('R' if s > 0 else 'L', n)] = (disc, 'tpu')
    return out


def main_pill(W):
    """親機。左の足の板の外面に付く縦長のカプセル。串の左端が入り、ばねのリール、XIAO＋BFF、スピーカーが入る。"""
    xl_o = XR - W - PLATE_OUT
    xc = xl_o - 15.0
    y0, y1 = YR - 28.5, YR + 28.5
    t = C.CAP_WALL
    sh = C.pill(xc, y0, y1, 30.0, 0.0, 19.8, 4.0, 3.5)
    hol = C.pill(xc, y0 + t, y1 - t, 30.0 - 2 * t, t, 19.8 - t, 0.5, 3.5 - t)
    zs = 9.2
    base = C.inter(C.copyb(sh), T(-600, -100, -1, 600, 100, zs))
    cap = C.inter(C.copyb(sh), T(-600, -100, zs, 600, 100, 40))
    hs = STAGES[0][1] + 0.6
    for b in (base, cap):
        C.sub(b, T(xc + 10.0, YR - hs / 2, ZC - hs / 2, xl_o + 1, YR + hs / 2, ZC + hs / 2))          # 串（A）の通る穴
    C.sub(base, C.copyb(hol))
    C.sub(cap, C.copyb(hol))
    C.sub(cap, T(xc - 5.0, YR - 30, 10.0, xc + 5.0, YR - 20, 13.2))                                  # USB-C の窓（下端）
    out = {'main_base': (base, 'shell'), 'main_cap': (cap, 'shell')}
    rx = xc - 2.0
    out['reel_negator'] = (CY((rx, YR + 11.0, 2.0), (rx, YR + 11.0, 9.2), 11.0), 'spring')
    out['xiao_bff'] = (T(xc - 8.9, YR - 22.5, 9.6, xc + 8.9, YR - 1.4, 15.4), 'pcb')
    out['speaker'] = (CY((xc, YR + 16.0, 10.0), (xc, YR + 16.0, 13.6), 10.0), 'servo')
    out['_rx'] = rx
    return out


def rail(W):
    xl_o = XR - W - PLATE_OUT
    xr_o = XR + PLATE_OUT
    xa = xl_o - INTO_PILL
    o = (2 * LS + LSB - (xr_o - xa)) / 2.0
    assert OMIN - 1e-6 <= o <= LS + 1e-6, "width out of range: overlap %.1f" % o
    ax0 = xa
    bx0 = ax0 + LS - o
    cx0 = bx0 + LSB - o
    out = {}
    out['railA_8'] = (tube(ax0, ax0 + LS, STAGES[0][1], 'A'), 'railA')
    out['railB_6'] = (tube(bx0, bx0 + LSB, STAGES[1][1], 'B'), 'railB')
    out['railC_4'] = (tube(cx0, cx0 + LS, STAGES[2][1], 'C'), 'railC')
    return out, o, (ax0, cx0 + LS)


def system(W, D):
    items = {}
    items.update(cl.intercom_parts(W, D))
    items.update(paw(+1, W, D))
    items.update(paw(-1, W, D))
    pill = main_pill(W)
    rx = pill.pop('_rx')
    items.update(pill)
    r, o, span = rail(W)
    items.update(r)
    xr_o = XR + PLATE_OUT
    items['cable_to_reel'] = (CY((rx, YR, ZC), (xr_o - 0.5, YR, ZC), 0.4), 'cable')
    return items, o


def place(root, name, items, dy=0.0):
    occ = C.new_occ(root, name)
    for n, (b, col) in items.items():
        body = C.moved(b, C.mtx(ty=dy)) if dy else C.copyb(b)
        C.add(occ.component, body, n, C.appearance('tl %s %s' % (col, COL[col]), COL[col]))
    return occ
