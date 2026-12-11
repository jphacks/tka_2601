# v38（2026-12-06）: 札へはサーボごとに 3 本（GND、+5V、信号。AWG26）を通す。札の中でサーボの線と圧着スリーブでつなぐ（12/06 ユーザー決定）。
# - 基板に J4（GND、+5V）を足した。溝（u 11.3〜13.8）をはさんで J2・J3 の向かいにあり、線は −u の向きから差す。C10 は 1206 になった。
# - 通路: 6 本の束（ø0.98 × 6 → ø2.94）が通るよう、半径 1.4 → 1.75。札の窓 r1.6 → 1.85、筒は外 ø3.5・内 ø2.5（3 本の束 ø2.12）。
# - 札の中: 帯の側の空き（サーボの上、奥行き 6.8）に、熱収縮チューブをかぶせた圧着スリーブ 3 個（ø3.0 × 16、仮の寸法）を x 向きに並べる。
# - 翼の中: 束は ø3.0。端子の箱（高さ 2.5）の上 z −3.6 を通し、溝で 2 列（u 11.9 と 13.2）に分けて下ろす。
# v37（2026-12-06）: 基板を、ESP32-S3-WROOM-1 をじかに載せた JLC の組み立て済み基板（hardware/esp32_board、Issue #97）に替えた。はんだ付けをなくす。
# - 電源と書き込み: 翼の下の面に USB-C の口（市販のケーブルを挿す）。口金（boot33）と電源の線の穴はやめた。
# - 基板: 1.0 厚、部品は前（+z）。前の面 −7.68。蓋の口から SLIDE だけ上にずらして入れ、下へ滑らせて殻を口に入れる。
#   前は天井の柱 4 本が缶の上 0.15、後ろは蓋のリブが 0.1、上の端は蓋の止めが受ける。
# - 線: 札へ 4 本（GND、+5V、サーボ 1、サーボ 2。AWG26）を J2・J3（AVX 9296 2P、剥いて差す）へ。スピーカーの 2 本は J5 へ。
# - マイク: LMD3526 の音の穴（u 8.5、v 7.27）の真上に前面の穴と筒。アンテナは WROOM の基板の先（u 25.5〜31.5）。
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
YW = 2.65         # 線の通路の、帯の軸からの y（A の側、−y）。v38: 2.5 → 2.65（太くした通路と合わせ目の間に壁 0.8 を残す。外側の壁は 1.1）
RCH = 1.75        # 通路の半径（AWG26 6 本の束 ø2.94 + すき間）。v37 は 1.4
WALL_CHK = RCH + 0.8    # 通路のまわりに残したい壁（半径。通路 + 壁 0.8）
WIN = 1.85        # 札の窓の半径（筒の外 1.75 + 0.1）。v37 は 1.6
SPL_R, SPL_L = 1.5, 16.0   # 圧着スリーブ＋熱収縮（仮の寸法。実物で測る）
# 留め（左の根元）。x は左の側面線 XL からの距離（+ が内側）
TG_Y = (-3.6, -1.0)        # 舌の y（YR から）
TG_Z = (4.0, 5.2)          # 舌の z
TG_X0, TG_ROOT = -5.4, 9.2  # 舌の先と、舌が A につながる位置
BARB_X = (-5.4, -3.4)      # 爪（+x 側の面が掛かり）
PIN_X = -4.5
# 親機の中（u = x − XR、v = y − y0）。v37: ESP32-S3 をじかに載せた基板（hardware/esp32_board、gen/export3d.py が書く wing_3d.json）
W3D = json.load(open(F33.rsplit('/battery_pusher/', 1)[0] + '/esp32_board/eagle/wing_3d.json'))
B_UL, B_UR, B_VB, B_VM, B_VT = 4.0, 25.5, 1.25, 2.5, 45.5   # 基板の外形（wing.py の U_L, U_R, V_B, V_M, V_T）
B_TAB = (11.2, 24.2)        # USB-C の下の舌の u
Z_PF = -7.68                # 基板の前の面（部品の面）。USB-C の中心がその 1.68 上の −6.0 で、翼の下の平らな面（−9.5〜−2.5）の真ん中
Z_PB = Z_PF - 1.0           # 基板の裏
Z_MOD = Z_PF + 3.1          # WROOM の缶の上（−4.58）
USB_U, USB_Z = 17.7, Z_PF + 1.68
MIC = tuple(W3D['mic_port'])  # MK1 の音の穴（u, v）
MIC_BOSS_Z = -6.0           # マイクの筒の下の端（MK1 の上面 −6.53 まで PU の輪）
POSTS = ((9.0, 16.0), (9.0, 29.5), (22.0, 16.0), (22.0, 29.5))   # 天井から缶へ下りる柱
RIB_V = (8.0, 20.0, 31.0, 41.0)   # 蓋のリブ（基板の裏を 0.1 の間で受ける）
SLIDE = 2.6                 # 入れるとき基板を上にずらす量（USB-C の殻の角が蓋の口の角 r7.8 を通る）
J5_ENTRY_U = (15.3, 18.3)   # J5（スピーカー）の線の穴の u（上の端から差す）
SPK_U, SPK_V = 15.2, 59.3   # スピーカーの中心（v36 と同じ）
SPK_IN, SPK_OUT = 10.15, 10.95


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


def make_model38(des, root, m, ox, oy):
    W, H, D, SH, INS, YR = m['W'], m['H'], m['D'], m['SH'], m['INS'], m['YR']
    XL, XR, YB = -W / 2, W / 2, -H / 2
    XC_OFF, XC_OFF_R = G['XC_OFF'], G['XC_OFF_R']
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component
    c.name = 'full37_' + m['id']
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
        sub(nR, tcyl((wx, YR - YW, ZC), (wx, YR - 6.2, ZC), WIN))
    # ---- v37: ESP32-S3 をじかに載せた基板（hardware/esp32_board の wing_3d.json）。翼の座標 u = x − XR、v = y − y0
    def U(u):
        return XR + u

    def V(v):
        return y0 + v
    # USB-C の口（翼の下の面。殻 8.94×3.26 に片側 0.13。殻の口は外の面から 0.2 奥）。v 2.0 まで抜いて空洞の角 r9 とつなぐ
    sub(nR, tbox(U(USB_U - 4.6), V(-0.5), USB_Z - 1.75, U(USB_U + 4.6), V(2.0), USB_Z + 1.75))
    # 基板の前の止め: 天井から下りる柱 4 本。WROOM の缶の上 0.15 で止まる
    for pu, pv in POSTS:
        uni(nR, tcyl((U(pu), V(pv), Z_MOD + 0.15), (U(pu), V(pv), -1.1), 1.0))
    # マイクの筒（前の壁から下ろす。外 ø2.6、穴 ø1.4）と前面の穴 ø1.0（MK1 の音の穴の真上）
    mcx, mcy = U(MIC[0]), V(MIC[1])
    uni(nR, tcyl((mcx, mcy, MIC_BOSS_Z), (mcx, mcy, -1.1), 1.3))
    sub(nR, tcyl((mcx, mcy, MIC_BOSS_Z - 0.1), (mcx, mcy, -1.0), 0.7))
    sub(nR, tcyl((mcx, mcy, -1.4), (mcx, mcy, 0.2), 0.5))
    # スピーカーの穴（前面、ø1.0 を 2.2 の六角の並び、半径 6.8 の内側）
    scx, scy = U(SPK_U), V(SPK_V)
    nh = 0
    for j in range(-4, 5):
        for i in range(-4, 5):
            hx = scx + 2.2 * i + (1.1 if j % 2 else 0.0)
            hy = scy + 1.905 * j
            if math.hypot(hx - scx, hy - scy) <= 6.8:
                sub(nR, tcyl((hx, hy, -1.4), (hx, hy, 0.2), 0.5))
                nh += 1
    info['spk_holes'] = nh
    # 蓋（翼の裏、平らな所の内側だけ）。裏から基板を押すリブと、基板の上の端の止め（USB を挿す力を受ける）
    lidR = inter(tbm.copy(nR), rbox(xa + 2.5, y0 + 2.5, -12.5, xb - 2.5, y1R - 2.5, -10.8, 7.7))
    sub(nR, rbox(xa + 2.4, y0 + 2.4, -12.5, xb - 2.4, y1R - 2.4, -10.8, 7.8))
    for v_ in RIB_V:
        uni(lidR, tbox(U(5.5), V(v_), -10.85, U(24.0), V(v_ + 1.0), Z_PB - 0.1))
    uni(lidR, tbox(U(4.5), V(B_VT + 0.1), -10.85, U(25.0), V(B_VT + 1.1), -7.2))
    nR_final = tbm.copy(nR)
    bR = replace(c, des, bR, nR, 'right_wing_rootA_bandA', 'part')
    lid_keep = tbm.copy(lidR)
    add(c, des, lidR, 'right_wing_lid', 'lid')
    # 通路の壁の検査: 通路を r2.2 に太らせたものが、部品の外（空洞と窓を除く）へ出る体積
    chk = chain(pts, WALL_CHK)
    sub(chk, solid_ref)
    sub(chk, cav)
    for wx in wxs:
        sub(chk, tcyl((wx, YR - YW, ZC), (wx, YR - 8.0, ZC), WALL_CHK + 1.0))
    try:
        info['channel_wall_out_mm3'] = round(vol(chk), 2)
        info['channel_wall_out_where'] = [tuple(round(v * 10 - o, 1) for v, o in zip((l.boundingBox.minPoint.x, l.boundingBox.maxPoint.x, l.boundingBox.minPoint.y, l.boundingBox.maxPoint.y, l.boundingBox.minPoint.z, l.boundingBox.maxPoint.z), (XR, XR, y0, y0, 0, 0))) for l in chk.lumps if l.volume > 0.0005]
    except Exception:
        info['channel_wall_out_mm3'] = 0.0
    # ---- 左の根元: 留めの部屋、爪の段、外すピンの穴
    nL = tbm.copy(bL)
    sub(nL, tbox(XL - 5.6, YR - 4.0, 3.8, xsL + 0.01, YR - 0.6, 6.4))
    sub(nL, tbox(XL - 5.6, YR - 4.0, 2.8, XL - 3.3, YR - 0.6, 3.81))
    sub(nL, tcyl((XL + PIN_X, YR - 2.3, -12.5), (XL + PIN_X, YR - 2.3, 3.0), 0.7))
    bL = replace(c, des, bL, nL, 'left_wing_rootB_bandB', 'part')

    # ---- 基板と部品（部品の面が前 +z）
    def board_shape(dv, z0, z1):
        b = rbox(U(B_UL), V(B_VM + dv), z0, U(B_UR), V(B_VT + dv), z1, 1.0)
        cc = tbox(U(B_UL) - 0.1, V(B_VM + dv) - 0.1, z0 - 0.1, U(B_UL + 5.0), V(B_VM + 5.0 + dv), z1 + 0.1)
        sub(cc, tcyl((U(B_UL + 5.0), V(B_VM + 5.0 + dv), z0 - 0.2), (U(B_UL + 5.0), V(B_VM + 5.0 + dv), z1 + 0.2), 5.0))
        sub(b, cc)                                                                  # 内側の下の角 r5（空洞の角 r9 を避ける）
        uni(b, rbox(U(B_TAB[0]), V(B_VB + dv), z0, U(B_TAB[1]), V(B_VM + 0.5 + dv), z1, 0.5))   # USB-C の下の舌
        return b
    add(c, des, board_shape(0.0, Z_PB, Z_PF), 'brd_pcb', 'pcb')
    PB = {p['name']: p for p in W3D['parts']}

    def pbox(p, dv=0.0, z0=None, ext=0.0):
        return tbox(U(p['u0']), V(p['v0'] + dv), Z_PF if z0 is None else z0, U(p['u1']), V(p['v1'] + dv + ext), Z_PF + p['h'])
    add(c, des, pbox(PB['U1']), 'brd_module', 'metal')
    add(c, des, pbox(PB['J1']), 'brd_usbc', 'metal')
    for t in ('J2', 'J3', 'J4', 'J5'):
        add(c, des, pbox(PB[t]), 'term_' + t, 'keygrey')
    small = None
    for n, p in PB.items():
        if n in ('U1', 'J1', 'J2', 'J3', 'J4', 'J5'):
            continue
        b = pbox(p)
        small = b if small is None else uni(small, b)
    add(c, des, small, 'brd_parts', 'servo')
    # マイクの筒の先の PU の輪（MK1 の上面 Z_PF + 1.15 まで）
    rg = tcyl((mcx, mcy, MIC_BOSS_Z), (mcx, mcy, Z_PF + 1.15), 1.2)
    sub(rg, tcyl((mcx, mcy, MIC_BOSS_Z + 0.1), (mcx, mcy, Z_PF + 1.0), 0.55))
    add(c, des, rg, 'mic_foam', 'padtpu')
    # 札へ行く線（AWG26 ø0.98 ×4、束 ø2.37）: 天井の通路から J2・J3 の間の溝（u 11.3〜13.8）へ下り、1 本ずつ端子へ（剥いて差す）
    ZE = Z_PF + 1.25                                                               # 9296 の線の穴の中心
    # v38: 6 本（サーボごとに GND、+5V、信号）。束 ø3.0 は端子の箱の上（z −3.6）を通り、溝で 2 列に分かれて下りる
    bp = [(U(12.55), V(38.0), -3.6), (U(12.55), V(34.6), -3.4), (U(14.0), YR - YW, -2.9)] + [p for p in pts if p[0] < U(13.9)]
    add(c, des, chain(bp, 1.5), 'wire_bundle', 'wire')
    for nm, ve, ud, ue in (('GND1', 34.1, 11.9, 7.3), ('5V1', 37.1, 11.9, 7.3), ('S1', 40.5, 11.9, 7.3), ('S2', 43.5, 11.9, 7.3),
                           ('GND2', 36.65, 13.2, 17.8), ('5V2', 33.65, 13.2, 17.8)):
        add(c, des, chain([(U(12.55), V(36.0), -3.6), (U(ud), V(ve), -4.6), (U(ud), V(ve), ZE), (U(ue), V(ve), ZE)], 0.49), 'w_' + nm, 'wire')
    # スピーカー（GB 20-A: ø20、厚さは実測 4.0。枠 3.0 + 裏の磁石 ø10.7×1.0、端子は 6 時の縁）
    sp = tcyl((scx, scy, -1.6), (scx, scy, -4.6), 10.0)
    uni(sp, tcyl((scx, scy, -4.6), (scx, scy, -5.6), 5.35))
    uni(sp, tbox(scx - 2.5, scy - 9.6, -5.4, scx + 2.5, scy - 7.0, -4.6))
    add(c, des, sp, 'speaker', 'spk')
    gk = tcyl((scx, scy, -1.2), (scx, scy, -1.6), 10.0)
    sub(gk, tcyl((scx, scy, -1.1), (scx, scy, -1.7), 8.0))
    add(c, des, gk, 'spk_foam', 'padtpu')
    bx = tcyl((scx, scy, -1.2), (scx, scy, -8.8), SPK_OUT)
    sub(bx, tcyl((scx, scy, -1.1), (scx, scy, -8.0), SPK_IN))
    sub(bx, tcyl((scx, scy - 9.5, -5.0), (scx, scy - 11.5, -5.0), 1.2))             # 線の穴（6 時の壁、2 本）
    spk_box_keep = tbm.copy(bx)
    add(c, des, bx, 'spk_box', 'lid')
    for k, ue in enumerate(J5_ENTRY_U):                                             # スピーカーの線 2 本を J5 へ（上から差す）
        su = scx - 0.5 + 1.0 * k
        add(c, des, chain([(su, scy - 8.3, -5.0), (su, V(48.0), -5.0), (U(ue), V(46.8), ZE), (U(ue), V(B_VT - 4.0), ZE)], 0.49), 'spk_lead%d' % k, 'wire')
    # 入れる道: 基板を SLIDE だけ上にずらして蓋の口から入れ、下へ滑らせて USB-C の殻を口に入れる
    sw_in = board_shape(SLIDE, -12.6, Z_PF)
    sw_sl = board_shape(0.0, Z_PB, Z_PF)
    for k in range(1, 5):
        uni(sw_sl, board_shape(SLIDE * k / 4.0, Z_PB, Z_PF))
    for p in PB.values():
        uni(sw_in, pbox(p, dv=SLIDE, z0=-12.6))
        uni(sw_sl, pbox(p, ext=SLIDE))
    sw2 = tcyl((scx, scy, -12.6), (scx, scy, -8.8), SPK_OUT)
    for nm_, b_, tgt in (('insert', sw_in, nR_final), ('slide', sw_sl, nR_final), ('insert_vs_spkbox', sw_in, spk_box_keep),
                         ('spk_box', sw2, nR_final), ('lid_vs_board', board_shape(0.0, Z_PB, Z_PF), lid_keep)):
        t_ = tbm.copy(tgt)
        inter(t_, tbm.copy(b_))
        try:
            info['sweep_' + nm_ + '_mm3'] = round(vol(t_), 3)
        except Exception:
            info['sweep_' + nm_ + '_mm3'] = 0.0
    # 検査の確かめ: 削る前の翼と入れる道は必ず重なる（0 なら計算が失敗している）
    t_ = tbm.copy(solid_ref)
    inter(t_, tbm.copy(sw_in))
    info['sanity_sweep_vs_solid_mm3'] = round(vol(t_), 1)
    # 数値
    info['gap_board_back_to_lid'] = round(Z_PB + 10.8, 2)
    info['gap_module_to_ceiling'] = round(-1.2 - Z_MOD, 2)
    info['usb_center_z'] = round(USB_Z, 2)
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
        sub(nb, tcyl((wx, YR - 5.0, ZC), (wx, YR - 9.6, ZC), WIN))      # 札の角の丸みで天井が下がる所まで抜く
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
        gr = tcyl((wx, YR - 9.2, ZC), (wx, YR - 4.3, ZC), 1.75)                 # 先は通路の束（YR − YW − 1.5）の手前で止める
        uni(gr, inter(tbox(wx - 2.75, YR - 9.2, ZC - 1.25, wx + 2.75, YR - 6.9, ZC + 1.25), tbm.copy(cav_keep)))   # 鍔は札の天井の形に沿わせる
        sub(gr, tcyl((wx, YR - 9.6, ZC), (wx, YR - 4.0, ZC), 1.25))
        add(c, des, gr, 'locator%d' % i, 'lid')
        lead = chain([(wx, YR - YW, ZC), (wx, YR - 9.8, ZC)], 1.08)                # 3 本の束（AWG26 ø0.98）
        add(c, des, lead, 'lead%d' % i, 'wire')
        # v38: 圧着スリーブ 3 個（サーボの上の空き、x 向き）。翼からの線は −x の端、サーボの線は +x の端から入る
        ys = YR - 11.0
        sx0 = px - 7.0
        for k, zk in enumerate((5.2, 8.6, 12.0)):
            add(c, des, tcyl((sx0, ys, zk), (sx0 + SPL_L, ys, zk), SPL_R), 'splice%d_%d' % (i, k), 'keygrey')
            add(c, des, chain([(wx, YR - 9.8, ZC), (wx + 0.8, ys, zk), (sx0 + 2.0, ys, zk)], 0.49), 'fw_%d_%d' % (i, k), 'wire')
            add(c, des, chain([(sx0 + SPL_L - 2.0, ys, zk), (px + 10.5, ys - 1.0, zk), (px + 10.5, YR - 12.6, 8.9), (px + 3.0, YR - 13.6, 8.9), (px + 3.0, YR - 14.8, 8.9)], 0.35), 'sl_%d_%d' % (i, k), 'wire')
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


INTENDED = (('wire_bundle', 'lead'), ('lead', 'wire_bundle'), ('w_', 'wire_bundle'), ('wire_bundle', 'w_'), ('w_', 'w_'),
            ('w_', 'term_'), ('term_', 'w_'), ('spk_lead', 'speaker'), ('speaker', 'spk_lead'), ('spk_lead', 'term_'), ('term_', 'spk_lead'),
            ('spk_lead', 'spk_lead'), ('spk_lead', 'spk_box'), ('spk_box', 'spk_lead'), ('brd_', 'brd_'), ('term_', 'brd_'), ('brd_', 'term_'),
            ('mic_foam', 'brd_'), ('brd_', 'mic_foam'),
            ('splice', 'fw_'), ('fw_', 'splice'), ('splice', 'sl_'), ('sl_', 'splice'), ('sl_', 'servo'), ('servo', 'sl_'), ('fw_', 'lead'), ('lead', 'fw_'),
            ('fw_', 'fw_'), ('sl_', 'sl_'))


def build38(ids, ncol=4, dx=300.0, dy=290.0, docn='MONBAN_full_v38', check=True):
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
        occ, info = make_model38(des, root, m, (n % ncol) * dx, -(n // ncol) * dy)
        info.update(id=mid)
        if check:
            res = interf(occ.component, des)
            info['interference'] = [r for r in res if not any(r[0].startswith(a) and r[1].startswith(b) for a, b in INTENDED)]
        out.append(info)
    return out, list(FAIL), doc
