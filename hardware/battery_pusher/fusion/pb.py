# MONBAN プッシャー（串から給電する版）: 電池も基板も持たない。サーボ、ラック、ピニオンと、串の通電帯に触れる 3 つの接点だけ。
# capsule.py（v8）の外形（半円＋長方形、球半径 60、上端まで丸い）を保ち、串の通り道だけを 3 段入れ子の最大段（8.3 mm）に広げた。
# 座標は capsule.py と同じ（押す点が原点、x: 串の方向、y: 上、z: 手前、背面が z=0）。
#
# 串の通電帯（tb.py）: 各段の y+ 面が 5V、y- 面が GND、z+ 面が信号（PWM）。プッシャーの接点が 3 本を拾い、
# サーボの 3 線につなぐ。サーボの電源と信号は親機の XIAO（5V と D8）から来るので、ファームウェアは今のまま。
#
# v9（接点の直し）: 串の太い段 A（8.3）と中の段 B（6.3）の上にだけ置く。細い段 C（4.3）の上は 2 mm 浮くので置かない（tb.py は C を短くして、W 161 mm 以下では足の中に隠す）。
#  - 串の下の面（y-）と前の面（z-、背面側）の接点は固定。上の面（y+）と手前の面（z+）は板ばね接点（BeCu 0.2×2×10 mm）で、A と B の差 1.0 mm を追う。
#    ばねが串を押すので、プッシャーは A のときより B のとき 1.0 mm だけ +y、+z へずれる（床が串の下面に当たるところまで）。
#  - 手前のスポンジ（3 mm）は A で 53 % つぶれ、B で 20 % つぶれる（C では 0 % で保持できない）。
# 未検証: 接点の押し付け力と接触抵抗（サーボの電流 約 0.5 A 想定）、信号の接触チャタ、押す間の接触、継ぎ目のワイパー（tb.py）、線の通し方。
import math, sys
import adsk.core, adsk.fusion

CAPSULE_DIR = '/Users/atsushi/Desktop/projects/hackathon/JPHacks2026/tka_2601/.claude/worktrees/3d-print-capsule-design-292151/hardware/capsule/fusion'
if CAPSULE_DIR not in sys.path:
    sys.path.insert(0, CAPSULE_DIR)
import capsule as C

T = C.tbox
CY = C.tcyl

STRIP_T = 0.15
RAIL_Y = 8.0 + 2 * STRIP_T       # 最大段（A）の外形 8.0 + 両側の通電帯
RAIL_ZTOP = 8.0 + 2 * STRIP_T    # 床（背面）から A の上の通電帯の上面まで（下にも通電帯がある）
TCLR = 0.35
TUN_Y1 = C.Y_T1
TUN_Y0 = TUN_Y1 - (RAIL_Y + 2 * TCLR)
YRC = (TUN_Y0 + TUN_Y1) / 2      # 串の中心 y
TUN_Z0 = C.Z_T0
TUN_Z1 = TUN_Z0 + RAIL_ZTOP + TCLR
ZC = TUN_Z0 + STRIP_T + 4.0      # 串の中心 z
Z_PADTOP = 11.3                  # スポンジの穴の上（継ぎ目 Z_CAP = 11.34 のすぐ下）
PAD_X0, PAD_X1 = -10.9, -2.9    # スポンジの x 範囲（板ばねの先と、ラックの溝の間）
LEAF_X0, LEAF_X1 = -22.0, -12.0  # 板ばね: 根元と先の x（長さ 10 mm）
SLOT_X0, SLOT_X1 = -22.8, -11.2
Y0 = TUN_Y0 - 2.4
YC = C.P_ARCH[0]                 # 18.8（v8 と同じ）
RC = 4.0
WALL = C.CAP_WALL
CX = dict(yp=(-16.4, -15.2), zp=(-14.8, -13.6), ym=(-12.6, -11.4), zm=(-10.6, -9.4))     # 接点の x 範囲（5V、信号 1、GND、信号 2）


def shell_outline():
    return C.arch(C.PXC, YC, C.PR, Y0, RC, C.PD, C.P_R, C.P_RB, C.P_RF)


def hollow_shape():
    t = WALL
    return C.arch(C.PXC, YC, C.PR - t, Y0 + t, RC - t, C.PD - t, C.P_R - t, 0.5, C.P_RF - t)


def contact_boxes():
    """固定の接点（串の下の面と前の面）。上の面の 2 つは板ばね（leaf_parts）。"""
    wy = 0.8
    return {
        'contact_GND': T(CX['ym'][0], TUN_Y0 - 0.5, ZC - wy, CX['ym'][1], TUN_Y0 + 0.35, ZC + wy),
        'contact_SIG2': T(CX['zm'][0], YRC - wy, TUN_Z0 - 1.0, CX['zm'][1], YRC + wy, TUN_Z0),
    }


def leaf_parts(sig='1'):
    """板ばね（A に当たった状態を描く）。y+ は 5V、z+ は信号 1（プッシャー 1 のみ）。先の丸い突起（r 0.5）が通電帯に当たる。"""
    out = {}
    ya = TUN_Y1 - 0.35 + 0.45                         # A の上の通電帯の面（-3.74）に、突起の下が触れる
    out['leaf_5V'] = (C.wire([(LEAF_X0, TUN_Y1 + 0.8, ZC), (LEAF_X1, ya + 0.05, ZC)], r=0.3), 'leaf')
    out['leaf_5V_tip'] = (C.tbm.createSphere(C.P(LEAF_X1, ya, ZC), C.cm(0.5)), 'leaf')
    out['leaf_5V_anchor'] = (T(LEAF_X0 - 0.6, TUN_Y1 + 0.2, ZC - 1.0, LEAF_X0 + 0.6, TUN_Y1 + 1.2, ZC + 1.0), 'c5v')
    if sig == '1':
        za = ZC + 4.15 + 0.45
        out['leaf_SIG'] = (C.wire([(LEAF_X0, YRC, 11.0), (LEAF_X1, YRC, za + 0.05)], r=0.3), 'leaf')
        out['leaf_SIG_tip'] = (C.tbm.createSphere(C.P(LEAF_X1, YRC, za), C.cm(0.5)), 'leaf')
        out['leaf_SIG_anchor'] = (T(LEAF_X0 - 0.6, YRC - 1.0, 10.5, LEAF_X0 + 0.6, YRC + 1.0, 11.2), 'csig')
    return out


def shells(sig='1'):
    sh = shell_outline()
    hollow = hollow_shape()
    base = C.inter(C.copyb(sh), T(-60, -60, -1, 60, 60, C.Z_CAP))
    cap = C.inter(C.copyb(sh), T(-60, -60, C.Z_CAP, 60, 60, 40))
    gt, clr, pk = C.GT, C.CLR, C.POCKET
    ys, zs, ro = C.YS, C.ZS, C.RO
    cuts = [
        T(C.X_CB - pk, C.Y_SB - pk, C.Z_SB - pk, C.X_CT + pk, C.Y_ST + pk, 30),
        T(C.X_CT, C.Y_SB - pk, C.Z_SB - pk, C.X_CT + C.SV_TOP_CLEAR[1], C.Y_SB + C.SV_TOP_CLEAR[0], 30),
        T(C.X_E0 - 1.0, C.Y_E0 - pk, C.Z_SB - pk, C.X_E1 + 1.0, C.Y_E1 + pk, 30),
        T(C.X_CT, ys - C.SV_BOSS_D / 2 - 0.5, zs - C.SV_BOSS_D / 2 - 0.5, -(gt / 2 + 0.3), ys + C.SV_BOSS_D / 2 + 0.5, 30),
        CY((-(gt / 2 + 0.3), ys, zs), (gt / 2 + clr, ys, zs), ro + 0.3),
        CY((gt / 2, ys, zs), (gt / 2 + 1.0, ys, zs), C.HUB_D / 2 + 0.3),
        T(-(gt / 2 + 0.3), ys - ro - 0.3, zs, gt / 2 + clr, ys + ro + 0.3, 30),
        T(gt / 2, ys - C.HUB_D / 2 - 0.3, zs, gt / 2 + 1.0, ys + C.HUB_D / 2 + 0.3, 30),
        T(-(gt / 2 + clr + C.RK_GROW / 2), -C.HR - clr - C.RK_GROW / 2, -1, gt / 2 + clr + C.RK_GROW / 2, C.HR + clr + C.RK_GROW / 2, 30),
        CY((C.SCR_X, C.SCR_Y, -1), (C.SCR_X, C.SCR_Y, C.SCR_HEAD_Z), C.SCR_HEAD_R),
        CY((C.SCR_X, C.SCR_Y, -1), (C.SCR_X, C.SCR_Y, 30), C.SCR_CLR_R),
        C.rbar_x(-60, 60, TUN_Y0, TUN_Z0, TUN_Y1, TUN_Z1, 0.85),                                           # 串の通り道
        T(PAD_X0, YRC - C.KPAD_H / 2, TUN_Z1, PAD_X1, YRC + C.KPAD_H / 2, Z_PADTOP),                           # スポンジの穴
        T(-17.8, TUN_Y1 - 0.2, 1.6, -15.0, 1.3, 6.6),                                                      # 5V の線とコンデンサの通り道（サーボの部屋から串の上の壁へ）
        T(SLOT_X0, TUN_Y1 - 0.05, ZC - 1.3, SLOT_X1, TUN_Y1 + 1.5, ZC + 1.3),                              # 5V の板ばねの溝（串の上の壁）
        T(-14.8, YRC - 0.8, 10.0, -13.6, 1.4, 11.3),                                                       # 信号 1 の線の通り道（串の上を越える）
        T(-11.1, YRC - 0.9, 0.4, -8.9, 1.5, 1.8),                                                          # 信号 2 の線の通り道（串の下、背面の肉の中）
        T(-12.6, TUN_Y0 - 0.9, 0.4, -11.4, 1.5, 1.8),                                                      # GND の線の通り道（串の下、背面の肉の中）
        T(-12.6, TUN_Y0 - 0.9, 0.4, -11.4, TUN_Y0 + 0.5, 6.4),
    ]
    if sig == '1':
        cuts.append(T(SLOT_X0, YRC - 1.3, TUN_Z1 - 0.05, SLOT_X1, YRC + 1.3, 11.3))                       # 信号 1 の板ばねの溝（串の手前の壁）
    for k, b in contact_boxes().items():                                                                  # 固定の接点の穴
        if k == 'contact_SIG2' and sig == '1':
            continue
        bb = b.boundingBox
        cuts.append(T(bb.minPoint.x * 10 - 0.15, bb.minPoint.y * 10 - 0.15, bb.minPoint.z * 10 - 0.15,
                      bb.maxPoint.x * 10 + 0.15, bb.maxPoint.y * 10 + 0.15, bb.maxPoint.z * 10 + 0.15))
    for c in cuts:
        C.sub(base, c)
    for x0, x1 in ((-24.6, -22.8), (-4.6, -2.8)):                                                          # 串の下の面に当たる足（GND の接点と 3 点で支える）
        C.uni(base, T(x0, TUN_Y0, ZC - 0.8, x1, TUN_Y0 + 0.35, ZC + 0.8))
    C.sub(cap, C.copyb(hollow))
    C.sub(cap, T(-(gt / 2 + clr + 0.3), -C.HR - clr - 0.3, C.Z_CAP - 1, gt / 2 + clr + 0.3, C.HR + clr + 0.3, C.Z_RK_TOP + 0.3))
    C.sub(cap, CY((C.SCR_X, C.SCR_Y, C.Z_CAP - 1), (C.SCR_X, C.SCR_Y, C.SCR_PILOT_Z), C.SCR_PILOT_R))
    return base, cap


def mech():
    gt = C.GT
    rk = C.prism_x(C.rack_outline(C.GM, 25.0, 0.08, C.YS - C.RP, -C.HR, 0.3, C.Z_RK, C.BACK_T, C.Z_RK, C.ZS + math.pi * C.GM / 2), -gt / 2, gt / 2)
    pn = C.prism_x(C.involute_pinion(C.GM, C.GN, 25.0, 0.08, C.YS, C.ZS), -gt / 2, gt / 2)
    C.sub(pn, CY((-gt / 2 - 1, C.YS, C.ZS), (gt / 2 + 1, C.YS, C.ZS), C.HUB_D / 2 + 0.1))
    return rk, pn


def parts(sig='1'):
    """sig='1': 信号は串の z+ 面の帯（プッシャー 1）。sig='2': 串の z- 面の帯（プッシャー 2）。外形は同じで、中の配線だけが違う。"""
    base, cap = shells(sig)
    rk, pn = mech()
    out = {'shell_base': (base, 'shell'), 'shell_cap': (cap, 'shell'), 'rack': (rk, 'mech'), 'pinion': (pn, 'mech'),
           'servo_FS0307': (C.fs0307(), 'servo')}
    cb = contact_boxes()
    out['contact_GND'] = (cb['contact_GND'], 'cgnd')
    out.update(leaf_parts(sig))
    ys = C.Y_SB
    out['wire_5V'] = (C.wire([(-15.6, ys - 0.4, 3.2), (-15.6, TUN_Y1 + 0.5, 3.2), (-15.6, TUN_Y1 + 0.5, ZC), (LEAF_X0 + 0.2, TUN_Y1 + 0.5, ZC), (LEAF_X0 + 0.2, TUN_Y1 + 0.6, ZC)], r=0.35), 'c5v')
    out['cap_100uF'] = (T(-17.7, -2.0, 4.0, -16.1, 1.1, 5.6), 'cap')            # 100 µF 6.3 V（1206 のセラミック、3.2×1.6×1.6 mm）。5V と GND の間。接点の微小な途切れをならす
    xg = (CX['ym'][0] + CX['ym'][1]) / 2
    out['wire_GND'] = (C.wire([(xg, ys - 0.4, 2.4), (xg, 1.3, 0.9), (xg, TUN_Y0 - 0.2, 0.9), (xg, TUN_Y0 - 0.2, ZC)], r=0.35), 'cgnd')
    if sig == '1':
        xs = (-14.8 + -13.6) / 2
        out['wire_SIG'] = (C.wire([(xs, ys - 0.4, 3.6), (xs, ys - 0.4, 10.7), (xs, YRC, 10.7), (LEAF_X0 + 0.2, YRC, 10.8)], r=0.35), 'csig')
    else:
        out['contact_SIG2'] = (cb['contact_SIG2'], 'csig2')
        xz = (CX['zm'][0] + CX['zm'][1]) / 2
        out['wire_SIG2'] = (C.wire([(xz, ys - 0.4, 2.8), (xz, 1.3, 0.9), (xz, YRC, 0.9)], r=0.35), 'csig2')
    out['rail_pad'] = (T(PAD_X0 + 0.1, YRC - C.KPAD_H / 2, TUN_Z1 - 0.3, PAD_X1 - 0.1, YRC + C.KPAD_H / 2, Z_PADTOP - 0.05), 'pad')   # A のとき 1.4 mm（自由長 3.0 mm）
    return out


COL = {'shell': (244, 240, 230), 'mech': (250, 250, 250), 'servo': (70, 80, 95), 'pad': (110, 165, 190),
       'leaf': (205, 127, 50), 'cap': (150, 110, 60), 'c5v': (225, 60, 60), 'csig': (235, 190, 40), 'csig2': (70, 140, 230), 'cgnd': (50, 55, 62)}


def place(root, name, items, dy=0.0, dx=0.0):
    occ = C.new_occ(root, name)
    for n, (b, col) in items.items():
        body = C.moved(b, C.mtx(tx=dx, ty=dy)) if (dy or dx) else C.copyb(b)
        C.add(occ.component, body, n, C.appearance('pb %s %s' % (col, COL[col]), COL[col]))
    return occ
