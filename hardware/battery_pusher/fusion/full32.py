# 作り直し v31（2026-11-23）: 帯は 1 本の円柱（ø10、左右 2 つの半円柱が、レールで噛み合う）。翼はインターホンの側面へ直づけ（TPU の面）。
# 札・翼の中に、実部品（サーボ FS0307、ピニオン、ラック、XIAO、追加基板 BFF、USB-C プラグ、線）を入れ、重なりを数値で検査する。VL-MWD505。
# 座標: インターホンの中心 x=0、前面 z=0、壁は z=-27、y 上。単位 mm。帯の軸は y=YR、z=ZC。
import math
import adsk.core, adsk.fusion

SD = '/Users/atsushi/Desktop/projects/hackathon/JPHacks2026/tka_2601/.claude/worktrees/fusion-smooth-design-f57363/hardware/battery_pusher/fusion/stand.py'
g = {'__name__': 'stand_lib'}
exec(compile(open(SD).read(), SD, 'exec'), g)
tbox, tcyl, sph, uni, sub, rbox, add, app, tbm, cm, P = (g[n] for n in ('tbox', 'tcyl', 'sph', 'uni', 'sub', 'rbox', 'add', 'app', 'tbm', 'cm', 'P'))
g['COL'].update({'wing': (238, 238, 234), 'colA': (246, 246, 242), 'colB': (226, 230, 236), 'body': (66, 70, 78), 'keygrey': (92, 98, 108),
                 'padtpu': (40, 42, 46), 'cable': (50, 54, 62), 'pusher': (252, 252, 250), 'screen': (24, 26, 30),
                 'servo': (60, 110, 190), 'metal': (190, 190, 196), 'board': (30, 120, 70), 'wire': (230, 160, 40), 'rackc': (240, 190, 60)})
INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType


def inter(a, b):
    tbm.booleanOperation(a, b, INTER)
    return a


def vol(b):
    return b.volume * 1000.0


W, H, D, SH, INS = 165.0, 192.0, 27.0, 17.0, 5.0
XL, XR, YB = -W / 2, W / 2, -H / 2
YR, ZC, R, SG = -46.0, 6.1, 5.5, 0.1                 # 帯の軸、半径、左右の半円柱のすき間（片側）
L = 150.0                                             # A の長さ（右の翼の側面線から）
LEFT_HALF = True                                      # 左の根元を半円柱にして、A を翼の上まで通す
LB = 150.0                                            # B の長さ（左の翼の側面線から）
P_T = 0.75 * math.pi                                  # ラチェットのピッチ
KEYS = ((-44.0, -78.0), (44.0, -78.0))
WING_Y = (-81.0, -7.8)                                # 右の翼は、余りのケーブルのコイルのために +y 側へ 3.8 延ばした
LINER = 1.2                                           # 翼とインターホンの側面の間の TPU の面
WING_W = 24.0                                         # 左の翼
WING_WR = 33.0                                        # 右の翼（親機側）。余りのケーブルを巻く
XC_OFF = LINER + WING_W / 2                           # 左の翼の中心（側面から）
XC_OFF_R = LINER + WING_WR / 2                        # 右の翼の中心


def rbox_x(x0, x1, y0, y1, z0, z1, r):
    """x 方向に薄い、y-z 面が角丸の板。"""
    b = uni(tbox(x0, y0 + r, z0, x1, y1 - r, z1), tbox(x0, y0, z0 + r, x1, y1, z1 - r))
    for cy in (y0 + r, y1 - r):
        for cz in (z0 + r, z1 - r):
            uni(b, tcyl((x0, cy, cz), (x1, cy, cz), r))
    return b


def rround(x0, y0, z0, x1, y1, z1, r, rcorner=0.0):
    des = adsk.fusion.Design.cast(app.activeProduct)
    occ = des.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component
    base = rbox(x0, y0, z0, x1, y1, z1, rcorner) if rcorner > 0 else tbox(x0, y0, z0, x1, y1, z1)
    body = c.bRepBodies.add(base)
    col = adsk.core.ObjectCollection.create()
    for e in body.edges:
        col.add(e)
    fi = c.features.filletFeatures.createInput()
    fi.edgeSetInputs.addConstantRadiusEdgeSet(col, adsk.core.ValueInput.createByReal(cm(r)), True)
    c.features.filletFeatures.add(fi)
    out = tbm.copy(c.bRepBodies.item(0))
    occ.deleteMe()
    return out


def _plane(c, x):
    pi = c.constructionPlanes.createInput()
    pi.setByOffset(c.yZConstructionPlane, adsk.core.ValueInput.createByReal(x / 10.0))
    return c.constructionPlanes.add(pi)


def horn(xc, d, k=1.0):
    """翼の面に薄く寝た楕円から、順にふくらんで立ち上がり、ø10 の円になる 1 本のロフト（鞍の根元）。d=+1 は +x へ、-1 は -x へ。"""
    des = adsk.fusion.Design.cast(app.activeProduct)
    c = des.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create()).component
    raw0 = [(-8.3, 2.0, -0.3, -0.9), (-7.0, 4.7, -0.1, -1.0), (-5.0, 7.0, 0.05, -1.0), (-3.0, 8.3, 0.4, -1.0), (-1.0, 9.0, 1.3, -1.0),
            (1.0, 9.0, 2.7, -1.0), (3.2, 8.3, 5.0, -0.9), (6.9, 7.0, 8.4, -0.3), (12.8, 5.8, 11.1, 0.2)]      # 鞍は 18 mm で円になる（以前は 24）
    raw = raw0
    lo = c.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    for s_, ay, t_, b_ in raw:
        s_ = s_ * k
        zc_, az = (t_ + b_) / 2.0, (t_ - b_) / 2.0
        x = xc + d * s_
        sk = c.sketches.add(_plane(c, x))
        ctr = sk.modelToSketchSpace(P(x, YR, zc_))
        if ay >= az:
            maj, mnr = sk.modelToSketchSpace(P(x, YR + ay, zc_)), sk.modelToSketchSpace(P(x, YR, zc_ + az))
        else:
            maj, mnr = sk.modelToSketchSpace(P(x, YR, zc_ + az)), sk.modelToSketchSpace(P(x, YR + ay, zc_))
        sk.sketchCurves.sketchEllipses.add(ctr, maj, mnr)
        lo.loftSections.add(sk.profiles.item(0))
    x2 = xc + d * 18.0 * k
    s2 = c.sketches.add(_plane(c, x2))
    s2.sketchCurves.sketchCircles.addByCenterRadius(s2.modelToSketchSpace(P(x2, YR, ZC)), cm(R))
    lo.loftSections.add(s2.profiles.item(0))
    out = tbm.copy(c.features.loftFeatures.add(lo).bodies.item(0))
    des.rootComponent.occurrences.item(des.rootComponent.occurrences.count - 1).deleteMe()
    return out, x2


def rib_key(x0, x1, w, hout, ang=45.0):
    """帯 A の回り止めの尾根（札の穴の溝と噛み合う）。帯の前の斜め下（A 側、前から ang 度）に、長手方向に通す。"""
    b = tbox(x0, YR - w / 2, ZC + R - 0.8, x1, YR + w / 2, ZC + R + hout)
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(ang), adsk.core.Vector3D.create(1, 0, 0), P(0, YR, ZC))
    tbm.transform(b, m)
    return b


def tunnel(kx):
    """札の、帯が通る円の穴（円柱＋両口の円すい。口は外へ向けて広げ、縁を立てない）。"""
    t = tcyl((kx - 10.5, YR, ZC), (kx + 10.5, YR, ZC), 6.0)
    for sgn in (-1, 1):
        cone = tbm.createCylinderOrCone(P(kx + sgn * 10.5, YR, ZC), cm(6.0), P(kx + sgn * 14.6, YR, ZC), cm(7.1))
        uni(t, cone)
    uni(t, rib_key(kx - 14.6, kx + 14.6, 3.4, 2.0))                                 # 回り止めの溝
    return t


def tail(xc, y0, zc=-6.0):
    des = adsk.fusion.Design.cast(app.activeProduct)
    c = des.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create()).component
    lo = c.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    for dy, ax, az in ((0.0, 4.5, 3.8), (-6.0, 2.6, 2.4), (-14.0, 1.7, 1.7), (-45.0, 1.7, 1.7)):
        y = y0 + dy
        pi = c.constructionPlanes.createInput()
        pi.setByOffset(c.xZConstructionPlane, adsk.core.ValueInput.createByReal(y / 10.0))
        sk = c.sketches.add(c.constructionPlanes.add(pi))
        ctr = sk.modelToSketchSpace(P(xc, y, zc))
        if ax >= az:
            maj, mnr = sk.modelToSketchSpace(P(xc + ax, y, zc)), sk.modelToSketchSpace(P(xc, y, zc + az))
        else:
            maj, mnr = sk.modelToSketchSpace(P(xc, y, zc + az)), sk.modelToSketchSpace(P(xc + ax, y, zc))
        sk.sketchCurves.sketchEllipses.add(ctr, maj, mnr)
        lo.loftSections.add(sk.profiles.item(0))
    out = tbm.copy(c.features.loftFeatures.add(lo).bodies.item(0))
    des.rootComponent.occurrences.item(des.rootComponent.occurrences.count - 1).deleteMe()
    return out


def chain(pts, r):
    b = None
    for p, q in zip(pts, pts[1:]):
        s = tcyl(p, q, r)
        b = s if b is None else uni(b, s)
        uni(b, sph(q, r))
    uni(b, sph(pts[0], r))
    return b


def wire_pts(xc):
    """右の翼の基板の上 → 首 → 帯の中の通路（y=YR-2.5, z=ZC）。smoothstep の S 字。"""
    U0, U1, Z0 = -9.0, 16.0, -2.8
    pts = []
    for i in range(0, 31):
        u = U0 + (U1 - U0) * i / 30.0
        t = (u - U0) / (U1 - U0)
        pts.append((xc - u, YR - 2.5, Z0 + (ZC - Z0) * t * t * (3 - 2 * t)))
    return pts


XCR = XR + XC_OFF_R
XCL = XL - XC_OFF
WX = 9.0                                              # 札の窓（線が出る位置）の、札の中心からのずれ（-x 側）
PEB = dict(y0=-86.0, y1=-38.5, z0=2.1, z1=15.9)       # 札の外形


def pusher_parts(kx):
    """札の中身（札の中心 kx）。サーボ、ピニオン、ラック、指。戻り値は {name: (body, color)}。"""
    fy = -74.3                                         # 指の y（ラックの面をピニオンの歯先円に接する位置に置く。歯は未モデル）
    ax_y = fy + 6.97                                   # ピニオン軸の y
    zax = 8.9
    parts = {}
    parts['servo'] = (tbox(kx - 12.5, ax_y - 10.0, zax - 4.5, kx + 4.8, ax_y + 10.0, zax + 4.5), 'servo')
    pin = tcyl((kx + 4.8, ax_y, zax), (kx + 8.4, ax_y, zax), 3.9)
    uni(pin, tcyl((kx + 8.7, ax_y, zax), (kx + 11.7, ax_y, zax), 5.3))
    parts['pinion'] = (pin, 'metal')
    parts['rack'] = (tbox(kx + 8.7, fy - 1.575, 2.0, kx + 11.7, fy + 1.575, 14.4), 'rackc')
    parts['finger'] = (tcyl((kx + 10.2, fy, 1.2), (kx + 10.2, fy, 2.0), 2.4), 'padtpu')
    return parts


def build(show=True):
    doc = app.activeDocument
    if doc is None or doc.name.replace('*', '').strip() != 'MONBAN_full_v32':
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        doc.name = 'MONBAN_full_v32'
    des = adsk.fusion.Design.cast(app.activeProduct)
    if des.designType != adsk.fusion.DesignTypes.DirectDesignType:
        des.designType = adsk.fusion.DesignTypes.DirectDesignType
    root = des.rootComponent
    for i in reversed(range(root.occurrences.count)):
        root.occurrences.item(i).deleteMe()
    c = root.occurrences.addNewComponent(adsk.core.Matrix3D.create()).component
    c.name = 'full32_vlmwd505'
    info = {}
    # ---- インターホン
    body = rbox(XL, YB, -SH, XR, YB + H, 0, 8.0)
    uni(body, rbox(XL + INS, YB + INS, -D, XR - INS, YB + H - INS, -SH, 2.0))
    add(c, des, body, 'intercom', 'body')
    add(c, des, rbox(-56, -2, 0, 56, 62, 0.3, 6.0), 'screen', 'screen')
    for i, (kx, ky) in enumerate(KEYS):
        add(c, des, rbox(kx - 31, ky - 13, 0, kx + 31, ky + 13, 0.9, 12.9), 'key%d' % i, 'keygrey')
    y0, y1 = WING_Y
    # ---- 翼（側面へ直づけ。間に TPU の面）
    wings = {}
    for sd, tg in ((-1, 'L'), (1, 'R')):
        edge = XL if sd < 0 else XR
        xa, xb = sorted((edge + sd * LINER, edge + sd * (LINER + (WING_WR if sd > 0 else WING_W))))
        w = rround(xa, y0, -12.0, xb, y1, 0.0, 2.5, 11.9)
        la, lb = sorted((edge, edge + sd * LINER))
        liner = rbox_x(la, lb, y0 + 13.0, y1 - 13.0, -9.4, -2.6, 3.4)
        add(c, des, liner, 'liner_' + tg, 'padtpu')
        wings[tg] = (w, edge, sd, xa, xb)
    # ---- 帯（左右の半円柱）。根元は鞍の面
    xt = XL + LB                                       # B の先端
    org = XR - L                                       # A の先端
    nkA, x2A = horn(XCR, -1, (18.0 + XC_OFF_R - XC_OFF) / 18.0)
    # 根元の鞍の、半円柱が始まる所は、ドーム（1/4 球）で閉じる
    sub(nkA, tbox(x2A - 1.0, YR - SG, -30, x2A + 5.0, YR + 30, 40))
    uni(nkA, inter(sph((x2A + 5.0, YR, ZC), R), tbox(x2A - 1.0, YR - SG, -30, x2A + 5.0, YR + 30, 40)))
    lowerA = inter(uni(tcyl((x2A + 0.5, YR, ZC), (org + R, YR, ZC), R), sph((org + R, YR, ZC), R)), tbox(-400, YR - 30, -30, 400, YR - SG, 40))
    uni(lowerA, rib_key(org + R, x2A + 3.0, 3.0, 1.5))                  # 札が帯のまわりで回らないための尾根
    A = uni(nkA, lowerA)                               # 根元の鞍は円のまま（x2A まで）。そこから先が半円柱
    nkB, x2B = horn(XCL, 1)
    if LEFT_HALF:
        nkB = inter(nkB, tbox(-400, YR + SG, -30, 400, YR + 30, 40))        # 左の根元は上の半分だけ。A（下の半円柱）が、その下をくぐって翼の上まで届く
    else:
        sub(nkB, tbox(x2B - 5.0, YR - 30, -30, x2B + 1.0, YR + SG, 40))
        uni(nkB, inter(sph((x2B - 5.0, YR, ZC), R), tbox(x2B - 5.0, YR - 30, -30, x2B + 1.0, YR + SG, 40)))
    upperB = inter(uni(tcyl((x2B - 0.5, YR, ZC), (xt - R, YR, ZC), R), sph((xt - R, YR, ZC), R)), tbox(-400, YR + SG, -30, 400, YR + 30, 40))
    B = uni(nkB, upperB)
    # 帯の通路（束 ø2.4 の周りに壁 0.8 以上）が、鞍と帯の中に収まっているかの検査: 通路を ø4（r2.0）に太らせたものが A の外へ出る体積
    ptsw = [p_ for p_ in wire_pts(XCR) if p_[0] <= XCR - 5.0] + [(-44.0 - WX, YR - 2.5, ZC)]
    t_ = chain(ptsw, 2.2)
    ok_ = tbm.booleanOperation(t_, tbm.copy(A), adsk.fusion.BooleanTypes.DifferenceBooleanType)
    try:
        info['channel_wall_out_mm3'] = round(vol(t_), 2) if ok_ else 'err'
    except Exception:
        info['channel_wall_out_mm3'] = 0.0
    # 右の翼（A、親機）: 中を空洞に
    w, edge, sd, xa, xb = wings['R']
    sub(w, rround(xa + 1.2, y0 + 1.2, -10.8, xb - 1.2, y1 - 1.2, -1.2, 1.0, 9.0))
    uni(w, A)
    # 線の通路（ø2.8）と、札の窓
    pts = wire_pts(XCR) + [(-44.0 - WX, YR - 2.5, ZC)]
    chan = chain(pts, 1.4)
    sub(w, chan)
    for kx, ky in KEYS:
        sub(w, tbox(kx - WX - 1.5, YR - 6.2, ZC - 1.4, kx - WX + 1.5, YR - 2.5, ZC + 1.4))
    # A のラチェットの歯（B の溝へ）
    k0 = int(math.ceil(6.0 / P_T))
    k1 = int((xt - org) / P_T)
    teeth = None
    for k in range(k0, k1):
        xa_ = org + k * P_T
        t = tbox(xa_, YR - SG - 0.2, ZC - 0.8, xa_ + 1.1, YR + 0.8, ZC + 0.8)
        teeth = t if teeth is None else uni(teeth, t)
    uni(w, teeth)
    add(c, des, w, 'wing_A_main', 'colA')
    # USB-C ケーブル（親機の翼の下の端から）
    add(c, des, tail(XCR, y0), 'usb_tail', 'cable')
    # 左の翼（B）: 段フックの板と舌
    wl, edge, sd, xa, xb = wings['L']
    xo = lambda a: edge + sd * a
    plate = tbox(xo(10.0), -56.0, -13.6, xo(0.6), -36.0, -11.5)
    rib = tbox(xo(3.0), -56.0, -19.0, xo(0.6), -36.0, -13.6)
    tongue = tbox(xo(3.0), -56.0, -19.0, edge - sd * (INS - 0.5), -36.0, -17.4)
    uni(wl, plate, rib, tongue)
    uni(wl, B)
    # B の溝（A の歯が入る）、取り外しの爪の逃げ、腕、つまみ
    sub(wl, tbox(org - 1.0, YR + SG, ZC - 1.0, xt + 1.0, YR + 1.25, ZC + 1.0))
    sub(wl, tbox(xt - 26.0, YR + 1.25, ZC - 2.2, xt + 1.0, YR + 3.5, ZC + 2.2))
    sub(wl, tbox(xt - 5.0, YR + 1.25, ZC + 1.0, xt + 1.0, YR + 3.5, 11.3))
    arm = tbox(xt - 28.0, YR + 1.3, ZC - 2.1, xt, YR + 2.4, ZC + 2.1)
    uni(wl, arm)
    kk = int(math.floor((xt - 4.0 - org) / P_T))
    for j in range(3):
        xa_ = org + (kk - j) * P_T + 1.25
        uni(wl, tbox(xa_, YR + 0.0, ZC - 0.8, xa_ + 1.0, YR + 1.3, ZC + 0.8))
    uni(wl, tbox(xt - 4.0, YR + 1.3, ZC + 1.9, xt - 1.0, YR + 2.4, 12.8))
    uni(wl, tbox(xt - 4.05, YR + 0.8, 11.7, xt - 0.15, YR + 3.2, 15.6), tcyl((xt - 4.05, YR + 0.8, 13.65), (xt - 4.05, YR + 3.2, 13.65), 1.95),
        tcyl((xt - 0.15, YR + 0.8, 13.65), (xt - 0.15, YR + 3.2, 13.65), 1.95))
    add(c, des, wl, 'wing_B_hook_tab', 'colB')
    # ---- 基板（右の翼の中）
    xs = XCR
    add(c, des, tbox(xs - 8.9, -62.4, -8.5, xs + 8.9, -41.4, -4.0), 'xiao', 'board')
    add(c, des, tbox(xs - 6.2, -62.9, -10.8, xs + 6.2, -41.1, -8.5), 'bff_board', 'board')
    add(c, des, tbox(xs - 4.2, -77.8, -7.3, xs + 4.2, -62.9, -4.7), 'usb_plug', 'metal')
    # ---- 線（束 ø2.4）
    wire = chain(pts, 1.2)
    add(c, des, wire, 'wire_bundle', 'wire')
    # 余りのケーブルのコイル（4 層、中心線の半径 13.5。基板の +y 側の空き）。コイルへの出入りの線は、基板の横（x が中心から 10 以上）を通る想定で、ここには入れていない
    ycoil = (YR + 4.9 + (y1 - 1.2)) / 2.0
    cp = []
    N = 40
    for k in range(4 * N + 1):
        a = 2 * math.pi * k / N
        cp.append((XCR + 13.5 * math.cos(a), ycoil + 13.5 * math.sin(a), -9.6 + 7.2 * k / (4.0 * N)))
    add(c, des, chain(cp, 1.15), 'slack_coil', 'wire')
    info['coil_len_mm'] = round(4 * 2 * math.pi * 13.5, 1)
    # ---- 札 2 個
    for i, (kx, ky) in enumerate(KEYS):
        p = rround(kx - 14.0, PEB['y0'], PEB['z0'], kx + 14.0, PEB['y1'], PEB['z1'], 3.0, 7.0)
        sub(p, tunnel(kx))
        cav = rround(kx - 12.8, PEB['y0'] + 1.2, 3.3, kx + 12.8, -53.2, 14.7, 1.8, 5.8)
        info['cav%d' % i] = vol(cav)
        cav_keep = tbm.copy(cav)
        sub(p, cav)
        sub(p, tbox(kx + 8.0, -77.2, 1.9, kx + 12.0, -71.6, 3.5))                      # ラックの穴
        sub(p, tcyl((kx - WX, YR + 3.0, ZC), (kx - WX, -54.2, ZC), 1.6))              # 線の穴
        add(c, des, p, 'pusher%d' % i, 'pusher')
        for nm, (b, col) in pusher_parts(kx).items():
            if nm not in ('rack', 'finger'):
                t_ = tbm.copy(b)
                ok_ = tbm.booleanOperation(t_, tbm.copy(cav_keep), adsk.fusion.BooleanTypes.DifferenceBooleanType)
                try:
                    info['%s%d_out' % (nm, i)] = round(vol(t_), 2) if ok_ else 'err'
                except Exception:
                    info['%s%d_out' % (nm, i)] = 0.0
            add(c, des, b, '%s%d' % (nm, i), col)
        # 札の中の線: 窓 → サーボの +y 面
        lead = chain([(kx - WX, YR - 3.5, ZC), (kx - WX, -54.6, ZC), (kx - WX, -55.6, 8.0), (kx - WX, -56.3, 8.9)], 1.0)
        add(c, des, lead, 'lead%d' % i, 'wire')
    return c, des, info


def interf(c, des):
    col = adsk.core.ObjectCollection.create()
    for b in c.bRepBodies:
        col.add(b)
    inp = des.createInterferenceInput(col)
    inp.areCoincidentFacesInterference = False
    res = des.analyzeInterference(inp)
    return [(r.entityOne.name, r.entityTwo.name, round(r.interferenceBody.volume * 1000, 2)) for r in res]


def cam(eye, target, up=(0, 1, 0), ext=40):
    vp = app.activeViewport
    c_ = vp.camera
    c_.isSmoothTransition = False
    c_.cameraType = adsk.core.CameraTypes.OrthographicCameraType
    c_.target = adsk.core.Point3D.create(*[v / 10.0 for v in target])
    c_.eye = adsk.core.Point3D.create(*[v / 10.0 for v in eye])
    c_.upVector = adsk.core.Vector3D.create(*up)
    c_.viewExtents = ext / 10.0
    vp.camera = c_
    vp.refresh()


def cutview(axis, val, keep_greater):
    """断面を見るために、元のモデルを隠して、val の面で切った複製を出す。axis: 'x' 'y' 'z'。keep_greater=True なら val より大きい側を残す。"""
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    for i in reversed(range(root.occurrences.count)):
        if root.occurrences.item(i).component.name == 'cut':
            root.occurrences.item(i).deleteMe()
    src = None
    for i in range(root.occurrences.count):
        if root.occurrences.item(i).component.name.startswith('full3'):
            src = root.occurrences.item(i)
    big = 500.0
    lo, hi = -big, big
    if keep_greater:
        rng = (-big, val)
    else:
        rng = (val, big)
    rx = (-big, big) if axis != 'x' else rng
    ry = (-big, big) if axis != 'y' else rng
    rz = (-big, big) if axis != 'z' else rng
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c2 = occ.component
    c2.name = 'cut'
    n = 0
    for b in src.component.bRepBodies:
        t = tbm.copy(b)
        ok = tbm.booleanOperation(t, tbm.copy(tbox(rx[0], ry[0], rz[0], rx[1], ry[1], rz[1])), adsk.fusion.BooleanTypes.DifferenceBooleanType)
        try:
            if ok and t.volume > 1e-9:
                nb = c2.bRepBodies.add(t)
                nb.name = b.name
                nb.appearance = b.appearance
                n += 1
        except Exception:
            pass
    src.isLightBulbOn = False
    return n


def uncut():
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    for i in reversed(range(root.occurrences.count)):
        if root.occurrences.item(i).component.name == 'cut':
            root.occurrences.item(i).deleteMe()
    for i in range(root.occurrences.count):
        root.occurrences.item(i).isLightBulbOn = True
