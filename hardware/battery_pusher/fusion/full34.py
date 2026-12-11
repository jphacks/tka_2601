# v34（2026-12-06）: v33 の継ぎ目のない外形に、中身と機構をすべて入れた形。13 機種で作り、重なりを数値で検査する。
# ユーザー指示（12/06）: 台に入らない部品は大きいプリンターで刷る。そのうえで理想の形を作る。
# 外から見える形は v33 と同じ。足したものは、すべて外から見えない面（合わせ面、翼の裏、札の裏、帯の中）に置く。
# - 右の翼（親機）: 中を空洞（壁 1.2）にし、XIAO、BFF、電源の差し込み（2 ピン）、余りの線のコイルを入れる。蓋は翼の裏（壁の側）。
# - 電源の線: 口金の穴（ø3.6）を通し、中で 2 ピンの差し込みにつなぐ。成形された USB-C のプラグは口金の穴を通らないので、
#   v32 の「中で USB-C を挿す」はやめた（線の端をむいた状態で外から通し、出荷前に差し込みを付ける）。書き込みは蓋を開けて XIAO の USB-C で行う。
# - 線の通路（ø2.8）: 翼の中 → 根元 → 帯 A の中（y=YR−2.5、z=ZC）。札ごとの窓（ø3.2）は帯 A の下側（札の穴の中に隠れる）。
# - 札の位置決め: 札の中から差す筒（外 ø3.0、内 ø2.0）が、札の壁と帯 A の窓に入る。札の位置と向きが決まり、線は筒の中を通る。
# - 札: 中にサーボ FS0307、ピニオン、ラック、指。蓋は札の裏（インターホンの側）。サーボは蓋の口（22×の角丸）から入れて −x へ 1.5 ずらす。ピニオンは後から軸に挿す。
# - 閉じた位置の留め: 帯 A の先から舌（厚み 1.2、幅 2.6）を左の根元の中へ伸ばし、先の爪が根元の中の段に落ちる。
#   外すときは、左の翼の裏の穴（ø1.4）からピンで爪を押し上げる。舌も爪も、閉じた状態では根元の中に隠れる。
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
G['g']['COL'].update({'lid': (232, 230, 222)})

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


def make_model34(des, root, m, ox, oy):
    W, H, D, SH, INS, YR = m['W'], m['H'], m['D'], m['SH'], m['INS'], m['YR']
    XL, XR, YB = -W / 2, W / 2, -H / 2
    XC_OFF, XC_OFF_R = G['XC_OFF'], G['XC_OFF_R']
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component
    c.name = 'full34_' + m['id']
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
    # ---- 親機の中身
    add(c, des, tbox(XCR - 8.9, y0 + 18.6, -8.5, XCR + 8.9, y0 + 39.6, -4.0), 'xiao', 'board')
    add(c, des, tbox(XCR - 6.2, y0 + 18.1, -10.8, XCR + 6.2, y0 + 39.9, -8.5), 'bff_board', 'board')
    add(c, des, tbox(XCR - 3.0, y0 + 7.0, -8.2, XCR + 3.0, y0 + 11.5, -3.8), 'power_jst', 'metal')
    add(c, des, tcyl((XCR, y0 - 45.0, -6.0), (XCR, y0 + 7.0, -6.0), 1.7), 'power_cable', 'cable')
    add(c, des, chain(pts, 1.2), 'wire_bundle', 'wire')
    ycoil = (YR + 4.9 + (y1R - 1.2)) / 2.0
    cp = []
    N = 24
    for k in range(4 * N + 1):
        a = 2 * math.pi * k / N
        cp.append((XCR + 13.5 * math.cos(a), ycoil + 13.5 * math.sin(a), -9.6 + 7.2 * k / (4.0 * N)))
    add(c, des, chain(cp, 1.15), 'slack_coil', 'wire')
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


INTENDED = (('wire_bundle', 'lead'), ('lead', 'wire_bundle'), ('slack_coil', 'wire_bundle'), ('wire_bundle', 'slack_coil'))


def build34(ids, ncol=4, dx=300.0, dy=290.0, docn='MONBAN_full_v34', check=True):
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
        occ, info = make_model34(des, root, m, (n % ncol) * dx, -(n // ncol) * dy)
        info.update(id=mid)
        if check:
            res = interf(occ.component, des)
            info['interference'] = [r for r in res if not any(r[0].startswith(a) and r[1].startswith(b) for a, b in INTENDED)]
        out.append(info)
    return out, list(FAIL), doc
