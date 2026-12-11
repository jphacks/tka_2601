# MONBAN v15: 無線・電池式のプッシャー（線なし）。pp.py（v10）の殻・ラック・ピニオン・FS0307 を使い、サーボの線の通り道をやめて、電池と基板を入れる。
#
#  - kind='A': 太い串 A（8×8）用。kind='B': 細い串 B（5.2×3.8）用。違いはトンネルとスポンジの高さだけ。
#  - 電池: 3.7 V の薄型 LiPo（3.0×19×20 mm、約 90 mAh と仮定）を、サーボの上（ふたの中）に寝かせる。
#  - 基板: 17×12×3.4 mm の自作基板（BLE モジュール + 昇圧 5V + 充電 + サーボ駆動）を、サーボの奥に立てる。殻の底の板に溝を掘る。
#    USB-C は基板の −x 側の端。殻の −x 側の壁に窓を開ける。
#  - FS0307 は 4.8〜6 V なので、電池 3.7 V から基板の昇圧で 5 V を作る（未検証）。
#
# 未検証: 電池の寸法と容量、基板の部品配置、昇圧とサーボのピーク電流（約 0.5 A）、待機電流（BLE）、ふたの厚み、USB-C の窓まわりの強さ。
import math
import adsk.core, adsk.fusion
import pp
import capsule as C

T = C.tbox
CY = C.tcyl
YRC, ZC = pp.YRC, pp.ZC
B_Y, B_Z = 5.2, 3.8
ZB = ZC - 0.8
BATT = (-22.8, 3.5, 11.0, -3.8, 22.5, 14.0)           # 電池の箱（x0, y0, z0, x1, y1, z1）: 3.0 厚 × 19 × 20（約 90 mAh と仮定）。サーボの上に寝かせる
BOARD = (-19.4, 26.5, 2.5, -3.4, 29.9, 12.4)          # 基板の箱: 17 × 3.4 × 12。サーボの奥（上側）に立てる
USBC = (-27.5, 26.4, 3.6, -19.5, 30.0, 12.0)          # USB-C の窓（基板の −x 端。殻の壁を貫く）
COL = dict(pp.COL)
COL.update({'pcb': (40, 120, 70), 'batt': (200, 200, 205), 'pad2': (240, 140, 50)})


def tunnel(kind):
    if kind == 'A':
        return C.rbar_x(-60, 60, pp.TUN_Y0, pp.TUN_Z0, pp.TUN_Y1, pp.TUN_Z1, 0.85), pp.TUN_Z1, ZC + pp.RAIL / 2 + 0.05
    return (C.rbar_x(-60, 60, YRC - (B_Y + 0.6) / 2, ZB - B_Z / 2 - 0.2, YRC + (B_Y + 0.6) / 2, ZB + B_Z / 2 + 0.1, 0.6),
            ZB + B_Z / 2 + 0.1, ZB + B_Z / 2 + 0.05)


def shells(kind):
    sh = pp.shell_outline()
    hollow = pp.hollow_shape()
    base = C.inter(C.copyb(sh), T(-60, -60, -1, 60, 60, C.Z_CAP))
    cap = C.inter(C.copyb(sh), T(-60, -60, C.Z_CAP, 60, 60, 40))
    gt, clr, pk = C.GT, C.CLR, C.POCKET
    ys, zs, ro = C.YS, C.ZS, C.RO
    tun, tz1, pz0 = tunnel(kind)
    pad_top = pz0 + 1.8 if kind == 'B' else pp.Z_PADTOP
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
        tun,
        T(pp.PAD_X0, YRC - C.KPAD_H / 2, tz1, pp.PAD_X1, YRC + C.KPAD_H / 2, pad_top),
        T(BOARD[0] - 0.3, BOARD[1] - 0.3, BOARD[2], BOARD[3] + 0.3, BOARD[4] + 0.3, 30),                 # 基板の溝（底の板）
        T(BATT[0] - 0.3, BATT[1] - 0.3, BATT[2] - 0.1, BATT[3] + 0.3, BATT[4] + 0.3, 30),                # 電池の溝（底の板）
        T(*USBC),
    ]
    for c in cuts:
        C.sub(base, c)
    C.sub(cap, C.copyb(hollow))
    C.sub(cap, T(-(gt / 2 + clr + 0.3), -C.HR - clr - 0.3, C.Z_CAP - 1, gt / 2 + clr + 0.3, C.HR + clr + 0.3, C.Z_RK_TOP + 0.3))
    C.sub(cap, CY((C.SCR_X, C.SCR_Y, C.Z_CAP - 1), (C.SCR_X, C.SCR_Y, C.SCR_PILOT_Z), C.SCR_PILOT_R))
    C.sub(cap, T(*USBC))
    return base, cap, pz0, pad_top


def parts(kind='A'):
    base, cap, pz0, pad_top = shells(kind)
    rk, pn = pp.mech()
    out = {'shell_base': (base, 'shell'), 'shell_cap': (cap, 'shell'), 'rack': (rk, 'mech'), 'pinion': (pn, 'mech'),
           'servo_FS0307': (C.fs0307(), 'servo')}
    out['rail_pad'] = (T(pp.PAD_X0 + 0.1, YRC - C.KPAD_H / 2, pz0, pp.PAD_X1 - 0.1, YRC + C.KPAD_H / 2, pad_top - 0.05), 'pad')
    out['battery'] = (T(*BATT), 'batt')
    out['board'] = (T(*BOARD), 'pcb')
    return out


def mirror_x(b):
    """x → −x（押す点が原点なので、押す点は動かない）。"""
    m = adsk.core.Matrix3D.create()
    m.setCell(0, 0, -1.0)
    c = C.copyb(b)
    ok = C.tbm.transform(c, m)
    return c if ok else None


def place(root, name, items, dy=0.0, dx=0.0, mirror=False):
    occ = C.new_occ(root, name)
    for n, (b, col) in items.items():
        body = mirror_x(b) if mirror else C.copyb(b)
        if body is None:
            raise RuntimeError('mirror failed for ' + n)
        if dx or dy:
            body = C.moved(body, C.mtx(tx=dx, ty=dy))
        C.add(occ.component, body, n, C.appearance('pw %s %s' % (col, COL[col]), COL[col]))
    return occ
