# MONBAN v12: 張り線の上の鳥（Birds on a wire）
#
#  - 串（剛体の梁）をなくす。左右の足は、細い張り線（ø2 の組みひも）だけでつながる。線は左の足のリール（定荷重ばね）が引く。
#    どの幅でも線が出入りするだけなので、切る・印刷し直す作業がない。串がないので段差もない。
#  - 足は「かぎ形」。側面にパッド、前面の端にリップ（上下 2 か所）。リップが前面を押さえ、串なしでも足が回らない。
#  - 鳥（押す部品）は、サーボも電子部品も持たない。線に通された小さな受動の部品で、てこ + 指だけ。どこにでも置ける。
#  - サーボ、XIAO、スピーカー、アンテナ、リールは左の足（親機）に全部入る。鳥は細いひも（Dyneema）で引かれて押す。
#    ひもは張り線と平行に走る。電気の線は左の足の外に出ない（触っても危なくない）。
#
# 座標: x 右、y 上、z 手前。インターホンの前面は z = -1、押すキーは y = 0。
# 未検証: ひもの摩擦と伸び、てこ比、鳥の横滑り（押すとき）、リップの摩擦、定荷重ばねの力、組み立ての手順、音と電波。
import math
import adsk.core, adsk.fusion
import capsule as C
import cl

T = C.tbox
CY = C.tcyl
XR, ZF, PIN, POUT = cl.XR, cl.ZF, cl.PLATE_IN, cl.PLATE_OUT
YC = -5.0                  # 張り線の y
ZA = 3.0                   # 足での線の z（前面にできるだけ近づける: 低いほどリップの負担が小さい）
ZB = 15.0                  # 鳥の中での線とひもの z
YP0, YP1 = -38.0, 26.0     # 足の板の y 範囲
LIP = 12.5                 # リップの奥行き（端から内側へ）
BW = 18.0                  # 鳥の幅（x）
TY_A, TY_B = 0.0, 6.0      # ひも A / B の y
COL = dict(cl.COL)
COL.update({'cream': (244, 240, 230), 'tpu': (240, 140, 50), 'cord': (70, 70, 75), 'thread': (20, 20, 20), 'spring': (200, 160, 60),
            'pcb': (40, 120, 70), 'servoc': (70, 80, 95), 'mech': (250, 250, 250), 'ant': (225, 170, 40), 'spk': (110, 165, 190)})


def jaw(s, W, D):
    edge = XR if s > 0 else XR - W
    x_in, x_out = edge + s * PIN, edge + s * POUT
    xa, xb = min(x_in, x_out), max(x_in, x_out)
    tag = 'R' if s > 0 else 'L'
    plate = C.rbar_x(xa, xb, YP0, ZF - D + 3.0, YP1, 13.0, 3.0)
    inner = edge - s * LIP
    lx0, lx1 = min(inner, edge + s * POUT), max(inner, edge + s * POUT)
    out = {}
    for n, (y0, y1) in (('lo', (YP0, -32.0)), ('hi', (16.0, YP1))):
        C.uni(plate, C.rbar_x(lx0, lx1, y0, -0.6, y1, 2.8, 1.2))
        out['lip_pad_%s_%s' % (tag, n)] = (T(min(inner, edge) + 0.5, y0 + 0.5, ZF, max(inner, edge) - 0.5, y1 - 0.5, -0.6), 'tpu')
    r = max(3.0, min(6.0, 0.2 * D))
    n = 0
    for fz in (0.14,):
        zc = ZF - fz * D
        for yc in (-17.0, 7.0):
            n += 1
            xs = edge + s * (ZF - zc) * cl.TAN
            nrm = (s * math.cos(math.radians(cl.DRAFT)), 0.0, math.sin(math.radians(cl.DRAFT)))
            p0 = (xs, yc, zc)
            p1 = tuple(p0[i] + nrm[i] * 3.0 for i in range(3))
            disc = CY(p0, p1, r)
            C.uni(disc, CY(p1, (x_in + s * 0.5, yc, p1[2]), min(2.2, r * 0.6)))
            out['pad_%s%d' % (tag, n)] = (disc, 'tpu')
    if s > 0:      # 右: 線の玉を受ける穴（玉は奥で止まる）
        C.sub(plate, T(XR + 7.0, YC - 2.1, ZA - 2.1, XR + 9.0, YC + 2.1, ZA + 2.1))
        C.sub(plate, T(XR + 5.0, YC - 1.2, ZA - 1.8, XR + 8.0, YC + 1.2, ZA + 1.8))
        out['cord_ball'] = (CY((XR + 7.1, YC, ZA), (XR + 8.9, YC, ZA), 1.9), 'cord')
    else:          # 左: 線が板を通る溝
        C.sub(plate, T(xa - 1, YC - 1.5, ZA - 1.5, xb + 1, YC + 1.5, ZA + 1.5))
    out['jaw_plate_' + tag] = (plate, 'cream')
    return out


def main_pebble(W):
    """左の足の外に付く親機。リール、XIAO+BFF、スピーカー、サーボ 2 個、ひもの巻き取り。ひもと線は内側の壁の穴から出る。"""
    x1 = XR - W - POUT
    x0 = x1 - 34.0
    xc = (x0 + x1) / 2.0
    sh = C.rbar_x(x0, x1, -31.0, 0.0, 34.0, 28.0, 5.0)
    C.sub(sh, C.rbar_x(x0 + 1.6, x1 - 1.6, -29.4, 1.6, 32.4, 26.4, 3.0))
    C.sub(sh, T(x1 - 1.7, YC - 1.5, ZA - 1.5, x1 + 0.1, YC + 1.5, ZA + 1.5))
    for ty in (TY_A, TY_B):
        C.sub(sh, T(x1 - 1.7, ty - 0.8, ZB - 0.8, x1 + 0.1, ty + 0.8, ZB + 0.8))
    C.sub(sh, T(xc - 7.0, -23.0, 25.0, xc + 7.0, -9.0, 29.0))              # スピーカーの窓（前面）
    C.sub(sh, T(xc - 5.0, -32.0, 9.0, xc + 5.0, -28.0, 16.0))             # USB-C の窓（下端）
    out = {'main_pebble': (sh, 'cream')}
    out['reel_negator'] = (CY((xc, -16.0, 1.7), (xc, -16.0, 8.7), 11.0), 'spring')
    out['xiao_bff'] = (T(xc - 8.9, -27.0, 9.6, xc + 8.9, -5.9, 15.4), 'pcb')
    out['speaker'] = (CY((xc, -16.0, 16.6), (xc, -16.0, 20.2), 10.0), 'spk')
    out['servo_A'] = (T(xc - 12.2, 1.5, 2.0, xc - 0.2, 24.5, 25.0), 'servoc')
    out['servo_B'] = (T(xc + 0.2, 7.5, 2.0, xc + 12.2, 30.5, 25.0), 'servoc')
    out['drum_A'] = (CY((xc - 6.2, -1.5, 20.0), (xc - 6.2, 1.5, 20.0), 5.0), 'mech')
    out['drum_B'] = (CY((xc + 6.2, 4.5, 20.0), (xc + 6.2, 7.5, 20.0), 5.0), 'mech')
    out['antenna_fpc'] = (T(x0 - 0.5, -26.0, 4.0, x0, 11.4, 21.5), 'ant')
    return out, dict(x1=x1, xc=xc)


def bird():
    """受動の鳥（原点 = 押す点）。線の通り道、ひもの通り道（2 本）、てこ、指。電気部品はない。"""
    sh = C.rbar_x(-BW / 2, BW / 2, -13.0, 0.0, 13.0, 18.5, 4.0)
    C.sub(sh, CY((0, 0, -1.0), (0, 0, 19.0), 2.3))
    C.sub(sh, T(-10, YC - 1.8, 13.3, 10, YC + 1.8, 16.9))
    for ty in (TY_A, TY_B):
        C.sub(sh, T(-10, ty - 0.9, 14.1, 10, ty + 0.9, 15.9))
    C.sub(sh, T(-8.0, -2.2, 12.0, 8.0, 2.2, 17.2))
    lever = T(-7.5, -1.2, 14.2, 6.5, 1.2, 15.8)
    C.uni(lever, T(0.0, -1.0, 13.0, 6.5, 1.0, 14.2))
    return {'shell': (sh, 'cream'), 'finger': (CY((0, 0, 0.8), (0, 0, 13.0), 2.0), 'mech'),
            'finger_pad': (CY((0, 0, 0.0), (0, 0, 0.8), 2.2), 'tpu'), 'lever': (lever, 'mech')}


def system(W, D, keys):
    items = {}
    items.update(cl.intercom_parts(W, D, keys=keys))
    items.update(jaw(+1, W, D))
    jl = jaw(-1, W, D)
    items.update(jl)
    mp, info = main_pebble(W)
    items.update(mp)
    xl = XR - W
    bx = sorted(k[0] for k in keys)
    pts = [(info['xc'], YC, 4.7), (info['x1'] - 3.0, YC, ZA), (xl - 8.0, YC, ZA), (bx[0] - 9.5, YC, ZB), (bx[0] + 9.5, YC, ZB),
           (bx[1] - 9.5, YC, ZB), (bx[1] + 9.5, YC, ZB), (XR + 8.0, YC, ZA)]
    items['tether_cord'] = (C.wire(pts, r=1.0), 'cord')
    items['thread_A'] = (C.wire([(info['xc'] - 6.2, TY_A, ZB), (bx[0] - 7.4, TY_A, ZB)], r=0.4), 'thread')
    items['thread_B'] = (C.wire([(info['xc'] + 6.2, TY_B, ZB), (bx[1] - 7.4, TY_B, ZB)], r=0.4), 'thread')
    return items, bx


def place(root, name, items, dy=0.0, dx=0.0):
    occ = C.new_occ(root, name)
    for n, (b, col) in items.items():
        body = C.moved(b, C.mtx(tx=dx, ty=dy)) if (dy or dx) else C.copyb(b)
        C.add(occ.component, body, n, C.appearance('bw %s %s' % (col, COL[col]), COL[col]))
    return occ
