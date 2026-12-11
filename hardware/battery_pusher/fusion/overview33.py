# v33（2026-12-06）: 全体を段差なしでつなぐ。13 機種の全体図。
# 11/24 までの v32 からの変更（ユーザー決定 12/06「機種ごとの長さ」）:
# - 帯 A（下の半円柱、右の翼）と帯 B（上の半円柱、左の翼）の長さを機種ごとに決める。取り付けで閉じきった位置で、
#   A の先は左の根元の端面に、B の先は右の根元の端面に突き当たる。根元から根元まで、帯は丸 1 本（ø11）に見える。
#   合わせ目は、上下の半円柱の間（0.2）と、先の突き当て（0.2）の細い線だけ。
# - 刻みの爪とつまみをやめた（留めは閉じきった位置の爪 1 か所。帯の中に隠す。外し方は翼の裏の穴。overview には描かない）。
# - 回り止めの尾根をやめた。札の向きと位置は、帯 A の配線の窓に、札から差す筒で決める（overview には描かない）。
# - 根元（鞍）のロフトは、丸の端で帯の軸の向きに接する（G1）。翼との境目は G2 のフィレット（半径 4）。
# - 札は帯に沿う穴（すき間 0.15）にし、口を G2 のフィレットで丸めた。円すいの口はやめた。
# - USB の口は翼と同じ白の口金を翼から G2 で生やし、ケーブルはその先から出す。
import json, math
import adsk.core, adsk.fusion

F32 = '/Users/atsushi/Desktop/projects/hackathon/JPHacks2026/tka_2601/.claude/worktrees/fusion-smooth-design-f57363/hardware/battery_pusher/fusion/overview32.py'
g32 = {'__name__': 'ov32_lib'}
exec(compile(open(F32).read(), F32, 'exec'), g32)
G = g32['g']                                       # full32 のライブラリ
tbox, tcyl, sph, uni, sub, rbox, add, app, tbm, cm, P = (G[n] for n in ('tbox', 'tcyl', 'sph', 'uni', 'sub', 'rbox', 'add', 'app', 'tbm', 'cm', 'P'))
inter, rround, rbox_x, _plane = (G[n] for n in ('inter', 'rround', 'rbox_x', '_plane'))
model_params_fixed = g32['model_params_fixed']
G['g']['COL'].update({'sponge': (222, 186, 84), 'part': (240, 238, 230)})     # 刷る部品はすべて同じ色（同じフィラメント）

ZC, R, SG = G['ZC'], G['R'], G['SG']
SEAM = 0.0                                          # 先の突き当て。閉じきった位置で接する（留めの位置）。実物では細い線になる
TUN = 0.15                                          # 札の穴と帯のすき間
# 根元（鞍）の断面。v は丸の端（v=0、側面線から 4.8 内側）から翼の上の足（v=1）までの割合、u は側面線からの距離（翼の側が +）。
# 上面の高さ・幅・下面の高さは、どれも smootherstep（2 階まで連続）でつなぐ。折れ線で補間すると、上面の S 字に折れ目が出た（12/06）。
# 下面は、翼の内側の上の角の丸み（r2.5）に u≈1.5 で斜めに入る。浅い角度で翼の上面に入ると、つなぎのフィレットが遠くまで広がり、
# インターホンの前面にはみ出す（12/06 に確認）。
U_C = -4.8


def _ss(t):
    t = min(1.0, max(0.0, t))
    return t * t * t * (t * (t * 6 - 15) + 10)


def sec_top(v):
    return 11.6 - 11.9 * _ss((v - 0.12) / 0.80)


def sec_ay(v):
    return 5.5 + 3.5 * _ss((v - 0.10) / 0.55) - 7.0 * _ss((v - 0.72) / 0.28)


def sec_bot(u):
    return 0.6 - 1.6 * _ss((u + 1.0) / 5.0)


FAIL = []


def _lerp(tab, x):
    for (x0, y0), (x1, y1) in zip(tab, tab[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return tab[0][1] if x < tab[0][0] else tab[-1][1]


def horn33(edge, d, uf, YR):
    """翼の上の足（側面線から uf）から立ち上がり、側面線の 4.8 内側で ø11 の丸になる 1 本のロフト。丸の端は帯の軸の向きに接する。
    d=+1 は右（翼が +x）、−1 は左。戻り値は（本体、丸の端の x）。"""
    des = adsk.fusion.Design.cast(app.activeProduct)
    occ = des.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component
    lo = c.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    span = uf - U_C
    vs = sorted(set([round(1.0 - i / 16.0, 4) for i in range(16)] + [round((u - U_C) / span, 4) for u in (-2.5, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0)]), reverse=True)
    keep = []
    for v in vs:                                  # 近すぎる断面は、ロフトを波打たせるので間引く
        if v > 0.02 and all(abs(v - k_) > 0.03 for k_ in keep):
            keep.append(v)
    for v in keep:
        u = U_C + v * span
        t_, ay, b_ = sec_top(v), sec_ay(v), sec_bot(u)
        if v >= 0.999:
            b_ = -0.9
        zc_, az = (t_ + b_) / 2.0, (t_ - b_) / 2.0
        x = edge + d * u
        sk = c.sketches.add(_plane(c, x))
        ctr = sk.modelToSketchSpace(P(x, YR, zc_))
        if abs(ay - az) < 0.02:
            sk.sketchCurves.sketchCircles.addByCenterRadius(ctr, cm((ay + az) / 2.0))
        else:
            if ay >= az:
                maj, mnr = sk.modelToSketchSpace(P(x, YR + ay, zc_)), sk.modelToSketchSpace(P(x, YR, zc_ + az))
            else:
                maj, mnr = sk.modelToSketchSpace(P(x, YR, zc_ + az)), sk.modelToSketchSpace(P(x, YR + ay, zc_))
            sk.sketchCurves.sketchEllipses.add(ctr, maj, mnr)
        lo.loftSections.add(sk.profiles.item(0))
    x2 = edge + d * U_C
    s2 = c.sketches.add(_plane(c, x2))
    s2.sketchCurves.sketchCircles.addByCenterRadius(s2.modelToSketchSpace(P(x2, YR, ZC)), cm(R))
    last = lo.loftSections.add(s2.profiles.item(0))
    last.setDirectionEndCondition(adsk.core.ValueInput.createByReal(0.0), adsk.core.ValueInput.createByReal(1.0))
    out = tbm.copy(c.features.loftFeatures.add(lo).bodies.item(0))
    occ.deleteMe()
    return out, x2


def boot33(xc, y0, zc=-6.0):
    """USB の口金。翼の下の端の平らな面（z −9.5〜−2.5）に収まる楕円から、ケーブルの太さ（ø3.4）まで細くなる。"""
    des = adsk.fusion.Design.cast(app.activeProduct)
    occ = des.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component
    lo = c.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    secs = []
    for dy, ax, az in ((1.0, 4.2, 3.2), (0.0, 4.2, 3.2), (-6.0, 2.6, 2.3), (-14.0, 1.7, 1.7)):
        y = y0 + dy
        pi = c.constructionPlanes.createInput()
        pi.setByOffset(c.xZConstructionPlane, adsk.core.ValueInput.createByReal(y / 10.0))
        sk = c.sketches.add(c.constructionPlanes.add(pi))
        ctr = sk.modelToSketchSpace(P(xc, y, zc))
        if ax >= az:
            maj, mnr = sk.modelToSketchSpace(P(xc + ax, y, zc)), sk.modelToSketchSpace(P(xc, y, zc + az))
        else:
            maj, mnr = sk.modelToSketchSpace(P(xc, y, zc + az)), sk.modelToSketchSpace(P(xc + ax, y, zc))
        if abs(ax - az) < 1e-6:
            sk.sketchCurves.sketchCircles.addByCenterRadius(ctr, cm(ax))
        else:
            sk.sketchCurves.sketchEllipses.add(ctr, maj, mnr)
        secs.append(lo.loftSections.add(sk.profiles.item(0)))
    secs[-1].setDirectionEndCondition(adsk.core.ValueInput.createByReal(0.0), adsk.core.ValueInput.createByReal(1.0))
    out = tbm.copy(c.features.loftFeatures.add(lo).bodies.item(0))
    occ.deleteMe()
    return out


def half(x0, x1, YR, upper):
    """帯の半円柱（x0..x1）。upper=True は y > YR+SG、False は y < YR−SG。"""
    cyl = tcyl((min(x0, x1), YR, ZC), (max(x0, x1), YR, ZC), R)
    if upper:
        return inter(cyl, tbox(min(x0, x1) - 1, YR + SG, ZC - 10, max(x0, x1) + 1, YR + 10, ZC + 10))
    return inter(cyl, tbox(min(x0, x1) - 1, YR - 10, ZC - 10, max(x0, x1) + 1, YR - SG, ZC + 10))


def bb(e):
    b = e.boundingBox
    return (b.minPoint.x * 10, b.maxPoint.x * 10, b.minPoint.y * 10, b.maxPoint.y * 10, b.minPoint.z * 10, b.maxPoint.z * 10)


def fillet(c, body, pred, radii, tag, g2=True):
    edges = [e for e in body.edges if pred(bb(e), e)]
    if not edges:
        FAIL.append((tag, 'no edge'))
        return None
    for r in radii:
        for gg in ((True, False) if g2 else (False,)):
            col = adsk.core.ObjectCollection.create()
            for e in edges:
                col.add(e)
            fi = c.features.filletFeatures.createInput()
            fi.edgeSetInputs.addConstantRadiusEdgeSet(col, adsk.core.ValueInput.createByReal(cm(r)), True)
            fi.isG2 = gg
            try:
                c.features.filletFeatures.add(fi)
                if r != radii[0] or (g2 and not gg):
                    FAIL.append((tag, 'r%.1f G2=%s' % (r, gg)))
                return (r, gg, len(edges))
            except Exception:
                pass
    FAIL.append((tag, 'failed'))
    return None


def make_model(des, root, m, ox, oy):
    W, H, D, SH, INS, YR = m['W'], m['H'], m['D'], m['SH'], m['INS'], m['YR']
    XL, XR, YB = -W / 2, W / 2, -H / 2
    XC_OFF, XC_OFF_R = G['XC_OFF'], G['XC_OFF_R']
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component
    c.name = 'ov33_' + m['id']
    info = {}
    # ---- インターホン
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
    # ---- 翼と、側面の面（TPU、または斜めの側面の楔のスポンジ）
    y0, y1 = m['wing_y']
    wings = {}
    for sd, tg in ((-1, 'L'), (1, 'R')):
        edge = XL if sd < 0 else XR
        xa, xb = sorted((edge + sd * G['LINER'], edge + sd * (G['LINER'] + (G['WING_WR'] if sd > 0 else G['WING_W']))))
        wings[tg] = rround(xa, y0, -12.0, xb, (y1 + 3.2) if sd > 0 else y1, 0.0, 2.5, 11.9)
        la, lb = sorted((edge, edge + sd * G['LINER']))
        if sd in cutb:
            lw = tbox(min(edge - sd * 12.0, edge + sd * G['LINER']), y0 + 13.0, -9.4, max(edge - sd * 12.0, edge + sd * G['LINER']), y1 - 13.0, -2.6)
            inter(lw, tbm.copy(cutb[sd]))
            add(c, des, lw, 'sponge_wedge_' + tg, 'sponge')
        else:
            add(c, des, rbox_x(la, lb, y0 + 13.0, y1 - 13.0, -9.4, -2.6, 3.4), 'liner_' + tg, 'padtpu')
    XCR, XCL = XR + XC_OFF_R, XL - XC_OFF
    kR = (18.0 + XC_OFF_R - XC_OFF) / 18.0
    # ---- 右（親機）: 翼 + 根元 + 帯 A（下の半円柱）。A の先は左の根元の端面（xsL）に突き当たる
    hornR, xsR = horn33(XR, 1, XC_OFF_R + 8.3 * kR, YR)          # 足は v32 と同じ位置（右 28.1、左 21.5）
    hornL, xsL = horn33(XL, -1, XC_OFF + 8.3, YR)
    info['xsR'], info['xsL'] = round(xsR - XR, 2), round(xsL - XL, 2)
    A = half(xsL + SEAM, xsR + 0.5, YR, upper=False)
    wR = uni(wings['R'], hornR, A)
    boot = boot33(XCR, y0)                                                        # 口金（白、翼の一部）
    uni(wR, boot)
    bR = add(c, des, wR, 'right_wing_rootA_bandA', 'part')
    # ---- 左: 翼 + 根元 + 帯 B（上の半円柱）。B の先は右の根元の端面（xsR）に突き当たる
    B = half(xsL - 0.5, xsR - SEAM, YR, upper=True)
    wL = uni(wings['L'], hornL, B)
    bL = add(c, des, wL, 'left_wing_rootB_bandB', 'part')
    # ケーブル（口金の先から）
    zt = -6.0
    cab = tcyl((XCR, y0 - 14.0, zt), (XCR, y0 - 45.0, zt), 1.7)
    add(c, des, cab, 'usb_cable', 'cable')
    # ---- 札（帯に沿う穴）
    peb = []
    for i, (px, reach) in enumerate(m['pushers']):
        fy = YR - reach
        p = rround(px - 14.0, fy - 11.7, 2.1, px + 14.0, YR + 7.5, 15.9, 3.0, 7.0)
        sub(p, tcyl((px - 20, YR, ZC), (px + 20, YR, ZC), R + TUN))
        peb.append((add(c, des, p, 'pusher%d' % i, 'part'), px))
    # ---- 面のつなぎ（G2 フィレット）
    for body_, sd, xw0, xw1 in ((bR, 1, XR + 1.2, XR + 1.2 + G['WING_WR']), (bL, -1, XL - 1.2 - G['WING_W'], XL - 1.2)):
        tag = 'R' if sd > 0 else 'L'
        info['fillet_root_' + tag] = fillet(c, body_, lambda b, e, xw0=xw0, xw1=xw1: b[4] > -2.7 and b[5] < 0.3 and b[0] > xw0 - 0.05 and b[1] < xw1 and b[2] > YR - 14 and b[3] < YR + 14,
                                           (2.5, 2.0, 1.5), m['id'] + ':root_' + tag)
    info['fillet_boot'] = fillet(c, bR, lambda b, e: b[2] > y0 - 0.5 and b[3] < y0 + 1.5 and b[0] > XCR - 8 and b[1] < XCR + 8, (2.0, 1.5, 1.0), m['id'] + ':boot')
    for pb, px in peb:
        info['fillet_peb'] = fillet(c, pb, lambda b, e, px=px: (abs(b[0] - (px - 14.0)) < 0.3 and abs(b[1] - (px - 14.0)) < 0.3) or (abs(b[0] - (px + 14.0)) < 0.3 and abs(b[1] - (px + 14.0)) < 0.3),
                                    (1.5, 1.2, 0.8), m['id'] + ':pusher_mouth')
    mt = adsk.core.Matrix3D.create()
    if m['rot']:
        mt.setToRotation(math.pi, adsk.core.Vector3D.create(0, 0, 1), adsk.core.Point3D.create(0, 0, 0))
    tr = adsk.core.Matrix3D.create()
    tr.translation = adsk.core.Vector3D.create(ox / 10.0, oy / 10.0, 0)
    mt.transformBy(tr)
    occ.transform = mt
    info['LA'] = round(XR - (xsL + SEAM), 1)
    info['LB'] = round((xsR - SEAM) - XL, 1)
    return occ, info


def interf(c, des):
    col = adsk.core.ObjectCollection.create()
    for b in c.bRepBodies:
        col.add(b)
    inp = des.createInterferenceInput(col)
    inp.areCoincidentFacesInterference = False
    res = des.analyzeInterference(inp)
    return [(r.entityOne.name, r.entityTwo.name, round(r.interferenceBody.volume * 1000, 3)) for r in res]


DOCN = 'MONBAN_overview_v33'


def build_overview(ids, ncol=3, dx=300.0, dy=290.0, check=True):
    del FAIL[:]
    doc = app.activeDocument
    if doc is None or doc.name.replace('*', '').strip() != DOCN:
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        doc.name = DOCN
    des = adsk.fusion.Design.cast(app.activeProduct)
    des.designType = adsk.fusion.DesignTypes.DirectDesignType
    root = des.rootComponent
    for i in reversed(range(root.occurrences.count)):
        root.occurrences.item(i).deleteMe()
    out = []
    for n, mid in enumerate(ids):
        m = model_params_fixed(mid)
        if m is None:
            out.append(dict(id=mid, ok=False, why='no place'))
            continue
        occ, info = make_model(des, root, m, (n % ncol) * dx, -(n // ncol) * dy)
        info.update(id=mid, W=m['W'], rot=m['rot'], YR=m['YR'])
        if check:
            info['interference'] = interf(occ.component, des)
        out.append(info)
    return out, list(FAIL), doc
