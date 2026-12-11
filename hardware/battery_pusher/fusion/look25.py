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


def neck(xc, ym, d, zc=5.6):
    """球から線へ、円から 5×10 の長丸へなめらかに変わる首（ロフト）。d=+1 は +x へ、-1 は -x へ。"""
    des = adsk.fusion.Design.cast(app.activeProduct)
    occ = des.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component

    def plane(x):
        pi = c.constructionPlanes.createInput()
        pi.setByOffset(c.yZConstructionPlane, adsk.core.ValueInput.createByReal(x / 10.0))
        return c.constructionPlanes.add(pi)

    s1 = c.sketches.add(plane(xc + d * 1.5))
    s1.sketchCurves.sketchCircles.addByCenterRadius(s1.modelToSketchSpace(P(xc + d * 1.5, ym, zc)), cm(math.sqrt(RB ** 2 - 2.25)))
    x2 = xc + d * 22.0
    s2 = c.sketches.add(plane(x2))
    A, Ln = s2.sketchCurves.sketchArcs, s2.sketchCurves.sketchLines

    def sp(y, z):
        return s2.modelToSketchSpace(P(x2, y, z))
    Ln.addByTwoPoints(sp(ym + 2.5, zc - 2.5), sp(ym + 2.5, zc + 2.5))
    Ln.addByTwoPoints(sp(ym - 2.5, zc + 2.5), sp(ym - 2.5, zc - 2.5))
    A.addByThreePoints(sp(ym + 2.5, zc + 2.5), sp(ym, zc + 5.0), sp(ym - 2.5, zc + 2.5))
    A.addByThreePoints(sp(ym - 2.5, zc - 2.5), sp(ym, zc - 5.0), sp(ym + 2.5, zc - 2.5))
    lo = c.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    lo.loftSections.add(s1.profiles.item(0))
    lo.loftSections.add(s2.profiles.item(0))
    lf = c.features.loftFeatures.add(lo)
    out = tbm.copy(lf.bodies.item(0))
    occ.deleteMe()
    return out, x2


def flare(xc, ym, rho=2.0, rb=None, zb=5.6):
    """翼の面から球へ、凹みの丸みでなめらかに立ち上がる裾（回転体）。裾は翼の面に接し、球にも接する。"""
    rb = RB if rb is None else rb
    des = adsk.fusion.Design.cast(app.activeProduct)
    occ = des.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component
    a = math.sqrt((rb + rho) ** 2 - (zb - rho) ** 2)                     # 裾の円の中心の半径（翼の面に接する点）
    vx, vz = a, rho - zb
    nrm = math.hypot(vx, vz)
    tx, tz = rb * vx / nrm, zb + rb * vz / nrm                           # 球との接点
    pi = c.constructionPlanes.createInput()
    pi.setByOffset(c.xZConstructionPlane, adsk.core.ValueInput.createByReal(ym / 10.0))
    pl = c.constructionPlanes.add(pi)
    sk = c.sketches.add(pl)
    if abs(sk.origin.y * 10.0 - ym) > 0.2 and abs(sk.origin.z * 10.0 - ym) > 0.2:
        raise RuntimeError('sketch plane offset')

    def sp(r, z):
        return sk.modelToSketchSpace(P(xc + r, ym, z))
    cx_, cz_ = a, rho                                                   # 裾の円の中心（r, z）
    v1 = (0.0, -rho)
    v2 = (tx - cx_, tz - cz_)
    mx, mz = v1[0] + v2[0], v1[1] + v2[1]
    mn = math.hypot(mx, mz)
    mid = (cx_ + rho * mx / mn, cz_ + rho * mz / mn)
    L_ = sk.sketchCurves.sketchLines
    axis = L_.addByTwoPoints(sp(0.0, 0.0), sp(0.0, tz))
    L_.addByTwoPoints(sp(0.0, 0.0), sp(a, 0.0))
    sk.sketchCurves.sketchArcs.addByThreePoints(sp(a, 0.0), sp(mid[0], mid[1]), sp(tx, tz))
    L_.addByTwoPoints(sp(tx, tz), sp(0.0, tz))
    prof = sk.profiles.item(0)
    ri = c.features.revolveFeatures.createInput(prof, axis, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ri.setAngleExtent(False, adsk.core.ValueInput.createByString('360 deg'))
    rf = c.features.revolveFeatures.add(ri)
    out = tbm.copy(rf.bodies.item(0))
    occ.deleteMe()
    return out


def build(show_cover=True):
    doc = app.activeDocument
    if doc is None or doc.name.replace('*', '').strip() != 'MONBAN_look_v25':
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        doc.name = 'MONBAN_look_v25'
    des = adsk.fusion.Design.cast(app.activeProduct)
    if des.designType != adsk.fusion.DesignTypes.DirectDesignType:
        des.designType = adsk.fusion.DesignTypes.DirectDesignType
    root = des.rootComponent
    for i in reversed(range(root.occurrences.count)):
        root.occurrences.item(i).deleteMe()
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component
    c.name = 'look25_vlmwd505'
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
        nk, x2 = neck(xc, ym, d)
        if sd < 0:
            lane = rround(x2 - 4.0, YR, zc0, XL + L, YR + 5.0, zc1, 2.45)
        else:
            lane = rround(XR - L, YR - 5.0, zc0, x2 + 4.0, YR, zc1, 2.45)
        xa, xb = sorted((edge + sd * 6.0, edge + sd * 30.0))
        y0, y1 = WING_Y
        wing = rround(xa, y0, -12.0, xb, y1, 0.0, 2.5, 11.9)
        uni(wing, sph((xc, ym, 5.6), RB), flare(xc, ym), nk, lane)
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
