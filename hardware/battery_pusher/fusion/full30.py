# 見た目の版（曲線）: 有線の固定札版（wired21）と同じ寸法で、角をなくし、線と球で作る。VL-MWD505。
# 機構の内部（歯、爪、段フック、溝）は mech21.py / wired21.py の形。この版は外から見える形だけ。
# 座標: インターホンの中心 x=0、前面 z=0、壁は z=-27、y 上。単位 mm。
import math
import adsk.core, adsk.fusion

SD = '/Users/atsushi/Desktop/projects/hackathon/JPHacks2026/tka_2601/.claude/worktrees/fusion-smooth-design-f57363/hardware/battery_pusher/fusion/stand.py'
g = {'__name__': 'stand_lib'}
exec(compile(open(SD).read(), SD, 'exec'), g)
tbox, tcyl, sph, uni, sub, rbox, add, app, tbm, cm, P = (g[n] for n in ('tbox', 'tcyl', 'sph', 'uni', 'sub', 'rbox', 'add', 'app', 'tbm', 'cm', 'P'))
g['COL'].update({'wing': (238, 238, 234), 'lane': (246, 246, 242), 'lane2': (228, 230, 234), 'body': (66, 70, 78), 'keygrey': (92, 98, 108),
                 'padtpu': (40, 42, 46), 'cable': (50, 54, 62), 'pusher': (252, 252, 250), 'screen': (24, 26, 30)})

W, H, D, SH, INS = 165.0, 192.0, 27.0, 17.0, 5.0
XL, XR, YB = -W / 2, W / 2, -H / 2
YR, L = -46.0, 150.0
KEYS = ((-44.0, -78.0), (44.0, -78.0))
WING_Y = (-81.0, -11.0)
PADS = (-59.0, -33.0)
RB = 6.0                    # 根元の球の半径（翼の平らな幅 ±9.5 に、裾の足が収まる大きさ）


def rround(x0, y0, z0, x1, y1, z1, r, rcorner=0.0):
    """全部の縁を r で丸めた箱（rcorner>0 なら、上から見た角も丸める）。"""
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


def horn(xc, ym, d, ends=24.0):
    """線の根元。翼の面に薄く寝た横長の楕円から、順にふくらんで立ち上がり、5×10 の長丸の線になる 1 本のロフト（球も裾も使わない）。
    d=+1 は +x へ、-1 は -x へ。戻り値: 形、線の始まる x。"""
    des = adsk.fusion.Design.cast(app.activeProduct)
    occ = des.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component
    # (xc からの距離 s, 横の半径 ay, 上端 top, 下端 bot)。先端は翼の面の下に沈めて、面からなだらかに立ち上がる（縁を作らない）
    raw = [(-8.3, 2.0, -0.3, -0.9), (-7.0, 4.7, -0.1, -1.0), (-5.0, 7.0, 0.05, -1.0), (-3.0, 8.3, 0.4, -1.0), (-1.0, 9.0, 1.3, -1.0),
           (1.0, 9.0, 2.7, -1.0), (4.0, 8.2, 4.8, -0.9), (9.0, 6.3, 7.6, -0.6), (17.0, 4.2, 10.0, 0.2)]
    secs = [(sd_, ay_, (t_ + b_) / 2.0, (t_ - b_) / 2.0) for sd_, ay_, t_, b_ in raw]
    lo = c.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)

    def plane(x):
        pi = c.constructionPlanes.createInput()
        pi.setByOffset(c.yZConstructionPlane, adsk.core.ValueInput.createByReal(x / 10.0))
        return c.constructionPlanes.add(pi)
    for sdist, ay, zc_, az in secs:
        x = xc + d * sdist
        sk = c.sketches.add(plane(x))
        ctr = sk.modelToSketchSpace(P(x, ym, zc_))
        if ay >= az:
            maj, mnr = sk.modelToSketchSpace(P(x, ym + ay, zc_)), sk.modelToSketchSpace(P(x, ym, zc_ + az))
        else:
            maj, mnr = sk.modelToSketchSpace(P(x, ym, zc_ + az)), sk.modelToSketchSpace(P(x, ym + ay, zc_))
        sk.sketchCurves.sketchEllipses.add(ctr, maj, mnr)
        lo.loftSections.add(sk.profiles.item(0))
    x2 = xc + d * ends
    s2 = c.sketches.add(plane(x2))
    A, Ln = s2.sketchCurves.sketchArcs, s2.sketchCurves.sketchLines
    zc = 5.6

    def sp(y, z):
        return s2.modelToSketchSpace(P(x2, y, z))
    Ln.addByTwoPoints(sp(ym + 2.5, zc - 2.5), sp(ym + 2.5, zc + 2.5))
    Ln.addByTwoPoints(sp(ym - 2.5, zc + 2.5), sp(ym - 2.5, zc - 2.5))
    A.addByThreePoints(sp(ym + 2.5, zc + 2.5), sp(ym, zc + 5.0), sp(ym - 2.5, zc + 2.5))
    A.addByThreePoints(sp(ym - 2.5, zc - 2.5), sp(ym, zc - 5.0), sp(ym + 2.5, zc - 2.5))
    lo.loftSections.add(s2.profiles.item(0))
    lf = c.features.loftFeatures.add(lo)
    out = tbm.copy(lf.bodies.item(0))
    occ.deleteMe()
    return out, x2


def bump(xface, din, yp, zp=-6.0):
    """翼の内側の面から本体へ立ち上がるパッドのふくらみ。翼の厚み（12）に収まる、縦に長い小山（楕円の断面を通す 1 本のロフト）。
    面に接する足の幅は y ±9、z ±3.3（翼の平らな範囲 ±3.5 の内側）。上下にはみ出さない。"""
    des = adsk.fusion.Design.cast(app.activeProduct)
    occ = des.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component
    lo = c.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    for a_, ay in ((-0.5, 9.0), (0.0, 9.0), (0.14, 8.5), (0.5, 7.4), (1.1, 6.0), (1.9, 4.9), (3.0, 4.2), (4.0, 3.9), (5.0, 3.3), (5.6, 2.5), (5.9, 1.6), (6.0, 1.0)):
        az = ay * 3.3 / 9.0
        x = xface + din * a_
        pi = c.constructionPlanes.createInput()
        pi.setByOffset(c.yZConstructionPlane, adsk.core.ValueInput.createByReal(x / 10.0))
        sk = c.sketches.add(c.constructionPlanes.add(pi))
        sk.sketchCurves.sketchEllipses.add(sk.modelToSketchSpace(P(x, yp, zp)), sk.modelToSketchSpace(P(x, yp + ay, zp)), sk.modelToSketchSpace(P(x, yp, zp + az)))
        lo.loftSections.add(sk.profiles.item(0))
    out = tbm.copy(c.features.loftFeatures.add(lo).bodies.item(0))
    occ.deleteMe()
    return out


def tail(xc, y0, zc=-6.0):
    """翼の下の端から出るケーブル。楕円の断面を細めて、ø3.4 の線にする 1 本のロフト。"""
    des = adsk.fusion.Design.cast(app.activeProduct)
    occ = des.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component
    lo = c.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    for dy, ax, az in ((8.0, 6.0, 4.5), (0.0, 4.5, 3.8), (-6.0, 2.6, 2.4), (-14.0, 1.7, 1.7), (-45.0, 1.7, 1.7)):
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
    occ.deleteMe()
    return out


def rr_profile(sk, x, yc, zc, w, h, r):
    """YZ 面の角丸長方形（w: y 幅、h: z 高さ、r: 角の半径）。"""
    def sp(y, z):
        return sk.modelToSketchSpace(P(x, y, z))
    A, Ln = sk.sketchCurves.sketchArcs, sk.sketchCurves.sketchLines
    hw, hh = w / 2.0, h / 2.0
    k = r * (1 - math.sqrt(0.5))
    Ln.addByTwoPoints(sp(yc - hw + r, zc - hh), sp(yc + hw - r, zc - hh))
    Ln.addByTwoPoints(sp(yc + hw, zc - hh + r), sp(yc + hw, zc + hh - r))
    Ln.addByTwoPoints(sp(yc + hw - r, zc + hh), sp(yc - hw + r, zc + hh))
    Ln.addByTwoPoints(sp(yc - hw, zc + hh - r), sp(yc - hw, zc - hh + r))
    A.addByThreePoints(sp(yc + hw - r, zc - hh), sp(yc + hw - k, zc - hh + k), sp(yc + hw, zc - hh + r))
    A.addByThreePoints(sp(yc + hw, zc + hh - r), sp(yc + hw - k, zc + hh - k), sp(yc + hw - r, zc + hh))
    A.addByThreePoints(sp(yc - hw + r, zc + hh), sp(yc - hw + k, zc + hh - k), sp(yc - hw, zc + hh - r))
    A.addByThreePoints(sp(yc - hw, zc - hh + r), sp(yc - hw + k, zc - hh + k), sp(yc - hw + r, zc - hh))


def tunnel(kx):
    """札の、帯が通る穴。角を丸め、口は外へ向けて広げる（縁を立てない）。"""
    des = adsk.fusion.Design.cast(app.activeProduct)
    occ = des.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component
    zc = 5.3                                                     # 帯の中央の高さ（z 0.6〜10.6 の中央付近）
    yc = YR
    secs = [(-14.6, 13.0, 13.2, 3.5), (-10.5, 10.8, 11.0, 2.8), (10.5, 10.8, 11.0, 2.8), (14.6, 13.0, 13.2, 3.5)]
    lo = c.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)

    def plane(x):
        pi = c.constructionPlanes.createInput()
        pi.setByOffset(c.yZConstructionPlane, adsk.core.ValueInput.createByReal(x / 10.0))
        return c.constructionPlanes.add(pi)
    for dx, w, h, r in secs:
        x = kx + dx
        sk = c.sketches.add(plane(x))
        rr_profile(sk, x, yc, zc, w, h, r)
        lo.loftSections.add(sk.profiles.item(0))
    out = tbm.copy(c.features.loftFeatures.add(lo).bodies.item(0))
    occ.deleteMe()
    return out


def build(show_cover=True):
    doc = app.activeDocument
    if doc is None or doc.name.replace('*', '').strip() != 'MONBAN_full_v30':
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        doc.name = 'MONBAN_full_v30'
    des = adsk.fusion.Design.cast(app.activeProduct)
    if des.designType != adsk.fusion.DesignTypes.DirectDesignType:
        des.designType = adsk.fusion.DesignTypes.DirectDesignType
    root = des.rootComponent
    for i in reversed(range(root.occurrences.count)):
        root.occurrences.item(i).deleteMe()
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component
    c.name = 'full30_vlmwd505'
    body = rbox(XL, YB, -SH, XR, YB + H, 0, 8.0)
    uni(body, rbox(XL + INS, YB + INS, -D, XR - INS, YB + H - INS, -SH, 2.0))
    add(c, des, body, 'intercom', 'body')
    add(c, des, rbox(-56, -2, 0, 56, 62, 0.3, 6.0), 'screen', 'screen')
    for i, (kx, ky) in enumerate(KEYS):
        add(c, des, rbox(kx - 31, ky - 13, 0, kx + 31, ky + 13, 0.9, 12.9), 'key%d' % i, 'keygrey')        # 通話・終了キーは楕円形の丸み
    # レーンと翼: 根元は球。球から線へは、円から長丸へ変わる首でなめらかにつなぐ（段差なし）。翼・球・首・線は見た目では 1 つの形
    zc0, zc1 = 0.6, 10.6
    for sd, tg, ym in ((-1, 'L', YR + 2.5), (1, 'R', YR - 2.5)):
        edge = XL if sd < 0 else XR
        xc = edge + sd * 19.0
        d = -sd
        nk, x2 = horn(xc, ym, d)
        if sd < 0:
            lane = rround(x2 - 4.0, YR, zc0, XL + L, YR + 5.0, zc1, 2.45)
        else:
            lane = rround(XR - L, YR - 5.0, zc0, x2 + 4.0, YR, zc1, 2.45)
        xa, xb = sorted((edge + sd * 6.0, edge + sd * 30.0))
        y0, y1 = WING_Y
        wing = rround(xa, y0, -12.0, xb, y1, 0.0, 2.5, 11.9)
        uni(wing, nk, lane)
        for n, yp in enumerate(PADS):
            bp = bump(edge + sd * 6.0, -sd, yp)
            xs_, xe_ = edge + sd * 6.0 - sd * 3.4, edge + sd * 6.0 - sd * 8.0          # キャップは、面から 3.4 mm より先
            region = tbox(min(xs_, xe_), yp - 12.0, -14.0, max(xs_, xe_), yp + 12.0, 2.0)
            cap = tbm.copy(bp)
            tbm.booleanOperation(cap, tbm.copy(region), adsk.fusion.BooleanTypes.IntersectionBooleanType)
            tbm.booleanOperation(bp, region, adsk.fusion.BooleanTypes.DifferenceBooleanType)
            uni(wing, bp)
            add(c, des, cap, 'pad_tpu_%s%d' % (tg, n + 1), 'padtpu')
        add(c, des, wing, 'wing_lane_' + tg, 'wing')
    # 親機の翼の下から出る USB ケーブル: 翼の端から、断面を細めながら 1 本の曲面で出す（境目を作らない）
    add(c, des, tail(XR + 18.0, WING_Y[0]), 'usb_tail', 'cable')
    # 札: 2 個。小石の形（上から見て長いカプセル、縁は半径 6 で全部丸める）。帯の通り道は下から
    for i, (kx, ky) in enumerate(KEYS):
        p = rround(kx - 14.0, -86.0, 2.1, kx + 14.0, -39.5, 15.9, 6.2, 13.0)
        sub(p, tunnel(kx))
        add(c, des, p, 'pusher%d' % i, 'pusher')
        add(c, des, sph((kx, ky, 3.2), 3.4), 'finger%d' % i, 'padtpu')                    # 指先の玉
    return c, des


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


def wire_section():
    """配線の断面モデル: 右の翼（中空、基板つき）→ 首 → 右のレーンの中の通路。線（束 ø2.4）を通し、y=ym の面で半分に切って中を見せる。"""
    doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    doc.name = 'MONBAN_wire_section_v30'
    des = adsk.fusion.Design.cast(app.activeProduct)
    des.designType = adsk.fusion.DesignTypes.DirectDesignType
    c = des.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create()).component
    c.name = 'wire_section'
    sd, edge, ym = 1, XR, YR - 2.5
    xc = edge + sd * 19.0
    d = -sd
    nk, x2 = horn(xc, ym, d)
    lane = rround(XR - L, YR - 5.0, 0.6, x2 + 4.0, YR, 10.6, 2.45)
    xa, xb = sorted((edge + sd * 6.0, edge + sd * 30.0))
    y0, y1 = WING_Y
    wing = rround(xa, y0, -12.0, xb, y1, 0.0, 2.5, 11.9)
    # 翼の中を空洞にする（壁 1.2）と、基板（XIAO 17.8×21.1、z -10.8〜-4.0）
    sub(wing, rround(xa + 1.2, y0 + 1.2, -10.8, xb - 1.2, y1 - 1.2, -1.2, 1.0, 9.0))
    uni(wing, nk, lane)
    # 線の道（calc/wire_route.py と同じ）: u は xc から -x 向きの距離
    U0, U1, Z0, Z1 = -10.0, 22.0, -4.0, 8.2
    pts = []
    for i in range(0, 33):
        u = U0 + (U1 - U0) * i / 32.0
        t = (u - U0) / (U1 - U0)
        pts.append((xc - u, ym, Z0 + (Z1 - Z0) * t * t * (3 - 2 * t)))
    pts.append((-44.0, ym, Z1))                                      # 札 2 の窓まで（まっすぐ）
    chan = None
    wire = None
    for (ax, ay, az), (bx, by, bz) in zip(pts, pts[1:]):
        t1 = tcyl((ax, ay, az), (bx, by, bz), 1.5)
        t2 = tcyl((ax, ay, az), (bx, by, bz), 1.2)
        chan = t1 if chan is None else uni(chan, t1)
        wire = t2 if wire is None else uni(wire, t2)
        uni(chan, sph((bx, by, bz), 1.5))
        uni(wire, sph((bx, by, bz), 1.2))
    sub(wing, chan)
    sub(wing, tbox(60.0, ym, -20.0, 130.0, ym + 90.0, 20.0))        # 手前の半分を除く（断面を見せる）
    sub(wing, tbox(-80.0, ym, -20.0, 60.0, ym + 90.0, 20.0))
    add(c, des, wing, 'wing_horn_lane_cut', 'wing')
    wire2 = wire
    add(c, des, wire2, 'wire_bundle', 'cable')
    st = tbox(xc - 8.9, ym - 6.0, -10.8, xc + 8.9, ym + 0.0, -4.0)          # 基板（半分）
    add(c, des, st, 'xiao_stack_half', 'keygrey')
    return c, des
