# 【不採用】置き台 v1。見た目が許容されず、2026-11-20 に子機の置き台をやめた。記録として残す。
# 置き台（子機 4 機種）の Fusion モデル。配置は calc/stand_geom.py。
# 台の板 + 充電台の枠 + 2 本の脚（球と線）+ 橋（レーン 5×10）+ 札（外形のみ 28×62×13.3）+ 子機（外形・キー）。
# 実行: fusion_mcp_execute の script から  exec(open(.../stand.py).read())  のあと  build_all()
import math, sys, os
import adsk.core, adsk.fusion

CALC = '/Users/atsushi/Desktop/projects/hackathon/JPHacks2026/tka_2601/.claude/worktrees/fusion-smooth-design-f57363/hardware/battery_pusher/calc'
if CALC not in sys.path:
    sys.path.insert(0, CALC)
import importlib
import stand_geom as G
importlib.reload(G)

app = adsk.core.Application.get()
tbm = adsk.fusion.TemporaryBRepManager.get()
UNION, DIFF = adsk.fusion.BooleanTypes.UnionBooleanType, adsk.fusion.BooleanTypes.DifferenceBooleanType
DOCN = 'MONBAN_stand_v1'
COL = dict(plate=(236, 236, 232), leg=(244, 244, 240), lane=(244, 244, 240), runner=(250, 250, 250), handset=(70, 74, 82),
           screen=(30, 32, 36), key=(205, 80, 60), keyhit=(235, 120, 40), cradle=(150, 152, 158), pad=(255, 140, 0), ball=(244, 244, 240))


def cm(v):
    return v / 10.0


def P(x, y, z):
    return adsk.core.Point3D.create(cm(x), cm(y), cm(z))


def V(x, y, z):
    return adsk.core.Vector3D.create(x, y, z)


def tbox(x0, y0, z0, x1, y1, z1):
    xa, xb = sorted((x0, x1)); ya, yb = sorted((y0, y1)); za, zb = sorted((z0, z1))
    o = adsk.core.OrientedBoundingBox3D.create(P((xa + xb) / 2, (ya + yb) / 2, (za + zb) / 2), V(1, 0, 0), V(0, 1, 0), cm(xb - xa), cm(yb - ya), cm(zb - za))
    return tbm.createBox(o)


def tcyl(p1, p2, r):
    return tbm.createCylinderOrCone(P(*p1), cm(r), P(*p2), cm(r))


def sph(c, r):
    return tbm.createSphere(P(*c), cm(r))


def uni(a, *bs):
    for b in bs:
        tbm.booleanOperation(a, b, UNION)
    return a


def sub(a, *bs):
    for b in bs:
        tbm.booleanOperation(a, b, DIFF)
    return a


def rbox(x0, y0, z0, x1, y1, z1, r):
    b = uni(tbox(x0 + r, y0, z0, x1 - r, y1, z1), tbox(x0, y0 + r, z0, x1, y1 - r, z1))
    for cx in (x0 + r, x1 - r):
        for cy in (y0 + r, y1 - r):
            uni(b, tcyl((cx, cy, z0), (cx, cy, z1), r))
    return b


def rbox_y(x0, z0, x1, z1, y0, y1, r):
    """Y 方向に立つ角丸の箱（上から見て角丸）。"""
    b = uni(tbox(x0 + r, y0, z0, x1 - r, y1, z1), tbox(x0, y0, z0 + r, x1, y1, z1 - r))
    for cx in (x0 + r, x1 - r):
        for cz in (z0 + r, z1 - r):
            uni(b, tcyl((cx, y0, cz), (cx, y1, cz), r))
    return b


def rotz(b, ang, cx, cy):
    m = adsk.core.Matrix3D.create()
    m.setToRotation(ang, V(0, 0, 1), P(cx, cy, 0))
    tbm.transform(b, m)
    return b


def to_world_b(b, tau, yoff, zoff):
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(-tau), V(1, 0, 0), P(0, 0, 0))
    m.translation = V(0, cm(yoff), cm(zoff))
    tbm.transform(b, m)
    return b


def appr(des, name, rgb):
    a = des.appearances.itemByName(name)
    if a:
        return a
    lib = app.materialLibraries.itemByName('Fusion Appearance Library')
    base = lib.appearances.itemByName('Plastic - Matte (White)') or lib.appearances.item(0)
    a = des.appearances.addByCopy(base, name)
    for i in range(a.appearanceProperties.count):
        pr = a.appearanceProperties.item(i)
        if pr.name == 'Color' and adsk.core.ColorProperty.cast(pr):
            adsk.core.ColorProperty.cast(pr).value = adsk.core.Color.create(rgb[0], rgb[1], rgb[2], 255)
    return a


def add(comp, des, temp, name, col):
    body = comp.bRepBodies.add(temp)
    body.name = name
    body.appearance = appr(des, 'stand_' + col, COL[col])
    return body


def build(des, root, key, dx=0.0, tau=15.0, with_runner_at='talk'):
    r = G.layout(key, tau)
    W, H, D = r['W'], r['H'], r['D']
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    comp = occ.component
    comp.name = 'stand_' + key
    yoff, zoff = r['yoff'], r['zoff']
    s = G.DATA[key]
    # ---- 子機（子機座標で作って、傾けて置く）
    hs = rbox(-W / 2, -H / 2, -D, W / 2, H / 2, 0, float(s.get('rc', 10)))
    hs_w = to_world_b(hs, tau, yoff, zoff)
    hs_cut = tbm.copy(hs_w)
    add(comp, des, hs_w, 'handset', 'handset')
    sc = s.get('screen')
    if sc:
        add(comp, des, to_world_b(rbox(sc[0] - sc[2] / 2, sc[1] - sc[3] / 2, 0, sc[0] + sc[2] / 2, sc[1] + sc[3] / 2, 0.3, 3.0), tau, yoff, zoff), 'screen', 'screen')
    for i, b in enumerate(s['buttons']):
        if b['role'] not in ('talk', 'end'):
            continue
        hu = b.get('h_up') or 1.6
        x, y = b['cx'], b['cy']
        if b.get('shape') == 'round':
            kb = tcyl((x, y, 0), (x, y, hu), b['w'] / 2)
        else:
            kb = rbox(x - b['w'] / 2, y - b['h'] / 2, 0, x + b['w'] / 2, y + b['h'] / 2, hu, max(0.3, min(3.0, b['h'] / 2 - 0.2)))
        add(comp, des, to_world_b(kb, tau, yoff, zoff), 'key_' + b['role'], 'keyhit')
    # ---- 橋（レーン 5×10）。キー列に平行、間隔 d。両端は球
    (ax, ay), (bx, by) = r['ends']
    zl0, zl1 = G.LANE_Z0, G.LANE_Z0 + G.LANE_H
    ln = math.hypot(bx - ax, by - ay)
    ang = math.atan2(by - ay, bx - ax)
    lane = rbox(-ln / 2, -G.LANE_W / 2, zl0, ln / 2, G.LANE_W / 2, zl1, 2.0)
    rotz(lane, ang, 0, 0)
    mv = adsk.core.Matrix3D.create()
    mv.translation = V(cm((ax + bx) / 2), cm((ay + by) / 2), 0)
    tbm.transform(lane, mv)
    add(comp, des, to_world_b(lane, tau, yoff, zoff), 'lane_bridge', 'lane')
    # ---- 札（外形だけ）。キー列から w 向きに -17〜+45、幅 28。橋の通り道は下から切る。止まる位置は talk
    kx, ky = (r['kt'] if with_runner_at == 'talk' else r['ke'])
    ux, uy = r['u']
    wx, wy = r['w']
    a0, a1 = G.RUN_RANGE
    sg = 1.0 if ux * wy - uy * wx > 0 else -1.0                   # 局所 y が w と同じ向き（+1）か逆（-1）か
    ya, yb = sorted((sg * a0, sg * a1))
    dc = sg * r['d']
    run = rbox(-G.RUN_HALF, ya, 2.1, G.RUN_HALF, yb, 15.4, 4.0)
    sub(run, tbox(-G.RUN_HALF - 1, dc - G.LANE_W / 2 - 0.3, 0, G.RUN_HALF + 1, dc + G.LANE_W / 2 + 0.3, zl1 + 0.3))
    rotz(run, math.atan2(uy, ux), 0, 0)
    mv2 = adsk.core.Matrix3D.create()
    mv2.translation = V(cm(kx), cm(ky), 0)
    tbm.transform(run, mv2)
    add(comp, des, to_world_b(run, tau, yoff, zoff), 'runner', 'runner')
    # 指（キーの上まで）
    fin = tcyl((kx, ky, 1.7), (kx, ky, 3.0), 2.5)
    add(comp, des, to_world_b(fin, tau, yoff, zoff), 'finger', 'keyhit')
    # ---- 充電台の枠（資料値。他 3 機種は仮）と、台の板
    c = r['cradle']
    cr = rbox_y(c['x0'], c['z0'], c['x1'], c['z1'], c['y0'], c['y1'], 6.0)
    sub(cr, hs_cut)
    add(comp, des, cr, 'cradle' + ('' if c['known'] else '_assumed'), 'cradle')
    feet = [lg['foot'] for lg in r['legs']]
    px0 = min([c['x0']] + [f[0] for f in feet]) - 14
    px1 = max([c['x1']] + [f[0] for f in feet]) + 14
    pz0 = min([c['z0']] + [f[1] for f in feet]) - 14
    pz1 = max([c['z1']] + [f[1] for f in feet]) + 14
    plate = rbox_y(px0, pz0, px1, pz1, -5.0, 0.0, 12.0)
    rim = rbox_y(c['x0'] - 4, c['z0'] - 4, c['x1'] + 4, c['z1'] + 4, 0.0, 3.0, 8.0)
    sub(rim, rbox_y(c['x0'] - 0.8, c['z0'] - 0.8, c['x1'] + 0.8, c['z1'] + 0.8, -1.0, 4.0, 6.0))
    uni(plate, rim)
    add(comp, des, plate, 'plate', 'plate')
    # ---- 脚（線）と玉
    for i, lg in enumerate(r['legs']):
        pts = list(lg['path_w']) + [(lg['path_w'][-1][0], 0.0, lg['path_w'][-1][2])]
        body = None
        for p, q in zip(pts, pts[1:]):
            seg = tcyl(p, q, G.LEG_R)
            body = seg if body is None else uni(body, seg)
        for p in pts[:-1]:
            uni(body, sph(p, G.BALL_R if p is pts[0] else G.LEG_R))
        uni(body, tcyl((pts[-1][0], 0.0, pts[-1][2]), (pts[-1][0], 3.0, pts[-1][2]), 7.0))
        add(comp, des, body, 'leg%d' % (i + 1), 'leg')
    m = adsk.core.Matrix3D.create()
    m.translation = V(cm(dx), 0, 0)
    occ.transform = m
    return occ, r


def build_all(keys=None, tau=15.0):
    doc = app.activeDocument
    if doc is None or doc.name.replace('*', '').strip() != DOCN:
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        doc.name = DOCN
    des = adsk.fusion.Design.cast(app.activeProduct)
    if des.designType != adsk.fusion.DesignTypes.DirectDesignType:
        des.designType = adsk.fusion.DesignTypes.DirectDesignType
    root = des.rootComponent
    for i in reversed(range(root.occurrences.count)):
        root.occurrences.item(i).deleteMe()
    x = 0.0
    out = {}
    for k in (keys or G.HANDSETS):
        occ, r = build(des, root, k, x, tau)
        out[k] = (round(r['span']), r['ok'])
        x += 190.0
    app.activeViewport.fit()
    return out


def run(_context):
    print(build_all())
