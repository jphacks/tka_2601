# MONBAN 電池式プッシャー v1（串なし・無線・電池）
# capsule.py（v8）の実測部品（FS0307、ラック、ピニオン）と外形の関数をそのまま使い、串・リール・線の通り道を外して
# 電池と小型基板の部屋を足した概念モデル。座標は capsule.py と同じ（x: 幅、y: 上、z: インターホンから手前、
# プッシャーの背面が z=0、押す点が原点）。
#
# 未検証: 電池の型番と寸法（3.0 x 20 x 25 mm は仮）、基板の部品配置、接着パッドの保持力、ねじ位置、ストロークとパッドの厚さ。
import math, sys, importlib
import adsk.core, adsk.fusion

CAPSULE_DIR = '/Users/atsushi/Desktop/projects/hackathon/JPHacks2026/tka_2601/.claude/worktrees/3d-print-capsule-design-292151/hardware/capsule/fusion'
if CAPSULE_DIR not in sys.path:
    sys.path.insert(0, CAPSULE_DIR)
import capsule as C

T = C.tbox
CY = C.tcyl

# --- 外形（親機と同じ 30 x 57 mm、深さは v8 のプッシャーと同じ 17.8） ---
TUNNEL = True                   # True: 串の通り道を持つ（v2）。False: 接着パッド版（v1）
RAILW = 8.0                     # 串の最大段（3 段入れ子の外側）の外形。通り道はこれに合わせる
TCLR = 0.35
TUN_Y1 = C.Y_T1
TUN_Y0 = TUN_Y1 - (RAILW + 2 * TCLR)
YRC = (TUN_Y0 + TUN_Y1) / 2     # 串の中心 y（押す点から 7.74 mm 下）
TUN_Z0 = C.Z_T0
TUN_Z1 = TUN_Z0 + RAILW + TCLR
Z_PADTOP = 11.1
Y0 = (TUN_Y0 - 2.4) if TUNNEL else -4.5   # 背面の下端（串の下の肉を含む）
YC = 37.5                       # 上の半円の中心（上端 52.5、高さ 57.0）
WALL = C.CAP_WALL               # 1.2
RC = 4.0
RS = 150.0                      # 前面の球の半径。v8（60）のままだと、球の頂点が胴の中央に来て、下の押す位置で殻が薄くなる
PAD_T = 0.8                     # 接着パッドの厚さ（仮）
KEY_H = 0.8                     # キーが面から出ている高さ（仮）

# --- 中身（仮の寸法。型番は未決） ---
BAT = dict(x0=-20.5, x1=-2.5, y0=8.0, y1=30.5, z0=11.4, z1=14.9)     # 薄型 LiPo 3.5 x 18 x 22.5 mm（仮。型番は未決）
PCB = dict(x0=-20.4, x1=-2.6, y0=29.0, y1=46.8, z0=5.0, z1=6.6)      # 17.8 x 17.8 x 1.6 の自作基板
MOD = dict(x0=-18.1, x1=-4.9, y0=29.2, y1=45.8, z0=2.6, z1=5.0)      # ESP32-C3-MINI-1 級のモジュール 13.2 x 16.6 x 2.4（基板の裏）
BOOST = dict(x0=-17.0, x1=-9.0, y0=31.0, y1=39.0, z0=6.6, z1=9.1)    # 昇圧 5 V（基板の表）
USB = dict(x0=-11.5 - 4.47, x1=-11.5 + 4.47, y0=41.0, y1=48.3, z0=6.6, z1=9.81)   # USB-C 受け口（充電用）
POSTS = [(-20.0, 30.5), (-3.0, 30.5), (-20.0, 45.8), (-3.0, 45.8)]


def shell_outline():
    return C.arch(C.PXC, YC, C.PR, Y0, RC, C.PD, RS, C.P_RB, C.P_RF)


def hollow_shape():
    t = WALL
    return C.arch(C.PXC, YC, C.PR - t, Y0 + t, RC - t, C.PD - t, RS - t, 0.5, C.P_RF - t)


def shells():
    sh = shell_outline()
    hollow = hollow_shape()
    base = C.inter(C.copyb(sh), T(-60, -60, -1, 60, 60, C.Z_CAP))
    cap = C.inter(C.copyb(sh), T(-60, -60, C.Z_CAP, 60, 60, 40))
    gt, clr, pk = C.GT, C.CLR, C.POCKET
    ys, zs, ro, hr = C.YS, C.ZS, C.RO, C.HR
    cuts = [
        T(C.X_CB - pk, C.Y_SB - pk, C.Z_SB - pk, C.X_CT + pk, C.Y_ST + pk, 30),                    # サーボの部屋
        T(C.X_CT, C.Y_SB - pk, C.Z_SB - pk, C.X_CT + C.SV_TOP_CLEAR[1], C.Y_SB + C.SV_TOP_CLEAR[0], 30),
        T(C.X_E0 - 1.0, C.Y_E0 - pk, C.Z_SB - pk, C.X_E1 + 1.0, C.Y_E1 + pk, 30),                  # 耳
        T(C.X_CT, ys - C.SV_BOSS_D / 2 - 0.5, zs - C.SV_BOSS_D / 2 - 0.5, -(gt / 2 + 0.3), ys + C.SV_BOSS_D / 2 + 0.5, 30),
        CY((-(gt / 2 + 0.3), ys, zs), (gt / 2 + clr, ys, zs), ro + 0.3),                          # ピニオン
        CY((gt / 2, ys, zs), (gt / 2 + 1.0, ys, zs), C.HUB_D / 2 + 0.3),
        T(-(gt / 2 + 0.3), ys - ro - 0.3, zs, gt / 2 + clr, ys + ro + 0.3, 30),                      # サーボ＋ピニオン＋ラックを前から落とす
        T(gt / 2, ys - C.HUB_D / 2 - 0.3, zs, gt / 2 + 1.0, ys + C.HUB_D / 2 + 0.3, 30),
        T(-(gt / 2 + clr + C.RK_GROW / 2), -C.HR - clr - C.RK_GROW / 2, -1, gt / 2 + clr + C.RK_GROW / 2, C.HR + clr + C.RK_GROW / 2, 30),  # ラックの案内（背面まで貫通）
        CY((C.SCR_X, C.SCR_Y, -1), (C.SCR_X, C.SCR_Y, C.SCR_HEAD_Z), C.SCR_HEAD_R),                 # M2 の頭
        CY((C.SCR_X, C.SCR_Y, -1), (C.SCR_X, C.SCR_Y, 30), C.SCR_CLR_R),
        T(-25.3, -0.6, 1.6, -13.5, 1.3, 30),                                                        # サーボの線の出口
        T(-25.3, 0.0, 1.6, -23.7, 33.0, 30),                                                        # 線が電池・基板の部屋へ上がる通り道
        T(USB['x0'] - 0.5, 45.0, USB['z0'] - 0.3, USB['x1'] + 0.5, 60.0, USB['z1'] + 0.4),          # 充電口の窓（上端）
    ]
    if TUNNEL:
        cuts.append(C.rbar_x(-60, 60, TUN_Y0, TUN_Z0, TUN_Y1, TUN_Z1, 0.85))                                # 串の通り道（最大段 8 mm 角）
        cuts.append(T(C.PXC - C.KPAD_L / 2, YRC - C.KPAD_H / 2, TUN_Z1, C.PXC + C.KPAD_L / 2, YRC + C.KPAD_H / 2, Z_PADTOP))  # 串を押さえるスポンジの穴
    bay = C.inter(C.copyb(hollow), T(-60, 26.4, 1.6, 60, 60, 40))                                   # 電池と基板の部屋（外形に沿う）
    cuts.append(bay)
    for c in cuts:
        C.sub(base, c)
    for (px, py) in POSTS:                                                                           # 基板の台
        C.uni(base, CY((px, py, 1.5), (px, py, PCB['z0'] - 0.01), 1.2))
    C.sub(cap, C.copyb(hollow))
    C.sub(cap, T(-(gt / 2 + clr + 0.3), -hr - clr - 0.3, C.Z_CAP - 1, gt / 2 + clr + 0.3, hr + clr + 0.3, C.Z_RK_TOP + 0.3))   # ラックの上端の逃げ
    C.sub(cap, CY((C.SCR_X, C.SCR_Y, C.Z_CAP - 1), (C.SCR_X, C.SCR_Y, C.SCR_PILOT_Z), C.SCR_PILOT_R))
    return base, cap


def mech():
    gt = C.GT
    rk = C.prism_x(C.rack_outline(C.GM, 25.0, 0.08, C.YS - C.RP, -C.HR, 0.3, C.Z_RK, C.BACK_T, C.Z_RK, C.ZS + math.pi * C.GM / 2), -gt / 2, gt / 2)
    pn = C.prism_x(C.involute_pinion(C.GM, C.GN, 25.0, 0.08, C.YS, C.ZS), -gt / 2, gt / 2)
    C.sub(pn, CY((-gt / 2 - 1, C.YS, C.ZS), (gt / 2 + 1, C.YS, C.ZS), C.HUB_D / 2 + 0.1))
    return rk, pn


def box(d):
    return T(d['x0'], d['y0'], d['z0'], d['x1'], d['y1'], d['z1'])


def parts():
    """名前 -> (一時ボディ, 色名)。電池式プッシャー 1 個ぶん。"""
    base, cap = shells()
    rk, pn = mech()
    out = {}
    out['shell_base'] = (base, 'shell')
    out['shell_cap'] = (cap, 'shell')
    out['rack'] = (rk, 'mech')
    out['pinion'] = (pn, 'mech')
    out['servo_FS0307'] = (C.fs0307(), 'servo')
    out['battery'] = (C.rbox(BAT['x0'], BAT['y0'], BAT['z0'], BAT['x1'], BAT['y1'], BAT['z1'], 3.0), 'battery')
    out['pcb'] = (C.rbox(PCB['x0'], PCB['y0'], PCB['z0'], PCB['x1'], PCB['y1'], PCB['z1'], 1.9), 'pcb')
    out['mcu_module'] = (box(MOD), 'chip')
    out['boost'] = (box(BOOST), 'chip')
    out['usb_c'] = (box(USB), 'metal')
    out['lead_servo'] = (C.wire([(-14.6, C.Y_SB, 3.0), (-14.6, 0.3, 3.0), (-24.4, 0.3, 3.0), (-24.4, 31.5, 3.0), (-21.5, 31.5, 3.0), (-21.5, 31.5, PCB['z0'] + 0.2)], r=0.6), 'lead')
    out['lead_battery'] = (C.wire([(-5.0, 29.5, 12.8), (-5.0, 31.6, 12.8), (-5.0, 31.6, PCB['z1'] + 0.2)], r=0.5), 'lead')
    if TUNNEL:
        out['rail_pad'] = (T(C.PXC - C.KPAD_L / 2, YRC - C.KPAD_H / 2, TUN_Z1 + 0.05, C.PXC + C.KPAD_L / 2, YRC + C.KPAD_H / 2, Z_PADTOP - 0.05), 'pad')
    else:
        out['adhesive_pad'] = (C.rbox(-22.0, 1.5, -PAD_T, -7.5, 46.0, 0.0, 3.0), 'pad')
    return out


def intercom_parts():
    out = {}
    out['intercom_body'] = (C.rbox(-150.0, -50.0, -41.0, 30.0, 100.0, -PAD_T, 8.0), 'intercom')
    out['intercom_screen'] = (C.rbox(-135.0, 20.0, -PAD_T, -45.0, 95.0, -PAD_T + 0.3, 3.0), 'screen')
    for i, (kx, ky) in enumerate(((0.0, 0.0), (0.0, -24.0), (-22.0, -24.0))):
        out['key%d' % (i + 1)] = (CY((kx, ky, -PAD_T), (kx, ky, -PAD_T + KEY_H), 5.0), 'key' if i else 'keyhit')
    return out


def main_unit():
    out = {}
    out['main_shell'] = (C.pill(-85.0, -45.0, 12.0, 30.0, 0.0, 19.8, 4.0, 3.5), 'shell')
    out['main_pad'] = (C.rbox(-95.0, -40.0, -PAD_T, -75.0, 7.0, 0.0, 3.0), 'pad')
    return out


COL = {'shell': (244, 240, 230), 'mech': (250, 250, 250), 'servo': (70, 80, 95), 'pcb': (30, 110, 70), 'chip': (40, 42, 48),
       'metal': (175, 178, 182), 'pad': (110, 165, 190), 'battery': (232, 186, 70), 'lead': (210, 90, 60),
       'intercom': (150, 160, 176), 'screen': (34, 40, 52), 'key': (120, 128, 142), 'keyhit': (240, 140, 50)}


def place(root, name, items, dz=None, dx=0.0, dy=0.0):
    """items の各ボディを 1 つのコンポーネントへ。dz は部品名 -> z のずらし（展開図用）。"""
    occ = C.new_occ(root, name)
    for n, (b, col) in items.items():
        m = C.mtx(tx=dx, ty=dy, tz=(dz or {}).get(n, 0.0))
        body = C.moved(b, m) if (dz or dx or dy) else C.copyb(b)
        C.add(occ.component, body, n, C.appearance('bp %s %s' % (col, COL[col]), COL[col]))
    return occ


def checks(items):
    """ボディ同士の重なり（mm3）。想定外のものだけを返す。"""
    names = list(items)
    res = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            v = C.overlap(items[a][0], items[b][0])
            if v > 0.5:
                res.append((a, b, round(v, 2)))
    return res
