# v36（2026-12-06）: v35 の中身を、基板の EAGLE データ・部品のデータシート・過去の実測と照らして作り直した。外形は v33 と同じ。
# 出どころ: xiao_bff/eagle/xiao_bff_v1.brd（部品の座標）、capsule/PARTS.md（XIAO、スピーカーの穴 ø20.3 の実測）、
#   GCT USB4110 図面、LMD3526T261 図面、Samsung CL21、CJ B5819W、Maxim MAX98357A、マルツ GB 20-A 図面。
# 基板の座標（README と同じ）: XIAO の側から見て +y が XIAO の USB-C。翼の中では外側の面（部品）が前（+z）なので x は左右が逆になる。
# - 重ね（前から）: 天井 −1.2 に J1 の殻が当たる | J1 3.26 | 追加基板 1.0（+0.1 の公差）| はんだ 0.1〜0.5 | XIAO 1.25 | XIAO の USB-C 3.21 | 蓋 −10.8。
#   間は最悪の値（はんだ 0.5、追加基板 1.1）で置き、残り 0.28。XIAO の裏の足（USB-C、シールド）がどれだけ出るかで間が決まるので、実物で測る。
# - 電源: 普通の USB-C プラグは入らない（差し口の中心が基板から 1.68、外装 6.5 の半分 3.25 → 天井を 1.37 越える）。
#   使わないサーボ 3 のパッド（+5V、GND）に電源の線をじかにはんだ付けする。サーボ 3 の +5V は J1 の 5 V と同じ線で、D1 を通って XIAO に行く。
# - マイク: LMD3526T261 は上面に音の穴（ø0.5、中心から 0.77 ずれる）。前の壁から筒を下ろし、PU の輪で音の穴のまわりを囲む。
# - スピーカー: ø20.3 の穴（11/04 にユーザーが「ピッタリ」と確かめた値）。厚さは実測の 4.0。端子は裏の縁（6 時）。
# - アンテナ: 蓋の内側。XIAO の USB-C のはみ出し（1.53）から離すため、基板を v35 より 4.7 下げた。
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
BW, BL = 17.78, 21.135      # 追加基板 v1 と XIAO（同じ外形、角 R1.905）
BV = 6.0                    # 基板の下の端の v（v35 は 10.7。プラグをやめたので下げ、アンテナを XIAO の USB-C から離す）
Z_J1T = -1.2                # J1 の殻の上が天井に当たる（前の止め）
Z_BF = Z_J1T - 3.26         # 追加基板の外側の面（前）
Z_BB = Z_BF - 1.1           # 追加基板の内側の面（1.0 + 公差 0.1）
Z_XF = Z_BB - 0.5           # XIAO の裏（はんだと XIAO の裏の足で 0.1〜0.5。最悪の 0.5）
Z_XB = Z_XF - 1.25          # XIAO の部品面（STEP の 1.25）
MIC_BOSS_Z = -2.3           # マイクの筒の下の端
SPK_U, SPK_V = 15.2, 59.3   # スピーカーの中心。箱 ø21.9 が蓋の口（u 3.6〜31.8、v 〜70.8）を 0.4 以上の余裕で通る位置
SPK_IN, SPK_OUT = 10.15, 10.95  # 箱の内（ø20.3、11/04 にピッタリと確かめた穴）と外（壁 0.8）
ANT_V0 = 32.6               # アンテナの下の端の v（37.4 で v 70.0 まで。蓋の口の中）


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


def make_model36(des, root, m, ox, oy):
    W, H, D, SH, INS, YR = m['W'], m['H'], m['D'], m['SH'], m['INS'], m['YR']
    XL, XR, YB = -W / 2, W / 2, -H / 2
    XC_OFF, XC_OFF_R = G['XC_OFF'], G['XC_OFF_R']
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component
    c.name = 'full36_' + m['id']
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
    # 基板の止め（天井から下りる。すき間 0.15）。横: 長い辺の両側、折り跡（y −0.2〜+2.8 の ±0.5）を避けて 2 つずつ。
    # 縦: 下の端（J1 の両脇、電源の線を避ける）と上の端（線とスピーカーの線を避ける）
    by0_, by1_ = y0 + BV, y0 + BV + BL
    cy_ = by0_ + BL / 2
    for sx in (-1, 1):
        xr0, xr1 = sorted((XCR + sx * (BW / 2 + 0.15), XCR + sx * (BW / 2 + 0.75)))
        for ya, yb in ((by0_ + 1.5, cy_ - 0.7), (cy_ + 3.3, by1_ - 1.5)):
            uni(nR, tbox(xr0, ya, Z_BB - 0.3, xr1, yb, -1.1))
    for xa_, xb_ in ((XCR - 7.0, XCR - 6.0), (XCR + 8.1, XCR + 9.0)):
        uni(nR, tbox(xa_, by0_ - 1.15, Z_BB - 0.3, xb_, by0_ - 0.15, -1.1))
    for xa_, xb_ in ((XCR - 8.4, XCR - 7.4), (XCR + 7.4, XCR + 8.4)):
        uni(nR, tbox(xa_, by1_ + 0.15, Z_BB - 0.3, xb_, by1_ + 1.15, -1.1))
    # マイクの筒（前の壁から下ろす。外 ø2.6、穴 ø1.4）
    mcx0, mcy0 = XCR + 4.4, cy_ + 0.77
    uni(nR, tcyl((mcx0, mcy0, MIC_BOSS_Z), (mcx0, mcy0, -1.1), 1.3))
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
    sub(nR, tcyl((mcx0, mcy0, MIC_BOSS_Z - 0.1), (mcx0, mcy0, -1.0), 0.7))
    sub(nR, tcyl((mcx0, mcy0, -1.4), (mcx0, mcy0, 0.2), 0.5))
    # 蓋（翼の裏、平らな所の内側だけ。合わせ目は裏の面に出る）
    lidR = inter(tbm.copy(nR), rbox(xa + 2.5, y0 + 2.5, -12.5, xb - 2.5, y1R - 2.5, -10.8, 7.7))
    sub(nR, rbox(xa + 2.4, y0 + 2.4, -12.5, xb - 2.4, y1R - 2.4, -10.8, 7.8))
    nR_final = tbm.copy(nR)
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
    # ---- 親機の中身（v36: 実物の寸法）
    bx0, bx1, by0, by1 = XCR - BW / 2, XCR + BW / 2, y0 + BV, y0 + BV + BL
    cy = by0 + BL / 2

    def gx(xt):                       # 基板の座標（XIAO の側から見た x）→ 翼の x
        return XCR - xt

    def bxy(xt, yt, hx, hy, z0, z1):  # 基板の座標で中心と半幅
        return tbox(gx(xt) - hx, cy + yt - hy, z0, gx(xt) + hx, cy + yt + hy, z1)
    brd = rbox(bx0, by0, Z_BB, bx1, by1, Z_BF, 1.905)
    for sx in (-1, 1):                # パネルの折り跡 0.3（y −0.2〜+2.8）
        uni(brd, bxy(sx * (BW / 2 + 0.15), 1.3, 0.15, 1.5, Z_BB, Z_BF))
    add(c, des, brd, 'bff_board', 'pcb')
    j1 = bxy(0.0, -BL / 2 + 3.675, 4.47, 3.675, Z_BF, Z_BF + 3.26)                 # GCT USB4110: 8.94×7.35、高さ 3.26、口は基板の端
    for yt in (-3.79, -7.7175):
        for sx in (-1, 1):
            uni(j1, bxy(sx * 5.06, yt, 0.6, 0.5, Z_BF, Z_BF + 1.0))                  # 殻の足（11.3 の幅）
    add(c, des, j1, 'bff_J1_usbc', 'metal')
    add(c, des, bxy(-4.4, 0.0, 1.325, 1.75, Z_BF, Z_BF + 1.15), 'bff_MK1_mic', 'metal')   # 3.5（y）×2.65（x）×1.15
    parts = bxy(-4.4, 5.4, 1.55, 1.55, Z_BF, Z_BF + 0.8)                            # U3 TQFN 3×3、最大 0.8
    uni(parts, bxy(3.4, 5.0, 0.85, 1.4, Z_BF, Z_BF + 1.25))                         # D1 SOD-123 本体、最大 1.25
    uni(parts, bxy(3.4, 5.0, 0.45, 1.93, Z_BF, Z_BF + 0.5))                         # D1 の足（3.85）
    uni(parts, bxy(5.6, 3.6, 0.7, 1.08, Z_BF, Z_BF + 1.40))                         # C9 22 µF 0805、最大 1.40
    uni(parts, bxy(-0.6, 2.9, 1.08, 0.7, Z_BF, Z_BF + 1.45))                        # C6 10 µF 0805、最大 1.45
    for xt, yt in ((-1.7, 5.6), (-1.9, 0.5), (1.25, -1.6175), (-1.75, -1.6175), (1.2, 6.6)):
        uni(parts, bxy(xt, yt, 0.3, 0.55, Z_BF, Z_BF + 0.55))                       # C7、C8、R1、R2、R8（0402）
    add(c, des, parts, 'bff_parts', 'servo')
    jn = None                                                                       # XIAO のはんだ（外側の面の盛り上がり 0.5、XIAO の裏の端 0.5）
    for sx in (-1, 1):
        for k in range(7):
            yt = 7.6465 - 2.54 * k
            for b in (tcyl((gx(sx * 7.62), cy + yt, Z_BF), (gx(sx * 7.62), cy + yt, Z_BF + 0.5), 0.85),
                      bxy(sx * 8.255, yt, 0.635, 1.0, Z_XB - 0.5, Z_XB)):
                jn = b if jn is None else uni(jn, b)
    add(c, des, jn, 'xiao_solder', 'metal')
    pads = None                                                                     # 配線のパッド 11 個（0.9×1.2、ピッチ 1.2）のはんだ 0.4
    for k in range(11):
        b = bxy(-6.0 + 1.2 * k, 9.6, 0.45, 0.6, Z_BF, Z_BF + 0.4)
        pads = b if pads is None else uni(pads, b)
    add(c, des, pads, 'pad_solder', 'metal')
    xp = rbox(bx0, by0, Z_XB, bx1, by1, Z_XF, 1.905)
    add(c, des, xp, 'xiao_pcb', 'board')
    add(c, des, tbox(XCR - 4.47, by1 - 5.77, Z_XB - 3.21, XCR + 4.47, by1 + 1.53, Z_XB), 'xiao_usbc', 'metal')
    add(c, des, tbox(XCR - 6.3, by1 - 17.31, Z_XB - 2.0, XCR + 6.3, by1 - 6.71, Z_XB), 'xiao_shield', 'metal')
    bt = tbox(gx(-5.13), by1 - 2.87, Z_XB - 0.73, gx(-6.73), by1 - 0.27, Z_XB)
    uni(bt, tbox(gx(6.72), by1 - 2.89, Z_XB - 0.73, gx(5.12), by1 - 0.29, Z_XB))
    add(c, des, bt, 'xiao_buttons', 'keygrey')
    ufx, ufy = gx(-4.73), by0 + 1.905                                               # U.FL（3.0×3.1、高さ 1.25）と差したプラグ（高さ 2.5 まで）
    add(c, des, tbox(ufx - 1.8, ufy - 1.8, Z_XB - 2.5, ufx + 1.8, ufy + 1.8, Z_XB), 'ufl_plug', 'metal')
    # 前の壁のマイクの筒（翼に足した分は上の nR で作る）と PU の輪
    mcx, mcy = gx(-4.4), cy + 0.77
    rg = tcyl((mcx, mcy, MIC_BOSS_Z), (mcx, mcy, Z_BF + 1.15), 1.2)
    sub(rg, tcyl((mcx, mcy, MIC_BOSS_Z + 0.1), (mcx, mcy, Z_BF + 1.0), 0.55))
    add(c, des, rg, 'mic_foam', 'padtpu')
    # シールドを蓋へ押す PU のスポンジ（最悪の重ねで、蓋とシールドの間をちょうど埋める）
    add(c, des, tbox(XCR - 5.0, by1 - 16.0, -10.8, XCR + 5.0, by1 - 8.0, Z_XB - 2.0), 'shield_pad', 'padtpu')
    # 電源: ケーブル（口金の中まで）、2 本の線をサーボ 3 の +5V（外の線）と GND（内の線）へ
    add(c, des, tcyl((XCR, y0 - 45.0, -6.0), (XCR, y0 + 1.4, -6.0), 1.7), 'power_cable', 'cable')
    zt = Z_BF + 0.4 + 0.4
    add(c, des, chain([(XCR, y0 + 1.0, -5.3), (XCR, y0 + 2.0, -5.3), (XCR + 7.4, y0 + 3.6, -2.2), (XCR + 7.4, by1 - 3.0, -2.2),
                       (gx(-2.4), by1 - 3.0, -2.2), (gx(-2.4), by1 - 1.6, -2.6), (gx(-2.4), by1 - 0.97, zt)], 0.45), 'pwr_wire_5V', 'wire')
    add(c, des, chain([(XCR, y0 + 1.0, -6.7), (XCR, y0 + 2.0, -6.7), (XCR + 6.4, y0 + 5.4, -2.2), (XCR + 6.4, by1 - 4.2, -2.2),
                       (gx(-1.2), by1 - 4.2, -2.2), (gx(-1.2), by1 - 1.6, -2.6), (gx(-1.2), by1 - 0.97, zt)], 0.45), 'pwr_wire_GND', 'wire')
    # 札へ行く線: サーボ 1 の GND・+5V・信号と、サーボ 2 の信号（30 AWG ×4）。パッドから上の辺を越え、束になって根元の通路へ
    for nm, xt in (('S1_GND', 2.4), ('S1_5V', 1.2), ('S1_SIG', 0.0), ('S2_SIG', 3.6)):
        add(c, des, chain([(gx(xt), by1 - 0.97, zt), (gx(xt), by1 + 0.6, -3.0), (XCR - 1.8, by1 + 3.0, -2.8)], 0.4), 'sw_' + nm, 'wire')
    bp = [(XCR - 1.8, by1 + 3.0, -2.8), (XCR - 1.8, YR - YW, -2.8)] + [p for p in pts if p[0] < XCR - 1.9]
    add(c, des, chain(bp, 1.2), 'wire_bundle', 'wire')
    # スピーカー（GB 20-A: ø20、厚さは実測 4.0 で置く。枠 3.0 + 裏の磁石 ø10.7×1.0、端子は 6 時の縁）
    sp = tcyl((scx, scy, -1.6), (scx, scy, -4.6), 10.0)
    uni(sp, tcyl((scx, scy, -4.6), (scx, scy, -5.6), 5.35))
    uni(sp, tbox(scx - 2.5, scy - 9.6, -5.4, scx + 2.5, scy - 7.0, -4.6))
    add(c, des, sp, 'speaker', 'spk')
    gk = tcyl((scx, scy, -1.2), (scx, scy, -1.6), 10.0)
    sub(gk, tcyl((scx, scy, -1.1), (scx, scy, -1.7), 8.0))
    add(c, des, gk, 'spk_foam', 'padtpu')
    bx = tcyl((scx, scy, -1.2), (scx, scy, -8.8), SPK_OUT)
    sub(bx, tcyl((scx, scy, -1.1), (scx, scy, -8.0), SPK_IN))
    sub(bx, tcyl((scx, scy - 9.5, -5.0), (scx, scy - 11.5, -5.0), 1.0))             # 線の穴（6 時の壁）
    add(c, des, bx, 'spk_box', 'lid')
    add(c, des, chain([(scx, scy - 8.3, -5.0), (scx, scy - 12.0, -5.0), (gx(-5.4), by1 + 3.0, -2.6), (gx(-5.4), by1 + 0.6, -2.8),
                       (gx(-5.4), by1 - 0.97, zt)], 0.6), 'spk_lead', 'wire')
    # FPC アンテナ（蓋の内側、0.3 は裏紙と粘着を含む）と U.FL の線（XIAO の横を上がり、余りは輪にして基板の上に置く）
    ax0, ay0 = XCR - 8.75, y0 + ANT_V0
    add(c, des, tbox(ax0, ay0, -10.8, ax0 + 17.5, ay0 + 37.4, -10.5), 'antenna_fpc', 'ant')
    zc_ = Z_XB - 1.4
    rr = 6.0
    lc = (XCR + 8.0, by1 + 9.0)
    loop = [(lc[0] + rr * math.cos(a), lc[1] + rr * math.sin(a), -8.6) for a in [math.radians(-90 + 30 * k) for k in range(13)]]
    add(c, des, chain([(ufx + 1.6, ufy, zc_), (XCR + 10.6, ufy + 0.5, -8.6), (XCR + 10.6, by1 + 2.0, -8.6), (lc[0], lc[1] - rr, -8.6)] + loop[1:]
                      + [(ax0 + 15.0, ay0 + 4.0, -9.4), (ax0 + 15.0, ay0 + 1.0, -9.93)], 0.565), 'ufl_cable', 'cable')
    # 入れる道（蓋の口から後ろへ掃く）: 基板の重なりとスピーカーの箱
    sw = rbox(bx0, by0, -12.6, bx1, by1, Z_BF + 1.45, 1.905)                      # 基板と XIAO と外側の面の部品（最も高い C6 まで）
    for sx in (-1, 1):
        uni(sw, bxy(sx * (BW / 2 + 0.15), 1.3, 0.15, 1.5, -12.6, Z_BF))
    uni(sw, tbox(XCR - 4.47, by1, -12.6, XCR + 4.47, by1 + 1.53, Z_XB))            # XIAO の USB-C のはみ出し
    uni(sw, bxy(0.0, -BL / 2 + 3.675, 5.66, 3.675, -12.6, Z_BF + 3.25))            # J1
    sw2 = tcyl((scx, scy, -12.6), (scx, scy, -8.8), SPK_OUT)
    for nm_, b_ in (('stack', sw), ('spk_box', sw2)):
        t_ = tbm.copy(nR_final)
        inter(t_, b_)
        try:
            info['sweep_' + nm_ + '_mm3'] = round(vol(t_), 3)
        except Exception:
            info['sweep_' + nm_ + '_mm3'] = 0.0
    # 数値
    info['stack_worst_mm'] = round(-1.2 - (Z_XB - 3.21), 2)
    info['gap_usbc_to_lid_worst'] = round((Z_XB - 3.21) + 10.8, 2)
    info['gap_shield_to_lid_worst'] = round((Z_XB - 2.0) + 10.8, 2)
    info['gap_usb_overhang_to_antenna'] = round(ay0 - (by1 + 1.53), 2)
    ic = ICS.get(m['id'], {}) if ICS else {}
    sg_ = -1.0 if m['rot'] else 1.0
    if ic.get('mic'):
        mx, my = sg_ * ic['mic'][0], sg_ * ic['mic'][1]
        info['spk_to_intercom_mic_mm'] = round(math.hypot(scx - mx, scy - my), 1)
    if ic.get('grille'):
        gx_, gy_ = sg_ * ic['grille'][0], sg_ * ic['grille'][1]
        info['mic_to_intercom_grille_mm'] = round(math.hypot(mcx - gx_, mcy - gy_), 1)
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


INTENDED = (('wire_bundle', 'lead'), ('lead', 'wire_bundle'), ('pwr_wire', 'power_cable'), ('power_cable', 'pwr_wire'),
            ('pwr_wire', 'pad_solder'), ('pad_solder', 'pwr_wire'), ('sw_', 'pad_solder'), ('pad_solder', 'sw_'), ('spk_lead', 'pad_solder'), ('pad_solder', 'spk_lead'),
            ('sw_', 'wire_bundle'), ('wire_bundle', 'sw_'), ('sw_', 'sw_'), ('spk_lead', 'speaker'), ('speaker', 'spk_lead'),
            ('ufl_cable', 'ufl_plug'), ('ufl_plug', 'ufl_cable'), ('ufl_cable', 'antenna_fpc'), ('antenna_fpc', 'ufl_cable'),
            ('bff_', 'bff_'), ('xiao_', 'xiao_'), ('xiao_solder', 'bff_board'), ('bff_board', 'xiao_solder'), ('pad_solder', 'bff_board'), ('bff_board', 'pad_solder'),
            ('ufl_plug', 'xiao_pcb'), ('xiao_pcb', 'ufl_plug'))


def build36(ids, ncol=4, dx=300.0, dy=290.0, docn='MONBAN_full_v36', check=True):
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
        occ, info = make_model36(des, root, m, (n % ncol) * dx, -(n // ncol) * dy)
        info.update(id=mid)
        if check:
            res = interf(occ.component, des)
            info['interference'] = [r for r in res if not any(r[0].startswith(a) and r[1].startswith(b) for a, b in INTENDED)]
        out.append(info)
    return out, list(FAIL), doc
