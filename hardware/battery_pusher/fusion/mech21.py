# 機構だけの試作モデル（見た目ではない）: VL-MWD505 に、段フックの舌と、取り外しの爪（曲がる腕＋つまみ）を入れる。
# 座標: インターホンの中心が x=0、前面 z=0、壁は z=-27、y 上。単位 mm。レーン・翼・パッドは v20 の値（calc/results/fit_v20.json の vlmwd505）。
import math, sys
import adsk.core, adsk.fusion

SD = '/Users/atsushi/Desktop/projects/hackathon/JPHacks2026/tka_2601/.claude/worktrees/fusion-smooth-design-f57363/hardware/battery_pusher/fusion/stand.py'
g = {'__name__': 'stand_lib'}
exec(compile(open(SD).read(), SD, 'exec'), g)
tbox, tcyl, sph, uni, sub, rbox, add, appr, app, tbm = (g[n] for n in ('tbox', 'tcyl', 'sph', 'uni', 'sub', 'rbox', 'add', 'appr', 'app', 'tbm'))
g['COL'].update({'wing': (236, 236, 232), 'hook': (235, 120, 40), 'body': (70, 74, 82)})

W, H, D, SH, INS = 165.0, 192.0, 27.0, 17.0, 5.0
XL, XR, YB = -W / 2, W / 2, -H / 2
YR, L, ROOT = -46.0, 126.0, 28.0
P = 0.75 * math.pi
HOOK_Y, HOOK_W = -46.0, 20.0
WING_Y = (-81.0, -11.0)
PADS = (-68.0, -30.0)


def lane_upper():
    x0, x1 = XL - ROOT, XL + L
    b = rbox(x0, YR, 0.6, x1, YR + 5, 10.6, 2.0)
    sub(b, tbox(x0 - 1, YR - 0.1, 4.6, x1 + 1, YR + 1.15, 6.6))                   # 下のレーンの歯の通り道
    xt = x1
    sub(b, tbox(xt - 26.0, YR + 1.15, 4.6, xt + 1, YR + 3.9, 6.6))                # 腕の下の逃げ（腕が 1.2 持ち上がる）
    sub(b, tbox(xt - 5.0, YR + 1.15, 6.6, xt + 1, YR + 3.9, 10.7))                # つまみの柱の通る切り欠き（前へ開く）
    arm = tbox(xt - 28.0, YR + 1.25, 4.6, xt, YR + 2.45, 6.6)                      # 曲がる腕: 根元は x = xt-28 でレーン本体に重ねる（融合）
    uni(b, arm)
    org = XR - L
    k = math.floor((xt - 4.0 - org) / P)
    for j in range(3):                                                             # 爪の歯 3 枚（下のレーンの歯の谷へ）
        xa = org + (k - j) * P + 1.25
        uni(b, tbox(xa, YR + 0.05, 4.8, xa + 1.0, YR + 1.25, 6.4))
    uni(b, tbox(xt - 4.0, YR + 1.25, 6.4, xt - 1.0, YR + 2.45, 14.6))              # つまみの柱
    uni(b, tbox(xt - 6.0, YR + 0.8, 10.7, xt + 1.5, YR + 3.2, 14.6))               # つまみ（前面から 4 mm 手前に出る）
    return b


def lane_lower():
    x0, x1 = XR - L, XR + ROOT
    b = rbox(x0, YR - 5, 0.6, x1, YR, 10.6, 2.0)
    org = x0
    n0, n1 = 0, int((XL + L - org) / P)
    for k in range(n0, n1):
        uni(b, tbox(org + k * P, YR, 4.8, org + k * P + 1.1, YR + 0.9, 6.4))
    return b


def wing(sd):
    edge = XL if sd < 0 else XR
    xa, xb = sorted((edge + sd * 6.0, edge + sd * 30.0))
    y0, y1 = WING_Y
    w = rbox(xa, y0, -12.0, xb, y1, 0.0, 3.0)
    sub(w, rbox(xa + 1.2, y0 + 1.2, -10.8, xb - 1.2, y1 - 1.2, -0.8, 1.5))
    return w, edge


def hook(sd, edge):
    xo = lambda a: edge + sd * a
    y0, y1 = HOOK_Y - HOOK_W / 2, HOOK_Y + HOOK_W / 2
    plate = tbox(xo(10.0), y0, -13.6, xo(0.6), y1, -11.5)
    rib = tbox(xo(3.0), y0, -19.0, xo(0.6), y1, -13.6)
    tongue = tbox(xo(3.0), y0, -19.0, edge - sd * (INS - 0.5), y1, -17.4)
    uni(plate, rib, tongue)
    return plate


def build_all():
    doc = app.activeDocument
    if doc is None or doc.name.replace('*', '').strip() != 'MONBAN_mech_v21':
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        doc.name = 'MONBAN_mech_v21'
    des = adsk.fusion.Design.cast(app.activeProduct)
    if des.designType != adsk.fusion.DesignTypes.DirectDesignType:
        des.designType = adsk.fusion.DesignTypes.DirectDesignType
    root = des.rootComponent
    for i in reversed(range(root.occurrences.count)):
        root.occurrences.item(i).deleteMe()
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component
    c.name = 'mech21_vlmwd505'
    body = rbox(XL, YB, -SH, XR, YB + H, 0, 8.0)
    uni(body, rbox(XL + INS, YB + INS, -D, XR - INS, YB + H - INS, -SH, 2.0))
    add(c, des, body, 'intercom', 'handset')
    add(c, des, lane_upper(), 'lane_upper_with_pawl', 'lane')
    add(c, des, lane_lower(), 'lane_lower_with_teeth', 'lane')
    for sd, tg in ((-1, 'L'), (1, 'R')):
        w, edge = wing(sd)
        add(c, des, w, 'wing_' + tg, 'wing')
        add(c, des, hook(sd, edge), 'hook_' + tg, 'hook')
        for n, yp in enumerate(PADS):
            add(c, des, sph((edge + sd * 4.3, yp, -5.0), 4.5), 'pad_%s%d' % (tg, n + 1), 'pad')
    return c, des


def interference(c, des):
    col = adsk.core.ObjectCollection.create()
    for b in c.bRepBodies:
        col.add(b)
    inp = des.createInterferenceInput(col)
    inp.areCoincidentFacesInterference = False
    res = des.analyzeInterference(inp)
    return [(r.entityOne.name, r.entityTwo.name, round(r.interferenceBody.volume * 1000, 1)) for r in res]


def cam(eye, target, up=(0, 1, 0), ext=40):
    vp = app.activeViewport
    cm_ = vp.camera
    cm_.isSmoothTransition = False
    cm_.cameraType = adsk.core.CameraTypes.OrthographicCameraType
    cm_.target = adsk.core.Point3D.create(*[v / 10.0 for v in target])
    cm_.eye = adsk.core.Point3D.create(*[v / 10.0 for v in eye])
    cm_.upVector = adsk.core.Vector3D.create(*up)
    cm_.viewExtents = ext / 10.0
    vp.camera = cm_
    vp.refresh()


def run(_context):
    c, des = build_all()
    for r in interference(c, des):
        print(r)
