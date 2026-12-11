# MONBAN 伸縮串 v2: 串の両端が左右の筒へ引っ込む一体型（概念モデル）
#
# 考え方
#  - 串は 6x6 の角パイプ 1 本。全長にわたって同じ断面なので、プッシャーはどこにでも置ける。
#  - 串の右端は右の足に固定。左端は親機（左の足を兼ねる横向きの本体）の中へ差し込まれ、引きばねで左へ引かれる。
#    足を広げてインターホンにかぶせ、離すとばねが 2 つの足を寄せる。幅の違いは串が親機の中へ出入りして吸収する。
#  - 足の当たり面は 2 枚ずつの首振りパッド。側面が傾いていても、丸くても、パッドが傾いて当たる。
#  - プッシャーは電池式（bp.py）。線がないので串の溝も、線の長さも要らない。
#
# 座標は bp.py と同じ（押すキーが原点、x: 串の方向、y: 上、z: 手前）。インターホンの前面は z = -1。
# 未検証: ばねの定数と力（15〜30 N は目標値）、首振りパッドの摩擦、串の曲げ、各部の肉厚、市販の角パイプの在庫。
import math
import adsk.core, adsk.fusion
import capsule as C
import bp

T = C.tbox
CY = C.tcyl
ZF = -1.0                  # インターホンの前面
DEPTH = 40.0               # 奥行き（家のインターホンは 40 mm 弱）
DRAFT = 5.0                # 側面の傾き（背面側が広い）。度
TAN = math.tan(math.radians(DRAFT))
XR = 45.0                  # 右の側面（前面の位置）。押すキーから 45 mm
YR = C.Y_RC                # 串の中心 y
ZR0, ZR1 = C.Z_T0, C.Z_T0 + C.RAIL      # 串の z 範囲 1.6 .. 7.6
WMAX = 200.0               # 対応する最大幅（機種データの最大 180 に余裕）
WMIN = 80.0                # 最小幅（VS-MGE20）
ENGAGE = 8.0               # 最大幅のとき、串が筒へ入っている長さ
RAIL_LEN = WMAX + 2 * 10.0 + 2 * ENGAGE     # 236。足の板の外面から外面まで + 両端の差し込み
HOUSING_L = 72.0           # 筒（親機と右の筒）の長さ。最小幅で串が 68 入る
PLATE_IN, PLATE_OUT = 6.0, 10.0          # 足の板の内面・外面（インターホンの側面から）
SPRING_R = 2.5
COL = dict(bp.COL)
COL.update({'rail': (190, 194, 200), 'spring': (200, 160, 60), 'tpu': (240, 140, 50), 'paw': (244, 240, 230)})


def rot90(b):
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.pi / 2, adsk.core.Vector3D.create(0, 0, 1), adsk.core.Point3D.create(0, 0, 0))
    c = C.copyb(b)
    C.tbm.transform(c, m)
    return c


def intercom(W, D=DEPTH):
    """傾いた側面と丸い前縁を持つ箱。幅 W は前面での値。"""
    xl = XR - W
    root = C.design().rootComponent
    occ = C.new_occ(root, 'scratch')
    c = occ.component
    zb = ZF - D
    pl = c.constructionPlanes.createInput()
    pl.setByOffset(c.xYConstructionPlane, adsk.core.ValueInput.createByReal(C.cm(zb)))
    sk = c.sketches.add(c.constructionPlanes.add(pl))
    d = D * TAN
    y0, y1 = -70.0 - d, 80.0 + d
    p0 = sk.modelToSketchSpace(C.P(xl - d, y0, zb))
    p1 = sk.modelToSketchSpace(C.P(XR + d, y1, zb))
    sk.sketchCurves.sketchLines.addTwoPointRectangle(p0, p1)
    ei = c.features.extrudeFeatures.createInput(sk.profiles.item(0), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(adsk.core.ValueInput.createByReal(C.cm(D))),
                        adsk.fusion.ExtentDirections.PositiveExtentDirection, adsk.core.ValueInput.createByReal(-math.radians(DRAFT)))
    ext = c.features.extrudeFeatures.add(ei)
    body = ext.bodies.item(0)
    col = adsk.core.ObjectCollection.create()
    for e in body.edges:
        bb = e.boundingBox
        if (bb.maxPoint.z - bb.minPoint.z) > C.cm(5.0):
            col.add(e)
    fi = c.features.filletFeatures.createInput()
    fi.edgeSetInputs.addConstantRadiusEdgeSet(col, adsk.core.ValueInput.createByReal(C.cm(7.0)), True)
    c.features.filletFeatures.add(fi)
    body = c.bRepBodies.item(0)
    col = adsk.core.ObjectCollection.create()
    for e in body.edges:
        bb = e.boundingBox
        if abs(bb.minPoint.z - C.cm(ZF)) < 1e-4 and abs(bb.maxPoint.z - C.cm(ZF)) < 1e-4:
            col.add(e)
    fi = c.features.filletFeatures.createInput()
    fi.edgeSetInputs.addConstantRadiusEdgeSet(col, adsk.core.ValueInput.createByReal(C.cm(4.0)), True)
    c.features.filletFeatures.add(fi)
    body = c.bRepBodies.item(0)
    out = C.tbm.copy(body)
    occ.deleteMe()
    return out


def intercom_parts(W, D=DEPTH, keys=None):
    xl = XR - W
    out = {'intercom_body': (intercom(W, D), 'intercom')}
    out['intercom_screen'] = (C.rbox(xl + 12, 22.0, ZF, xl + 12 + min(0.35 * W, 60.0), 78.0, ZF + 0.3, 3.0), 'screen')
    act = keys if keys else ((0.0, 0.0),)
    for i, (kx, ky) in enumerate(tuple(act) + ((0.0, -26.0), (-22.0, -26.0))):
        out['key%d' % (i + 1)] = (CY((kx, ky, ZF), (kx, ky, ZF + 0.8), 5.0), 'keyhit' if i < len(act) else 'key')
    return out


def side_x(s, z):
    """側面の x（s=+1 右、-1 左）。前面から奥へ DRAFT 度で広がる。"""
    e = XR if s > 0 else XR - 0.0
    return e, (ZF - z) * TAN


def paw(s, W, D):
    """足 1 個: 板、串の穴、首振りパッド 4 個。奥行き D に合わせて板とパッドの位置・大きさを変える。s=+1 が右、-1 が左。"""
    edge = XR if s > 0 else XR - W
    x_in, x_out = edge + s * PLATE_IN, edge + s * PLATE_OUT
    zmin = ZF - D + 3.0
    plate = C.rbar_x(min(x_in, x_out), max(x_in, x_out), YR - 20, zmin, YR + 20, 10.0, 3.0)
    C.sub(plate, T(min(x_in, x_out) - 1, YR - C.RAIL / 2 - 0.15, ZR0 - 0.15, max(x_in, x_out) + 1, YR + C.RAIL / 2 + 0.15, ZR1 + 0.15))
    out = {'paw_plate_%s' % ('R' if s > 0 else 'L'): (plate, 'paw')}
    r = max(3.0, min(7.0, 0.17 * D))
    n = 0
    for fz in (0.3, 0.7):
        zc = ZF - fz * D
        for yc in (YR - 9.0, YR + 9.0):
            n += 1
            xs = edge + s * (ZF - zc) * TAN
            nrm = (s * math.cos(math.radians(DRAFT)), 0.0, math.sin(math.radians(DRAFT)))
            p0 = (xs, yc, zc)
            p1 = tuple(p0[i] + nrm[i] * 3.0 for i in range(3))
            disc = CY(p0, p1, r)
            C.uni(disc, CY(p1, (x_in + s * 0.5, yc, p1[2]), min(2.2, r * 0.6)))
            out['pad_%s%d' % ('R' if s > 0 else 'L', n)] = (disc, 'tpu')
    return out


def pod(s, W, electronics):
    """筒。s=-1: 左（親機。左の足の外側）、s=+1: 右（空の筒）。串の端が出入りする通り道と、引きばねの部屋を持つ。"""
    edge = XR if s > 0 else XR - W
    xn = edge + s * PLATE_OUT                       # 足の板の外面（筒の近い端）
    t = C.CAP_WALL
    ang = math.pi / 2 if s < 0 else -math.pi / 2
    def place(b):
        m = adsk.core.Matrix3D.create()
        m.setToRotation(ang, adsk.core.Vector3D.create(0, 0, 1), adsk.core.Point3D.create(0, 0, 0))
        c = C.copyb(b)
        C.tbm.transform(c, m)
        return C.moved(c, C.mtx(tx=xn, ty=YR, tz=0.0))
    yc = HOUSING_L - 15.0
    sh = place(C.arch(0.0, yc, 15.0, 0.0, 4.0, 19.8, 150.0, 4.0, 3.5))
    hol = place(C.arch(0.0, yc, 15.0 - t, t, 4.0 - t, 19.8 - t, 150.0 - t, 0.5, 3.5 - t))
    zs = 9.2
    base = C.inter(C.copyb(sh), T(-600, -100, -1, 600, 100, zs))
    cap = C.inter(C.copyb(sh), T(-600, -100, zs, 600, 100, 40))
    xfar = xn + s * (HOUSING_L - t)
    C.sub(base, T(min(xn - s, xfar), YR - C.RAIL / 2 - 0.2, ZR0 - 0.15, max(xn - s, xfar), YR + C.RAIL / 2 + 0.2, ZR1 + 0.15))
    C.sub(cap, hol)
    tag = 'L' if s < 0 else 'R'
    out = {'pod_base_' + tag: (base, 'shell'), 'pod_cap_' + tag: (cap, 'shell')}
    if electronics:
        xc = xn + s * 40.0
        C.sub(cap, T(xc - 5.0, YR - 20, 10.0, xc + 5.0, YR - 9.0, 13.2))                           # USB-C の窓（下）
        out['xiao_bff'] = (T(xc - 8.9, YR - 10.6, 9.6, xc + 8.9, YR + 10.5, 15.6), 'pcb')
        out['speaker'] = (CY((xn + s * 16.0, YR, 10.2), (xn + s * 16.0, YR, 13.8), 10.0), 'servo')
    out['_far'] = xfar
    return out


def rail_and_springs(W, xfl, xfr):
    xc = (XR + (XR - W)) / 2.0
    x0, x1 = xc - RAIL_LEN / 2, xc + RAIL_LEN / 2
    zc = (ZR0 + ZR1) / 2
    out = {'rail_6x6': (C.rail_bar(x0, x1, YR - C.RAIL / 2, ZR0, YR + C.RAIL / 2, ZR1, C.RAIL_R), 'rail')}
    out['spring_L'] = (CY((xfl, YR, zc), (x0, YR, zc), SPRING_R), 'spring')
    out['spring_R'] = (CY((x1, YR, zc), (xfr, YR, zc), SPRING_R), 'spring')
    return out, (x0, x1)


def system(W, D=DEPTH):
    """インターホン幅 W、奥行き D に取り付けた一式。名前 -> (ボディ, 色)。"""
    items = {}
    items.update(intercom_parts(W, D))
    items.update(paw(+1, W, D))
    items.update(paw(-1, W, D))
    left = pod(-1, W, True)
    right = pod(+1, W, False)
    xfl, xfr = left.pop('_far'), right.pop('_far')
    items.update(left)
    items.update(right)
    rs, span = rail_and_springs(W, xfl, xfr)
    items.update(rs)
    return items


def place(root, name, items, dy=0.0):
    occ = C.new_occ(root, name)
    for n, (b, col) in items.items():
        body = C.moved(b, C.mtx(ty=dy)) if dy else C.copyb(b)
        C.add(occ.component, body, n, C.appearance('cl %s %s' % (col, COL[col]), COL[col]))
    return occ
