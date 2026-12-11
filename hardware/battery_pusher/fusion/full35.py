# v35（2026-12-06）: v34 の中身を、実物の追加基板 v1 と部品に合わせて直した。外形は v33 と同じで、前面にスピーカーの穴とマイクの穴だけが増える。
# ユーザー指示（12/06）: スピーカーは右の翼に入れる。
# 追加基板 v1（hardware/xiao_bff/jlcpcb）: 17.78×21.135×1.025、部品はすべて裏面（J1 USB-C、MK1 LMD3526、U3 MAX98357A、D1、C6〜C9、R1・R2・R8）。
#   マイクの音の穴は基板に開いていない（ドリルに MK1 の穴がない）ので、上向きの穴のマイクとみなし、裏面を前（+z）に向けて置く。
# - 重ね（前から）: 天井 −1.2 | 0.3 | J1 3.2 | 追加基板 1.025 | 0.5 | XIAO 基板 1.0 | XIAO の部品 3.2（仮定）| 0.4 | 蓋 −10.8
# - 電源: 口金の穴（ø3.6）に外からケーブルを通し、中ではんだ付け式の USB-C プラグ（シェル 8.4×2.6、長さ 10）を付けて J1 に挿す。
# - スピーカー: 手持ちの ø20・8 Ω・1 W（マルツで購入。見ていた品は GB 20-A、ø20±0.2×3.7、データシート 0000000200202808.pdf。
#   買った現物の型番は未確認）。設計の条件は厚さ 4 以下なので、ø20×4 で置く。翼の上の、インターホンに近い角。
#   箱の内径は、カプセル v5 で同じスピーカーが入った穴と同じ ø20.8（半径 10.0 + 0.4）。
#   前を向き、密閉の箱（刷る）に入れる。音は前面の穴（ø1.0）から出る。docs/spec.md の DXYD40-22P-4A は PSoC 6 版のもので、XIAO 版では使わない。
# - マイク: 前面の穴 ø1.0 の真下。TPU の筒でマイクの面まで音を通す。
# - FPC アンテナ（37.4×17.5）: 蓋の内側に貼る。XIAO の金属の殻から外し、スピーカーの磁石から約 5 mm 離す。
# - 余りの線のコイルはやめた（v34）。帯と札の位置は機種ごとに決まっているので、線は長さを合わせて作る。
import json, math
import adsk.core, adsk.fusion

F33 = '/Users/atsushi/Desktop/projects/hackathon/JPHacks2026/tka_2601/.claude/worktrees/fusion-smooth-design-f57363/hardware/battery_pusher/fusion/overview33.py'
g33 = {'__name__': 'ov33_lib'}
exec(compile(open(F33).read(), F33, 'exec'), g33)
G = g33['G']
tbox, tcyl, sph, uni, sub, rbox, add, app, tbm, cm, P = (G[n] for n in ('tbox', 'tcyl', 'sph', 'uni', 'sub', 'rbox', 'add', 'app', 'tbm', 'cm', 'P'))
inter, rround, rbox_x, chain, vol = (G[n] for n in ('inter', 'rround', 'rbox_x', 'chain', 'vol'))
horn33, boot33, half, fillet, interf, FAIL = (g33[n] for n in ('horn33', 'boot33', 'half', 'fillet', 'interf', 'FAIL'))
model_params_fixed = g33['model_params_fixed']
ZC, R, SG, SEAM, TUN = g33['ZC'], g33['R'], g33['SG'], g33['SEAM'], g33['TUN']
G['g']['COL'].update({'lid': (232, 230, 222), 'spk': (110, 165, 190), 'ant': (225, 170, 40), 'pcb': (40, 120, 70)})
ICS = json.load(open(F33.rsplit('/fusion/', 1)[0] + '/calc/intercoms.json'))

WX = 9.0          # 札の中心から、線の窓までの x（−x 側）
YW = 2.5          # 線の通路の、帯の軸からの y（A の側、−y）
RCH = 1.4         # 通路の半径（束 ø2.4 + すき間）
WALL_CHK = 2.2    # 通路のまわりに残したい壁（半径。通路 1.4 + 壁 0.8）
# 留め（左の根元）。x は左の側面線 XL からの距離（+ が内側）
TG_Y = (-3.6, -1.0)        # 舌の y（YR から）
TG_Z = (4.0, 5.2)          # 舌の z
TG_X0, TG_ROOT = -5.4, 9.2  # 舌の先と、舌が A につながる位置
BARB_X = (-5.4, -3.4)      # 爪（+x 側の面が掛かり）
PIN_X = -4.5
# 親機の中（u = x − XR、v = y − y0）
BW, BL = 17.78, 21.135      # 追加基板 v1（XIAO と同じ大きさ）
BV = 10.7                   # 基板の下の端の v（下にプラグ、上の端の上を線の束が通る）
Z_J1T, Z_BF, Z_BB = -1.5, -4.7, -5.725       # J1 の上、追加基板の裏面（前）と表面
Z_XF, Z_XB, Z_XC = -6.225, -7.225, -10.4     # XIAO 基板の前と後ろ、XIAO の部品の後ろ（部品 3.2 は仮定）
SPK_U, SPK_V = 14.6, 59.8   # スピーカーの中心（箱 ø22.4 と空洞の壁の間 1.0。天井の縁の丸み r1.0 を避ける）
SPK_IN, SPK_OUT = 10.4, 11.2  # 箱の内と外の半径（内はカプセル v5 で手持ちのスピーカーが入った値）
ANT_U, ANT_V = (11.0, 28.5), (32.2, 69.6)    # FPC アンテナ（17.5×37.4）。空洞の角の丸み（r9）と縁の丸み（1.0）を避ける


def wire_pts(XR, XCR, YR, u_rise=15.0, u_end=1.7):
    """右の翼の空洞の中（z −2.8）を側面線から u_rise まで来て、そこから根元の中を S 字（smoothstep）で上がり、
    側面線の u_end 外で帯の軸の高さになる。根元の上面は外へ行くほど低いので、空洞を出るのは根元が厚い所（u ≤ 15）にする。
    12/06: u 25→1.7 のなだらかな S 字では、u 16〜20 で通路の上の壁が 0.3 mm になった（検査で 10.8 mm³ が外へ出た）。"""
    Z0 = -2.8
    pts = []
    u0 = XCR + 9.0 - XR
    for i in range(0, 5):
        u = u0 + (u_rise - u0) * i / 5.0
        pts.append((XR + u, YR - YW, Z0))
    for i in range(0, 25):
        u = u_rise + (u_end - u_rise) * i / 24.0
        t = (u_rise - u) / (u_rise - u_end)
        pts.append((XR + u, YR - YW, Z0 + (ZC - Z0) * t * t * (3 - 2 * t)))
    return pts


def pusher_inside(px, fy, YR):
    """札の中身（札の中心 px、指の y = fy）。full32 と同じ寸法（FS0307 20×17.3×9、ピニオン、ラック 3×3.15、指 ø4.8）。"""
    ax_y = fy + 6.97
    zax = 8.9
    parts = {}
    parts['servo'] = (tbox(px - 12.5, ax_y - 10.0, zax - 4.5, px + 4.8, ax_y + 10.0, zax + 4.5), 'servo')
    pin = tcyl((px + 4.8, ax_y, zax), (px + 8.4, ax_y, zax), 3.9)
    uni(pin, tcyl((px + 8.7, ax_y, zax), (px + 11.7, ax_y, zax), 5.3))
    parts['pinion'] = (pin, 'metal')
    parts['rack'] = (tbox(px + 8.7, fy - 1.575, 2.0, px + 11.7, fy + 1.575, 14.4), 'rackc')
    parts['finger'] = (tcyl((px + 10.2, fy, 1.2), (px + 10.2, fy, 2.0), 2.4), 'padtpu')
    return parts


def replace(c, des, body, newtemp, name, col):
    body.deleteMe()
    return add(c, des, newtemp, name, col)


def make_model35(des, root, m, ox, oy):
    W, H, D, SH, INS, YR = m['W'], m['H'], m['D'], m['SH'], m['INS'], m['YR']
    XL, XR, YB = -W / 2, W / 2, -H / 2
    XC_OFF, XC_OFF_R = G['XC_OFF'], G['XC_OFF_R']
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component
    c.name = 'full35_' + m['id']
    info = {}
    # ---- インターホン（v33 と同じ）
    body = rbox(XL, YB, -SH, XR, YB + H, 0, m['rc'])
    uni(body, rbox(XL + INS, YB + INS, -D, XR - INS, YB + H - INS, -SH, 2.0))
    t_sl = m.get('slant', 0.0)
    cutb = {}
    if t_sl > 0:
        th = math.atan(t_sl / 12.0)
        for sd in (-1, 1):
            edge_ = XL if sd < 0 else XR
            cb = tbox(min(edge_, edge_ + sd * 60.0), YB - 5.0, -80.0, max(edge_, edge_ + sd * 60.0), YB + H + 5.0, 40.0)
            mr = adsk.core.Matrix3D.create()
            mr.setToRotation(sd * th, adsk.core.Vector3D.create(0, 1, 0), P(edge_, 0, 0))
            tbm.transform(cb, mr)
            cutb[sd] = cb
            sub(body, tbm.copy(cb))
    add(c, des, body, 'intercom', 'body')
    if m['screen']:
        cx, cy, w, h = m['screen']
        add(c, des, rbox(cx - w / 2, cy - h / 2, 0, cx + w / 2, cy + h / 2, 0.3, 3.0), 'screen', 'screen')
    for i, b in enumerate(m['buttons']):
        if b['shape'] == 'round':
            add(c, des, tcyl((b['cx'], b['cy'], 0), (b['cx'], b['cy'], 0.9), b['w'] / 2), 'key%d' % i, 'keygrey')
        else:
            add(c, des, rbox(b['cx'] - b['w'] / 2, b['cy'] - b['h'] / 2, 0, b['cx'] + b['w'] / 2, b['cy'] + b['h'] / 2, 0.9, max(0.3, min(5.0, b['h'] / 2 - 0.2))), 'key%d' % i, 'keygrey')
    # ---- 翼と側面の面
    y0, y1 = m['wing_y']
    y1R = y1 + 3.2
    wings = {}
    box_w = {}
    for sd, tg in ((-1, 'L'), (1, 'R')):
        edge = XL if sd < 0 else XR
        xa, xb = sorted((edge + sd * G['LINER'], edge + sd * (G['LINER'] + (G['WING_WR'] if sd > 0 else G['WING_W']))))
        wings[tg] = rround(xa, y0, -12.0, xb, y1R if sd > 0 else y1, 0.0, 2.5, 11.9)
        box_w[tg] = (xa, xb)
        la, lb = sorted((edge, edge + sd * G['LINER']))
        if sd in cutb:
            lw = tbox(min(edge - sd * 12.0, edge + sd * G['LINER']), y0 + 13.0, -9.4, max(edge - sd * 12.0, edge + sd * G['LINER']), y1 - 13.0, -2.6)
            inter(lw, tbm.copy(cutb[sd]))
            add(c, des, lw, 'sponge_wedge_' + tg, 'sponge')
        else:
            add(c, des, rbox_x(la, lb, y0 + 13.0, y1 - 13.0, -9.4, -2.6, 3.4), 'liner_' + tg, 'padtpu')
    XCR, XCL = XR + XC_OFF_R, XL - XC_OFF
    kR = (18.0 + XC_OFF_R - XC_OFF) / 18.0
    hornR, xsR = horn33(XR, 1, XC_OFF_R + 8.3 * kR, YR)
    hornL, xsL = horn33(XL, -1, XC_OFF + 8.3, YR)
    A = half(xsL + SEAM, xsR + 0.5, YR, upper=False)
    wR = uni(wings['R'], hornR, A)
    uni(wR, boot33(XCR, y0))
    bR = add(c, des, wR, 'right_wing_rootA_bandA', 'part')
    B = half(xsL - 0.5, xsR - SEAM, YR, upper=True)
    wL = uni(wings['L'], hornL, B)
    bL = add(c, des, wL, 'left_wing_rootB_bandB', 'part')
    peb = []
    for i, (px, reach) in enumerate(m['pushers']):
        fy = YR - reach
        y0p = fy - 11.7
        p = rround(px - 14.0, y0p, 2.1, px + 14.0, YR + 7.5, 15.9, 3.0, 7.0)
        sub(p, tcyl((px - 20, YR, ZC), (px + 20, YR, ZC), R + TUN))
        peb.append((add(c, des, p, 'pusher%d' % i, 'part'), px, fy, y0p))
    # ---- 面のつなぎ（v33 と同じ G2 フィレット）。中を抜くのはこの後
    for body_, sd, xw0, xw1 in ((bR, 1, XR + 1.2, XR + 1.2 + G['WING_WR']), (bL, -1, XL - 1.2 - G['WING_W'], XL - 1.2)):
        tag = 'R' if sd > 0 else 'L'
        info['fillet_root_' + tag] = fillet(c, body_, lambda b, e, xw0=xw0, xw1=xw1: b[4] > -2.7 and b[5] < 0.3 and b[0] > xw0 - 0.05 and b[1] < xw1 and b[2] > YR - 14 and b[3] < YR + 14,
                                           (2.5, 2.0, 1.5), m['id'] + ':root_' + tag)
    info['fillet_boot'] = fillet(c, bR, lambda b, e: b[2] > y0 - 0.5 and b[3] < y0 + 1.5 and b[0] > XCR - 8 and b[1] < XCR + 8, (2.0, 1.5, 1.0), m['id'] + ':boot')
    for pb, px, fy, y0p in peb:
        fillet(c, pb, lambda b, e, px=px: (abs(b[0] - (px - 14.0)) < 0.3 and abs(b[1] - (px - 14.0)) < 0.3) or (abs(b[0] - (px + 14.0)) < 0.3 and abs(b[1] - (px + 14.0)) < 0.3),
               (1.5, 1.2, 0.8), m['id'] + ':pusher_mouth')

    # ================= 中身と機構 =================
    xa, xb = box_w['R']
    wxs = [px - WX for px, _ in m['pushers']]
    x_far = min(wxs)                                                     # 通路のいちばん左の窓
    pts = wire_pts(XR, XCR, YR) + [(x_far, YR - YW, ZC)]
    nR = tbm.copy(bR.listOfBodies[0] if hasattr(bR, 'listOfBodies') else bR)
    solid_ref = tbm.copy(nR)
    # 留めの舌（帯 A の先から左の根元の中へ）。A の中に舌の逃げ（上 1.2、横 0.4）を掘ってから足す
    sub(nR, tbox(xsL - 0.01, YR - 4.0, 3.8, XL + TG_ROOT, YR - 0.6, 6.4))
    tongue = tbox(XL + TG_X0, YR + TG_Y[0], TG_Z[0], XL + TG_ROOT + 0.6, YR + TG_Y[1], TG_Z[1])
    barb = inter(tcyl((XL + BARB_X[1], YR + TG_Y[0] - 0.1, 5.0), (XL + BARB_X[1], YR + TG_Y[1] + 0.1, 5.0), 2.0),
                 tbox(XL + BARB_X[0], YR + TG_Y[0], 3.0, XL + BARB_X[1], YR + TG_Y[1], 4.05))
    uni(tongue, barb)
    uni(nR, tongue)
    # 親機の空洞（壁 1.2）
    cav = rround(xa + 1.2, y0 + 1.2, -10.8, xb - 1.2, y1R - 1.2, -1.2, 1.0, 9.0)
    sub(nR, tbm.copy(cav))
    # 線の通路と窓
    sub(nR, chain(pts, RCH))
    for wx in wxs:
        sub(nR, tcyl((wx, YR - YW, ZC), (wx, YR - 6.2, ZC), 1.6))
    # 電源の線の穴（口金と翼の壁）
    sub(nR, tcyl((XCR, y0 - 14.5, -6.0), (XCR, y0 + 1.6, -6.0), 1.8))
    # 基板の横の位置決め（天井から下りる板 2 枚。基板の ±x の縁に 0.1 のすき間）
    for sx in (-1, 1):
        xr0, xr1 = sorted((XCR + sx * (BW / 2 + 0.1), XCR + sx * (BW / 2 + 0.6)))
        uni(nR, tbox(xr0, y0 + BV + 3.0, Z_XB - 0.1, xr1, y0 + BV + 19.0, -1.1))
    # スピーカーの穴（前面、ø1.0 を 2.2 の六角の並び、半径 6.8 の内側）
    scx, scy = XR + SPK_U, y0 + SPK_V
    nh = 0
    for j in range(-4, 5):
        for i in range(-4, 5):
            hx = scx + 2.2 * i + (1.1 if j % 2 else 0.0)
            hy = scy + 1.905 * j
            if math.hypot(hx - scx, hy - scy) <= 6.8:
                sub(nR, tcyl((hx, hy, -1.4), (hx, hy, 0.2), 0.5))
                nh += 1
    info['spk_holes'] = nh
    # マイクの穴（前面、MK1 の真上）
    mcx, mcy = XCR + 4.4, y0 + BV + BL / 2
    sub(nR, tcyl((mcx, mcy, -1.4), (mcx, mcy, 0.2), 0.5))
    # 蓋（翼の裏、平らな所の内側だけ。合わせ目は裏の面に出る）
    lidR = inter(tbm.copy(nR), rbox(xa + 2.5, y0 + 2.5, -12.5, xb - 2.5, y1R - 2.5, -10.8, 7.7))
    sub(nR, rbox(xa + 2.4, y0 + 2.4, -12.5, xb - 2.4, y1R - 2.4, -10.8, 7.8))
    bR = replace(c, des, bR, nR, 'right_wing_rootA_bandA', 'part')
    add(c, des, lidR, 'right_wing_lid', 'lid')
    # 通路の壁の検査: 通路を r2.2 に太らせたものが、部品の外（空洞と窓を除く）へ出る体積
    chk = chain(pts, WALL_CHK)
    sub(chk, solid_ref)
    sub(chk, cav)
    for wx in wxs:
        sub(chk, tcyl((wx, YR - YW, ZC), (wx, YR - 8.0, ZC), WALL_CHK + 1.0))
    try:
        info['channel_wall_out_mm3'] = round(vol(chk), 2)
    except Exception:
        info['channel_wall_out_mm3'] = 0.0
    # ---- 左の根元: 留めの部屋、爪の段、外すピンの穴
    nL = tbm.copy(bL)
    sub(nL, tbox(XL - 5.6, YR - 4.0, 3.8, xsL + 0.01, YR - 0.6, 6.4))
    sub(nL, tbox(XL - 5.6, YR - 4.0, 2.8, XL - 3.3, YR - 0.6, 3.81))
    sub(nL, tcyl((XL + PIN_X, YR - 2.3, -12.5), (XL + PIN_X, YR - 2.3, 3.0), 0.7))
    bL = replace(c, des, bL, nL, 'left_wing_rootB_bandB', 'part')
    # ---- 親機の中身（追加基板 v1 の裏面を前に向ける）
    bx0, bx1, by0, by1 = XCR - BW / 2, XCR + BW / 2, y0 + BV, y0 + BV + BL
    add(c, des, tbox(bx0, by0, Z_BB, bx1, by1, Z_BF), 'bff_board', 'pcb')
    j1y0 = by0 + 1.21
    add(c, des, tbox(XCR - 4.47, j1y0, Z_BF, XCR + 4.47, j1y0 + 7.35, Z_J1T), 'bff_J1_usbc', 'metal')
    add(c, des, tbox(mcx - 1.75, mcy - 1.325, Z_BF, mcx + 1.75, mcy + 1.325, Z_BF + 0.98), 'bff_MK1_mic', 'metal')
    parts = tbox(XCR + 4.4 - 1.5, by0 + BL / 2 + 5.4 - 1.5, Z_BF, XCR + 4.4 + 1.5, by0 + BL / 2 + 5.4 + 1.5, Z_BF + 0.75)     # U3
    uni(parts, tbox(XCR - 3.4 - 0.8, by0 + BL / 2 + 5.0 - 1.35, Z_BF, XCR - 3.4 + 0.8, by0 + BL / 2 + 5.0 + 1.35, Z_BF + 1.1))  # D1
    uni(parts, tbox(XCR - 5.6 - 0.625, by0 + BL / 2 + 3.6 - 1.0, Z_BF, XCR - 5.6 + 0.625, by0 + BL / 2 + 3.6 + 1.0, Z_BF + 1.25))  # C9
    uni(parts, tbox(XCR + 0.6 - 1.0, by0 + BL / 2 + 2.9 - 0.625, Z_BF, XCR + 0.6 + 1.0, by0 + BL / 2 + 2.9 + 0.625, Z_BF + 1.25))  # C6
    add(c, des, parts, 'bff_parts', 'servo')
    xi = tbox(bx0 + 0.0, by0, Z_XB, bx1, by0 + 21.0, Z_XF)
    uni(xi, tbox(bx0 + 0.5, by0 + 0.3, Z_XC, bx1 - 0.5, by0 + 20.7, Z_XB))
    add(c, des, xi, 'xiao', 'board')
    g_ = tcyl((mcx, mcy, -1.2), (mcx, mcy, Z_BF + 0.98), 1.5)
    sub(g_, tcyl((mcx, mcy, -1.3), (mcx, mcy, Z_BF + 0.9), 0.55))
    add(c, des, g_, 'mic_gasket', 'padtpu')
    add(c, des, tbox(XCR - 7.0, by0 + 2.0, -10.8, XCR + 7.0, by0 + 19.0, -10.45), 'board_pad', 'padtpu')
    # 電源: ケーブル（口金の中まで）、むいた 2 本の線、はんだ付け式の USB-C プラグ
    add(c, des, tcyl((XCR, y0 - 45.0, -6.0), (XCR, y0 + 1.4, -6.0), 1.7), 'power_cable', 'cable')
    zc_ = (Z_J1T + Z_BF) / 2.0
    plug = tbox(XCR - 4.2, j1y0 - 6.6, zc_ - 1.3, XCR + 4.2, j1y0, zc_ + 1.3)
    uni(plug, tbox(XCR - 4.8, j1y0 - 10.0, zc_ - 1.7, XCR + 4.8, j1y0 - 6.6, zc_ + 1.7))
    add(c, des, plug, 'usb_plug', 'metal')
    for sx in (-1, 1):
        add(c, des, chain([(XCR + sx * 0.9, y0 + 0.6, -6.0), (XCR + sx * 0.9, y0 + 1.4, -5.9), (XCR + sx * 1.6, y0 + 2.3, -4.6), (XCR + sx * 1.6, j1y0 - 9.6, zc_)], 0.45), 'pwr_wire%d' % (sx > 0), 'wire')
    # 札へ行く線の束（XIAO の +x 側のピン: 5V、GND、D8〜D10）。基板の横を通って、根元の通路へ入る
    bp = [(XR + 28.6, y0 + 20.0, -8.6), (XR + 28.6, y0 + 30.5, -8.6), (XR + 28.6, y0 + 33.2, -5.0), (XR + 27.6, YR - YW + 0.1, -3.0)] + pts
    add(c, des, chain(bp, 1.2), 'wire_bundle', 'wire')
    # スピーカーと箱
    add(c, des, tcyl((scx, scy, -1.6), (scx, scy, -5.6), 10.0), 'speaker', 'spk')
    gk = tcyl((scx, scy, -1.2), (scx, scy, -1.6), 10.0)
    sub(gk, tcyl((scx, scy, -1.1), (scx, scy, -1.7), 7.6))
    add(c, des, gk, 'spk_gasket', 'padtpu')
    bx = tcyl((scx, scy, -1.2), (scx, scy, -8.8), SPK_OUT)
    sub(bx, tcyl((scx, scy, -1.1), (scx, scy, -8.0), SPK_IN))
    lhx, lhy = scx + 5.0, scy - 7.0
    sub(bx, tcyl((lhx, lhy, -7.9), (lhx, lhy, -8.9), 0.8))
    add(c, des, bx, 'spk_box', 'lid')
    add(c, des, chain([(lhx, lhy, -7.0), (lhx, lhy, -9.5), (XR + 21.5, y0 + 40.0, -9.5), (XR + 21.5, y0 + 34.5, -8.5), (XR + 21.5, by1 + 0.8, -5.0)], 0.5), 'spk_lead', 'wire')
    # FPC アンテナ（蓋の内側）と U.FL の線
    add(c, des, tbox(XR + ANT_U[0], y0 + ANT_V[0], -10.8, XR + ANT_U[1], y0 + ANT_V[1], -10.65), 'antenna_fpc', 'ant')
    add(c, des, chain([(XCR + 2.0, by0 + 19.5, -9.8), (XCR + 2.0, y0 + ANT_V[0] + 1.3, -10.0)], 0.6), 'ufl_cable', 'cable')
    # 数値
    info['stack_mm'] = round(Z_J1T - Z_XC, 2)
    info['stack_gap_front_back'] = (round(-1.2 - Z_J1T, 2), round(Z_XC + 10.8, 2))
    ic = ICS.get(m['id'], {}) if ICS else {}
    sg_ = -1.0 if m['rot'] else 1.0
    if ic.get('mic'):
        mx, my = sg_ * ic['mic'][0], sg_ * ic['mic'][1]
        info['spk_to_intercom_mic_mm'] = round(math.hypot(scx - mx, scy - my), 1)
    if ic.get('grille'):
        gx, gy = sg_ * ic['grille'][0], sg_ * ic['grille'][1]
        info['mic_to_intercom_grille_mm'] = round(math.hypot(mcx - gx, mcy - gy), 1)
    info['spk_xy'] = (round(scx, 1), round(scy, 1))
    # ---- 札: 空洞、ラックの穴、筒の穴、裏の蓋、中身、筒、札の中の線
    for i, (pb, px, fy, y0p) in enumerate(peb):
        nb = tbm.copy(pb)
        cavp = rround(px - 12.8, y0p + 1.2, 3.3, px + 12.8, YR - 7.2, 14.7, 1.8, 5.8)
        cav_keep = tbm.copy(cavp)
        sub(nb, cavp)
        sub(nb, tbox(px + 8.0, fy - 2.9, 1.9, px + 12.0, fy + 2.7, 3.5))
        wx = px - WX
        sub(nb, tcyl((wx, YR - 5.0, ZC), (wx, YR - 9.6, ZC), 1.6))      # 札の角の丸みで天井が下がる所まで抜く
        lid = inter(tbm.copy(nb), rbox(px - 11.0, y0p + 3.0, 1.9, px + 11.0, YR - 9.0, 3.3, 4.0))
        sub(nb, rbox(px - 11.1, y0p + 2.9, 1.9, px + 11.1, YR - 8.9, 3.3, 4.1))
        replace(c, des, pb, nb, 'pusher%d' % i, 'part')
        add(c, des, lid, 'pusher%d_lid' % i, 'lid')
        for nm, (b, col) in pusher_inside(px, fy, YR).items():
            if nm in ('servo', 'pinion'):
                t_ = tbm.copy(b)
                sub(t_, tbm.copy(cav_keep))
                try:
                    info['%s%d_out' % (nm, i)] = round(vol(t_), 2)
                except Exception:
                    info['%s%d_out' % (nm, i)] = 0.0
            add(c, des, b, '%s%d' % (nm, i), col)
        gr = tcyl((wx, YR - 9.2, ZC), (wx, YR - 4.0, ZC), 1.5)
        uni(gr, inter(tbox(wx - 2.5, YR - 9.2, ZC - 1.0, wx + 2.5, YR - 6.9, ZC + 1.0), tbm.copy(cav_keep)))   # 鍔は札の天井の形に沿わせる
        sub(gr, tcyl((wx, YR - 9.6, ZC), (wx, YR - 4.0, ZC), 1.0))
        add(c, des, gr, 'locator%d' % i, 'lid')
        lead = chain([(wx, YR - YW, ZC), (wx, YR - 9.8, ZC), (wx, YR - 11.0, 8.0), (wx, YR - 13.2, 8.9)], 0.8)
        add(c, des, lead, 'lead%d' % i, 'wire')
    # ---- 留めの数値（PLA、E=3.5 GPa、降伏ひずみ 約 2 %）
    Lf = (TG_ROOT - TG_X0)
    info['tongue_strain_pct'] = round(1.5 * (TG_Z[1] - TG_Z[0]) * 0.8 / Lf ** 2 * 100, 2)
    info['tongue_stress_30N_MPa'] = round(30.0 / ((TG_Z[1] - TG_Z[0]) * (TG_Y[1] - TG_Y[0])), 1)
    info['channel_end_to_tongue_mm'] = round((x_far - RCH) - (XL + TG_ROOT), 1)
    mt = adsk.core.Matrix3D.create()
    if m['rot']:
        mt.setToRotation(math.pi, adsk.core.Vector3D.create(0, 0, 1), adsk.core.Point3D.create(0, 0, 0))
    tr = adsk.core.Matrix3D.create()
    tr.translation = adsk.core.Vector3D.create(ox / 10.0, oy / 10.0, 0)
    mt.transformBy(tr)
    occ.transform = mt
    return occ, info


INTENDED = (('wire_bundle', 'lead'), ('lead', 'wire_bundle'), ('pwr_wire', 'usb_plug'), ('usb_plug', 'pwr_wire'), ('pwr_wire', 'power_cable'), ('power_cable', 'pwr_wire'),
            ('ufl_cable', 'xiao'), ('xiao', 'ufl_cable'))


def build35(ids, ncol=4, dx=300.0, dy=290.0, docn='MONBAN_full_v35', check=True):
    del FAIL[:]
    doc = app.activeDocument
    if doc is None or doc.name.replace('*', '').strip() != docn:
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        doc.name = docn
    des = adsk.fusion.Design.cast(app.activeProduct)
    des.designType = adsk.fusion.DesignTypes.DirectDesignType
    root = des.rootComponent
    for i in reversed(range(root.occurrences.count)):
        root.occurrences.item(i).deleteMe()
    out = []
    for n, mid in enumerate(ids):
        m = model_params_fixed(mid)
        occ, info = make_model35(des, root, m, (n % ncol) * dx, -(n // ncol) * dy)
        info.update(id=mid)
        if check:
            res = interf(occ.component, des)
            info['interference'] = [r for r in res if not any(r[0].startswith(a) and r[1].startswith(b) for a, b in INTENDED)]
        out.append(info)
    return out, list(FAIL), doc
