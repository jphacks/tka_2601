# MONBAN 伸縮串 v4: 串が電気の通り道（概念モデル）
#
#  - 串は 3 段の入れ子（8 / 6 / 4 mm 角、肉厚 0.8）。縮めた長さは 100 mm。
#  - 各段の外側に細い通電帯を 3 本貼る（y+ 面が 5V、y- 面が GND、z+ 面が信号）。段の継ぎ目では、太い段の口の中のワイパーが
#    細い段の通電帯に触れて、つなぐ。プッシャーは 3 つの接点でどの位置でも電源と信号を拾う。電池も基板も要らない。
#  - 足を寄せる力は、串の中のケーブルと、親機の渦巻きばね（定荷重ばね）のリール（tl.py と同じ）。
#
# 未検証: 通電帯とワイパーの接触（電流 約 0.5 A、信号のチャタ、段差と継ぎ目での接触切れ）、帯の絶縁（アルマイトなど）、
#         ばねの力、段の継ぎ目の遊び、パッドの摩擦、市販の角パイプの寸法。親機の中の帯の配線は未設計。
import math
import adsk.core, adsk.fusion
import capsule as C
import pb
import cl

T = C.tbox
CY = C.tcyl
YR = pb.YRC
ZC = pb.ZC
STAGES = (('A', 8.0), ('B', 6.0), ('C', 4.0))
WALL = 0.8
ST = pb.STRIP_T
SW = 1.6                          # 通電帯の幅
LA, LSB, LC, OMIN, INTO_PILL = 97.0, 97.0, 45.0, 15.0, 6.0     # v9: C を短くした。プッシャーは A・B の上にだけ置き、C は足の中に隠す（W 161 mm 以下）
INS_END = 12.0                                                  # C の右端が右の足の中へ入る長さ（sm.py の INS）
LS = LC
PLATE_IN, PLATE_OUT = cl.PLATE_IN, cl.PLATE_OUT
XR, ZF = cl.XR, cl.ZF
COL = dict(cl.COL)
COL.update({'railA': (190, 194, 200), 'railB': (168, 172, 178), 'railC': (146, 151, 158), 'cable': (225, 70, 60),
            'c5v': pb.COL['c5v'], 'csig': pb.COL['csig'], 'csig2': pb.COL['csig2'], 'cgnd': pb.COL['cgnd'], 'wiper': (200, 150, 70)})


def wmax():
    return LA + LSB + LC - 2 * OMIN - 23.2


def tube(x0, x1, size):
    b = C.rbar_x(x0, x1, YR - size / 2, ZC - size / 2, YR + size / 2, ZC + size / 2, 0.2 * size)
    i = size / 2 - WALL
    C.sub(b, T(x0 - 1, YR - i, ZC - i, x1 + 1, YR + i, ZC + i))
    return b


def strips(x0, x1, size, tag):
    h = size / 2
    out = {}
    out['strip_%s_5V' % tag] = (T(x0, YR + h, ZC - SW / 2, x1, YR + h + ST, ZC + SW / 2), 'c5v')
    out['strip_%s_GND' % tag] = (T(x0, YR - h - ST, ZC - SW / 2, x1, YR - h, ZC + SW / 2), 'cgnd')
    out['strip_%s_SIG' % tag] = (T(x0, YR - SW / 2, ZC + h, x1, YR + SW / 2, ZC + h + ST), 'csig')
    out['strip_%s_SIG2' % tag] = (T(x0, YR - SW / 2, ZC - h - ST, x1, YR + SW / 2, ZC - h), 'csig2')
    return out


def wipers(tube_body, x_end, outer_inner, inner_size, tag):
    """太い段の口の内側に 4 つ。外側の通電帯まで壁を貫いて届く（v8 で修正。v7 までは壁の途中で止まっていた）。細い段の通電帯（外面 = inner_size/2 + ST）に触れる。口の壁に穴をあけて埋める。"""
    h_in = outer_inner / 2                  # 太い段の内面
    top = inner_size / 2 + ST               # 細い段の通電帯の外面
    xa, xb = x_end - 4.0, x_end - 1.0
    out = {}
    w = 0.8
    boxes = {
        '5V': (xa, YR + top, ZC - w, xb, YR + h_in + WALL + ST * 0.5, ZC + w, 'c5v'),
        'GND': (xa, YR - h_in - WALL - ST * 0.5, ZC - w, xb, YR - top, ZC + w, 'cgnd'),
        'SIG': (xa, YR - w, ZC + top, xb, YR + w, ZC + h_in + WALL + ST * 0.5, 'csig'),
        'SIG2': (xa, YR - w, ZC - h_in - WALL - ST * 0.5, xb, YR + w, ZC - top, 'csig2'),
    }
    for k, (x0, y0, z0, x1, y1, z1, col) in boxes.items():
        C.sub(tube_body, T(x0, y0 - 0.0, z0, x1, y1, z1))
        out['wiper_%s_%s' % (tag, k)] = (T(x0 + 0.1, y0, z0 + 0.1, x1 - 0.1, y1, z1 - 0.1), col)
    return out


def paw(s, W, D):
    edge = XR if s > 0 else XR - W
    x_in, x_out = edge + s * PLATE_IN, edge + s * PLATE_OUT
    zmin = ZF - D + 3.0
    plate = C.rbar_x(min(x_in, x_out), max(x_in, x_out), YR - 20, zmin, YR + 20, 13.0, 3.0)
    hs = (STAGES[0][1] + 2 * ST + 0.4) if s < 0 else (STAGES[2][1] + 2 * ST + 0.2)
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
    xl_o = XR - W - PLATE_OUT
    xc = xl_o - 15.0
    y0, y1 = YR - 28.5, YR + 28.5
    t = C.CAP_WALL
    sh = C.pill(xc, y0, y1, 30.0, 0.0, 19.8, 4.0, 3.5)
    hol = C.pill(xc, y0 + t, y1 - t, 30.0 - 2 * t, t, 19.8 - t, 0.5, 3.5 - t)
    zs = 9.2
    base = C.inter(C.copyb(sh), T(-600, -100, -1, 600, 100, zs))
    cap = C.inter(C.copyb(sh), T(-600, -100, zs, 600, 100, 40))
    hs = STAGES[0][1] + 2 * ST + 0.8
    for b in (base, cap):
        C.sub(b, T(xc + 10.0, YR - hs / 2, ZC - hs / 2, xl_o + 1, YR + hs / 2, ZC + hs / 2))
    C.sub(base, C.copyb(hol))
    C.sub(cap, C.copyb(hol))
    C.sub(cap, T(xc - 5.0, YR - 30, 10.0, xc + 5.0, YR - 20, 13.2))
    out = {'main_base': (base, 'shell'), 'main_cap': (cap, 'shell')}
    rx = xc - 2.0
    out['reel_negator'] = (CY((rx, YR + 11.0, 2.0), (rx, YR + 11.0, 9.2), 11.0), 'spring')
    out['xiao_bff'] = (T(xc - 8.9, YR - 22.5, 9.6, xc + 8.9, YR - 1.4, 15.4), 'pcb')
    out['speaker'] = (CY((xc, YR + 16.0, 10.0), (xc, YR + 16.0, 13.6), 10.0), 'servo')
    out['_rx'] = rx
    return out


def overlaps(span):
    """重なり（A と B、B と C）。C はできるだけ B の中へ隠し、足りないときだけ出す。"""
    tot = LA + LSB + LC
    o2 = LC - INS_END                     # C がちょうど B の端から足まで隠れる重なり
    o1 = tot - o2 - span
    if o1 < OMIN:
        o1 = OMIN
        o2 = tot - o1 - span
    assert OMIN - 1e-6 <= o2 <= LC - INS_END + 1e-6 and o1 <= min(LA, LSB) + 1e-6, "width out of range: o1 %.1f o2 %.1f" % (o1, o2)
    return o1, o2


def rail_span(ax0, cend):
    """串の左端 ax0 から右端 cend まで。3 段の重なりは overlaps() で決まる。"""
    o1, o2 = overlaps(cend - ax0)
    bx0 = ax0 + LA - o1
    cx0 = bx0 + LSB - o2
    A, B, Cc = (tube(ax0, ax0 + LA, STAGES[0][1]), tube(bx0, bx0 + LSB, STAGES[1][1]), tube(cx0, cx0 + LC, STAGES[2][1]))
    out = {}
    out.update(wipers(A, ax0 + LA, STAGES[0][1] - 2 * WALL, STAGES[1][1], 'A'))
    out.update(wipers(B, bx0 + LSB, STAGES[1][1] - 2 * WALL, STAGES[2][1], 'B'))
    out['railA_8'] = (A, 'railA')
    out['railB_6'] = (B, 'railB')
    out['railC_4'] = (Cc, 'railC')
    out.update(strips(ax0 + 2.0, ax0 + LA, STAGES[0][1], 'A'))
    out.update(strips(bx0, bx0 + LSB, STAGES[1][1], 'B'))
    out.update(strips(cx0, cx0 + LC, STAGES[2][1], 'C'))
    return out, o1


def rail(W):
    xl_o = XR - W - PLATE_OUT
    xr_o = XR + PLATE_OUT
    return rail_span(xl_o - INTO_PILL, xr_o)


def system(W, D):
    items = {}
    items.update(cl.intercom_parts(W, D))
    items.update(paw(+1, W, D))
    items.update(paw(-1, W, D))
    pill = main_pill(W)
    rx = pill.pop('_rx')
    items.update(pill)
    r, o = rail(W)
    items.update(r)
    xr_o = XR + PLATE_OUT
    items['cable_to_reel'] = (CY((rx, YR, ZC), (xr_o - 0.5, YR, ZC), 0.4), 'cable')
    return items, o


def place(root, name, items, dy=0.0):
    occ = C.new_occ(root, name)
    for n, (b, col) in items.items():
        body = C.moved(b, C.mtx(ty=dy)) if dy else C.copyb(b)
        C.add(occ.component, body, n, C.appearance('tb %s %s' % (col, COL[col]), COL[col]))
    return occ
