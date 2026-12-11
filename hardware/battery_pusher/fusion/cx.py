# MONBAN v16: 概念モデル 3 案（プッシャーは 1 種類・無線・電池式。細い串用のプッシャーをやめる）
#
#  A「二本ばし（前面）」: 同じ断面の棒を左右の足から 1 本ずつ出し、上下に重ねてすれ違わせる。プッシャーのトンネルは 2 本分。
#                          片方だけの区間でも、重なった区間でも同じプッシャーが載り、端から端まで止まらずに動く。
#  B「下のとまり木」    : 二本ばしをインターホンの下面に当てる（前面を横切るものがない）。鳥は棒に止まり、首（縦の棒）で高さを合わせて
#                          キーを押す。キーの高さが機種や列で違っても、同じ鳥で届く。棒が側面のパッドと同じ奥行きにあるので、足のリップが要らない。
#  C「かたつむり」      : 同じ断面のリンクをつないだ串を、丸い親機（かたつむりの殻）に巻き取る。串は 1 本で、どの幅でも同じ。
#
# 概念モデルなので、内部の部品（サーボ・電池・基板）と干渉は未検査。座標: x 右、y 上、z 手前、前面 z = -1、押すキー 1 が原点。
import math
import adsk.core, adsk.fusion
import capsule as C
import cl
import pp

T = C.tbox
CY = C.tcyl
XR, ZF, PIN, POUT = cl.XR, cl.ZF, cl.PLATE_IN, cl.PLATE_OUT
YR, ZC = pp.YRC, pp.ZC
LBAR = 95.0                 # 棒が足の内面から出る長さ（2 本で W 80〜175 を覆う）
INS = 12.0


def intercom(W, H, D, yb):
    """cl.intercom と同じ作り（傾いた側面、丸い縁）で、下端 yb と高さ H を指定する。"""
    xl = XR - W
    root = C.design().rootComponent
    occ = C.new_occ(root, 'scratch')
    c = occ.component
    zb = ZF - D
    pl = c.constructionPlanes.createInput()
    pl.setByOffset(c.xYConstructionPlane, adsk.core.ValueInput.createByReal(C.cm(zb)))
    sk = c.sketches.add(c.constructionPlanes.add(pl))
    d = D * cl.TAN
    p0 = sk.modelToSketchSpace(C.P(xl - d, yb - d, zb))
    p1 = sk.modelToSketchSpace(C.P(XR + d, yb + H + d, zb))
    sk.sketchCurves.sketchLines.addTwoPointRectangle(p0, p1)
    ei = c.features.extrudeFeatures.createInput(sk.profiles.item(0), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(adsk.core.ValueInput.createByReal(C.cm(D))),
                        adsk.fusion.ExtentDirections.PositiveExtentDirection, adsk.core.ValueInput.createByReal(-math.radians(cl.DRAFT)))
    body = c.features.extrudeFeatures.add(ei).bodies.item(0)
    for pick, r in ((lambda bb: (bb.maxPoint.z - bb.minPoint.z) > C.cm(5.0), 7.0),
                    (lambda bb: abs(bb.minPoint.z - C.cm(ZF)) < 1e-4 and abs(bb.maxPoint.z - C.cm(ZF)) < 1e-4, 4.0)):
        col = adsk.core.ObjectCollection.create()
        for e in c.bRepBodies.item(0).edges:
            if pick(e.boundingBox):
                col.add(e)
        fi = c.features.filletFeatures.createInput()
        fi.edgeSetInputs.addConstantRadiusEdgeSet(col, adsk.core.ValueInput.createByReal(C.cm(r)), True)
        c.features.filletFeatures.add(fi)
    out = C.tbm.copy(c.bRepBodies.item(0))
    occ.deleteMe()
    return out


def body_parts(W, H, D, yb, keys):
    xl = XR - W
    out = {'intercom_body': (intercom(W, H, D, yb), 'intercom')}
    out['intercom_screen'] = (C.rbox(xl + 12, yb + 0.48 * H, ZF, xl + 12 + min(0.55 * W, 95.0), yb + H - 14, ZF + 0.3, 3.0), 'screen')
    for i, (kx, ky) in enumerate(keys):
        out['key%d' % (i + 1)] = (CY((kx, ky, ZF), (kx, ky, ZF + 0.8), 5.0), 'keyhit')
    return out


def pads(s, W, D, ys, fz, x_in):
    edge = XR if s > 0 else XR - W
    tag = 'R' if s > 0 else 'L'
    r = max(3.0, min(6.0, 0.2 * D))
    out = {}
    for n, yc in enumerate(ys):
        zc = ZF - fz * D
        xs = edge + s * (ZF - zc) * cl.TAN
        nrm = (s * math.cos(math.radians(cl.DRAFT)), 0.0, math.sin(math.radians(cl.DRAFT)))
        p0 = (xs, yc, zc)
        p1 = tuple(p0[i] + nrm[i] * 3.0 for i in range(3))
        disc = CY(p0, p1, r)
        C.uni(disc, CY(p1, (x_in + s * 0.5, yc, p1[2]), min(2.2, r * 0.6)))
        out['pad_%s%d' % (tag, n + 1)] = (disc, 'tpu')
    return out


def jaw(s, W, D, y0, y1, ztop, lip=None, pad_y=None, fz=0.14):
    """足。lip=(ya, yb, 奥行き) なら前面のリップ付き（A・C）。None ならリップなし（B）。"""
    edge = XR if s > 0 else XR - W
    x_in, x_out = edge + s * PIN, edge + s * POUT
    xa, xb = min(x_in, x_out), max(x_in, x_out)
    tag = 'R' if s > 0 else 'L'
    plate = C.rbar_x(xa, xb, y0, ZF - D + 3.0, y1, ztop, 3.0)
    out = {}
    if lip:
        inner = edge - s * lip[2]
        lx0, lx1 = min(inner, x_out), max(inner, x_out)
        C.uni(plate, C.rbar_x(lx0, lx1, lip[0], -0.6, lip[1], 2.8, 1.2))
        out['lip_pad_' + tag] = (T(min(inner, edge) + 0.5, lip[0] + 0.5, ZF, max(inner, edge) - 0.5, lip[1] - 0.5, -0.6), 'tpu')
    out.update(pads(s, W, D, pad_y or (y0 + 6.0, y1 - 6.0), fz, x_in))
    out['jaw_plate_' + tag] = (plate, 'cream')
    return out


def bars_front():
    """A: 前面の二本ばし。上が左の足から、下が右の足から。"""
    def mk(W):
        xl = XR - W
        u = C.rbar_x(xl - POUT - INS, xl + LBAR, YR + 0.1, ZC - 4.0, YR + 4.3, ZC + 4.0, 1.0)
        lo = C.rbar_x(XR - LBAR, XR + POUT + INS, YR - 4.3, ZC - 4.0, YR - 0.1, ZC + 4.0, 1.0)
        return u, lo
    return mk


def concept_A(W, H, D, yb, keys):
    xl = XR - W
    items = body_parts(W, H, D, yb, keys)
    y0, y1 = max(yb + 2.0, YR - 12.0), YR + 22.0
    for s in (+1, -1):
        items.update(jaw(s, W, D, y0, y1, 13.0, lip=(YR + 6.0, YR + 20.0, 10.0)))
    u, lo = bars_front()(W)
    for k in ('jaw_plate_L', 'jaw_plate_R'):
        C.sub(items[k][0], C.copyb(u), C.copyb(lo))
    items['bar_upper_from_left'] = (u, 'railA')
    items['bar_lower_from_right'] = (lo, 'railB')
    items['pebble_L_main'] = (C.rail_bar(xl - POUT - 36.0, xl - POUT, YR - 16.0, 0.0, YR + 15.0, 22.0, 5.0), 'cream')
    items['pebble_R'] = (C.rail_bar(XR + POUT, XR + POUT + 36.0, YR - 16.0, 0.0, YR + 15.0, 22.0, 5.0), 'cream')
    return items


def bird(kx, ky, yb):
    """B の鳥: 棒をくわえる留め具、首（縦の棒）、体（キーの下に下がる）、くちばし（押す指）。"""
    clip = C.rail_bar(kx - 11.0, kx + 11.0, yb - 11.0, -16.0, yb - 0.3, 3.6, 2.0)
    C.sub(clip, T(kx - 12.0, yb - 8.8, -13.8, kx + 12.0, yb - 0.2, -0.7))            # 棒 2 本の通り道
    neck = C.rbar_x(kx - 4.0, kx + 4.0, yb - 11.0, -0.4, ky - 4.0, 3.6, 1.0)
    body = C.pebble(kx - 13.0, kx + 13.0, ky - 31.0, ky + 7.0, 10.0, 17.0, 60.0, 1.0, 4.5)
    body = C.moved(body, C.mtx(tz=0.2))
    C.sub(body, T(kx - 4.4, ky - 40.0, -1.0, kx + 4.4, ky - 3.6, 4.0))               # 首の通り道（背面の溝）
    C.sub(body, T(kx - 11.3, yb - 11.3, -1.0, kx + 11.3, yb, 3.9))                    # 留め具の逃げ
    beak = CY((kx, ky, ZF), (kx, ky, 0.2), 2.6)
    return {'clip': (clip, 'cream'), 'neck': (neck, 'railA'), 'body': (body, 'cream'), 'beak': (beak, 'tpu')}


def concept_B(W, H, D, yb, keys):
    xl = XR - W
    items = body_parts(W, H, D, yb, keys)
    for s in (+1, -1):
        items.update(jaw(s, W, D, yb - 11.5, yb + 28.0, 1.5, lip=None, pad_y=(yb + 6.0, yb + 22.0), fz=0.45))
    u = C.rbar_x(xl - POUT - INS, xl + LBAR, yb - 8.5, -7.0, yb - 0.5, -1.0, 1.5)
    lo = C.rbar_x(XR - LBAR, XR + POUT + INS, yb - 8.5, -13.5, yb - 0.5, -7.5, 1.5)
    for k in ('jaw_plate_L', 'jaw_plate_R'):
        C.sub(items[k][0], C.copyb(u), C.copyb(lo))
    items['bar_front_from_left'] = (u, 'railA')
    items['bar_back_from_right'] = (lo, 'railB')
    z0 = max(ZF - D + 1.0, -24.0)
    items['pebble_L_main'] = (C.rail_bar(xl - POUT - 36.0, xl - POUT, yb - 22.0, z0, yb + 12.0, 0.5, 5.0), 'cream')
    items['pebble_R'] = (C.rail_bar(XR + POUT, XR + POUT + 36.0, yb - 22.0, z0, yb + 12.0, 0.5, 5.0), 'cream')
    for i, (kx, ky) in enumerate(keys):
        for n, v in bird(kx, ky, yb).items():
            items['bird%d_%s' % (i + 1, n)] = v
    return items


def concept_C(W, H, D, yb, keys):
    xl = XR - W
    items = body_parts(W, H, D, yb, keys)
    y0, y1 = max(yb + 2.0, YR - 12.0), YR + 22.0
    for s in (+1, -1):
        items.update(jaw(s, W, D, y0, y1, 13.0, lip=(YR + 6.0, YR + 20.0, 10.0)))
    chain = None
    x = xl - POUT - 8.0
    while x < XR + POUT + 6.0:
        link = C.rbar_x(x + 0.35, x + 9.65, YR - 4.0, ZC - 4.0, YR + 4.0, ZC + 4.0, 1.6)
        C.uni(link, CY((x + 10.0, YR, ZC - 3.4), (x + 10.0, YR, ZC + 3.4), 1.7))
        if chain is None:
            chain = link
        else:
            C.uni(chain, link)
        x += 10.0
    for k in ('jaw_plate_L', 'jaw_plate_R'):
        C.sub(items[k][0], T(-400, YR - 4.4, ZC - 4.4, 400, YR + 4.4, ZC + 4.4))
    items['link_rail'] = (chain, 'railA')
    cx, cy = xl - POUT - 25.0, YR - 20.0
    shell = CY((cx, cy, 0.0), (cx, cy, 13.0), 24.5)
    C.uni(shell, C.rbar_x(cx, xl - POUT, YR - 6.0, 0.0, YR + 6.0, 13.0, 2.0))
    items['snail_shell'] = (shell, 'cream')
    for i, r in enumerate((19.0, 13.0, 7.0)):
        ring = CY((cx, cy, 13.0), (cx, cy, 13.6), r)
        C.sub(ring, CY((cx, cy, 12.0), (cx, cy, 14.0), r - 1.6))
        items['snail_whorl%d' % (i + 1)] = (ring, 'tpu')
    items['right_body'] = (C.rail_bar(XR + POUT, XR + POUT + 16.0, YR - 9.0, 0.0, YR + 9.0, 12.0, 4.0), 'cream')
    return items
