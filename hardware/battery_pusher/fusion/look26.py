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
PADS = (-68.0, -30.0)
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
    # (xc からの距離 s, 横の半径 ay, 中心の高さ zc, 縦の半径 az)
    secs = [(-10.0, 1.5, 0.0, 0.2), (-8.8, 5.0, 0.0, 0.5), (-6.5, 8.2, 0.0, 0.9), (0.0, 9.0, 2.2, 3.2), (9.0, 7.0, 4.0, 4.6), (17.0, 4.2, 5.3, 5.0)]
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


def build(show_cover=True):
    doc = app.activeDocument
    if doc is None or doc.name.replace('*', '').strip() != 'MONBAN_look_v26':
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        doc.name = 'MONBAN_look_v26'
    des = adsk.fusion.Design.cast(app.activeProduct)
    if des.designType != adsk.fusion.DesignTypes.DirectDesignType:
        des.designType = adsk.fusion.DesignTypes.DirectDesignType
    root = des.rootComponent
    for i in reversed(range(root.occurrences.count)):
        root.occurrences.item(i).deleteMe()
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component
    c.name = 'look26_vlmwd505'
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
        add(c, des, wing, 'wing_lane_' + tg, 'wing')
        for n, yp in enumerate(PADS):
            add(c, des, sph((edge + sd * 4.3, yp, -5.0), 4.5), 'pad_%s%d' % (tg, n + 1), 'padtpu')
    # USB ケーブル（親機の翼の下から）
    xcab = XR + 18.0
    add(c, des, tcyl((xcab, WING_Y[0] + 3.0, -6.0), (xcab, WING_Y[0] - 40.0, -6.0), 1.6), 'usb_cable', 'cable')
    # 札: 2 個。小石の形（上から見て長いカプセル、縁は半径 6 で全部丸める）。帯の通り道は下から
    for i, (kx, ky) in enumerate(KEYS):
        p = rround(kx - 14.0, -86.0, 2.1, kx + 14.0, -39.5, 15.9, 6.2, 13.0)
        sub(p, tbox(kx - 15, YR - 5.3, 0.0, kx + 15, YR + 5.3, 10.9))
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
