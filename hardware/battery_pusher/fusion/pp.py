# MONBAN プッシャー v10（印刷だけで作る串用）: 串は 1 本の中空の樹脂管（8×8 mm、肉厚 1.2）。通電帯も接点もない。
# プッシャーはサーボの線（3 本）を、串の側面の窓から串の中へ通して親機へつなぐ。見える導体がないので、触っても危なくない。
# 座標は capsule.py と同じ（押す点が原点、x: 串の方向、y: 上、z: 手前、背面が z=0）。外形は v8 のカプセル（半円＋長方形、球半径 60）。
#
# 未検証: 線の通し方（窓の位置と長さ）、串の曲げ（PETG で 約 2 mm のたわみ、README）、スポンジの保持力、窓の中で線が動く範囲（±4 mm）。
import math, sys
import adsk.core, adsk.fusion
import pb as _pb                      # capsule.py の場所を sys.path へ入れる
import capsule as C

T = C.tbox
CY = C.tcyl
RAIL = 8.0                            # 串の外形（正方形、角 R2.0）
RW = 1.2                              # 串の肉厚
TCLR = 0.35
TUN_Y1 = C.Y_T1
TUN_Y0 = TUN_Y1 - (RAIL + 2 * TCLR)
YRC = (TUN_Y0 + TUN_Y1) / 2           # 串の中心 y
TUN_Z0 = C.Z_T0
ZC = TUN_Z0 + RAIL / 2                # 串は床に載る
TUN_Z1 = TUN_Z0 + RAIL + TCLR
Z_PADTOP = 11.2
Y0 = TUN_Y0 - 2.4
YC = C.P_ARCH[0]
RC = 4.0
PAD_X0, PAD_X1 = C.PXC - C.KPAD_L / 2, C.PXC + C.KPAD_L / 2
LEAD_X = -16.4                        # 線が串の窓から上がる x（押す点から）
WIN_X = (-20.5, -12.5)                # 串の窓の x 範囲（押す点から。±4 mm 動かせる）
COL = {'shell': (244, 240, 230), 'mech': (250, 250, 250), 'servo': (70, 80, 95), 'pad': (110, 165, 190), 'lead': (235, 190, 40)}


def shell_outline():
    return C.arch(C.PXC, YC, C.PR, Y0, RC, C.PD, C.P_R, C.P_RB, C.P_RF)


def hollow_shape():
    t = C.CAP_WALL
    return C.arch(C.PXC, YC, C.PR - t, Y0 + t, RC - t, C.PD - t, C.P_R - t, 0.5, C.P_RF - t)


def shells():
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
        C.rbar_x(-60, 60, TUN_Y0, TUN_Z0, TUN_Y1, TUN_Z1, 0.85),                                          # 串の通り道
        T(PAD_X0, YRC - C.KPAD_H / 2, TUN_Z1, PAD_X1, YRC + C.KPAD_H / 2, Z_PADTOP),                      # スポンジの穴
        T(-17.8, TUN_Y1 - 0.2, 1.6, -15.0, 1.3, 6.6),                                                      # サーボの線の通り道（串の窓からサーボの部屋へ）
    ]
    for c in cuts:
        C.sub(base, c)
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


def parts():
    base, cap = shells()
    rk, pn = mech()
    ys = C.Y_SB
    out = {'shell_base': (base, 'shell'), 'shell_cap': (cap, 'shell')}
    out['shell_cap'] = (cap, 'shell')
    out['rack'] = (rk, 'mech')
    out['pinion'] = (pn, 'mech')
    out['servo_FS0307'] = (C.fs0307(), 'servo')
    out['servo_lead'] = (C.wire([(LEAD_X, YRC + RAIL / 2 + 0.3, ZC), (LEAD_X, ys - 0.4, ZC), (-15.8, ys - 0.4, 3.2)], r=0.6), 'lead')
    out['rail_pad'] = (T(PAD_X0 + 0.1, YRC - C.KPAD_H / 2, ZC + RAIL / 2 + 0.05, PAD_X1 - 0.1, YRC + C.KPAD_H / 2, Z_PADTOP - 0.05), 'pad')
    return out


def place(root, name, items, dy=0.0, dx=0.0):
    occ = C.new_occ(root, name)
    for n, (b, col) in items.items():
        body = C.moved(b, C.mtx(tx=dx, ty=dy)) if (dy or dx) else C.copyb(b)
        C.add(occ.component, body, n, C.appearance('pp %s %s' % (col, COL[col]), COL[col]))
    return occ
