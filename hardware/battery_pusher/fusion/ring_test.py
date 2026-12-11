# 引き抜き試験用の TPU リング（VIABILITY.md の「リング＋止まり木」の保持だけを確かめる試験片）。
# インターホンの外形（W×H、角 R）を、伸び率 eps で縮めた輪を作る。引き抜き用のつまみ（穴つきの舌）を下に 1 本付ける。
# 単位: mm（Fusion API は cm なので /10 して渡す）。リングは床に寝かせて刷る（輪の面が台と平行、高さ BAND が積層の高さ）。
# 実行: Fusion の MCP から run() を呼ぶか、Scripts and Add-ins から実行する。STL を OUT に書き出す。
import math, os
import adsk.core, adsk.fusion

OUT = '/Users/atsushi/Desktop/projects/hackathon/JPHacks2026/tka_2601/.claude/worktrees/fusion-smooth-design-f57363/hardware/battery_pusher/print/ring_test'
BAND = 8.0            # 輪の幅（インターホンの奥行き方向）
TAB_W, TAB_L, HOLE_D, HOLE_AT = 10.0, 24.0, 5.0, 16.0

# (名前, 輪の内側が当たる外形 W, H, 角 R, 伸び率 eps, 厚み t)
RINGS = [
    ('mge20_e10_t12', 80.0, 123.0, 14.0, 0.10, 1.2),
    ('mge20_e20_t12', 80.0, 123.0, 14.0, 0.20, 1.2),
    ('mge20_e15_t20', 80.0, 123.0, 14.0, 0.15, 2.0),
    ('mwd505rear_e10_t12', 155.0, 182.0, 8.0, 0.10, 1.2),    # 段付きの後ろの箱（殻 165×192 から片側 5 mm 引っ込む。資料値で ±5）
    ('mwd505rear_e20_t12', 155.0, 182.0, 8.0, 0.20, 1.2),
    ('mwd505shell_e10_t12', 165.0, 192.0, 8.0, 0.10, 1.2),   # 殻の側面（段のない所に置いたときの摩擦だけの試験）
]


def P(x, y):
    return adsk.core.Point3D.create(x / 10.0, y / 10.0, 0)


def rrect(sk, w, h, r):
    """原点中心の角丸長方形（線 4、弧 4）。"""
    L, A = sk.sketchCurves.sketchLines, sk.sketchCurves.sketchArcs
    hw, hh = w / 2.0, h / 2.0
    c = [(hw - r, hh - r), (-hw + r, hh - r), (-hw + r, -hh + r), (hw - r, -hh + r)]
    for i in range(4):
        (x0, y0), (x1, y1) = c[i], c[(i + 1) % 4]
        # 辺: 角 i の弧の終点から、次の角の弧の始点まで
        ang = [(0, 90), (90, 180), (180, 270), (270, 360)][i]
        a0, a1 = math.radians(ang[0]), math.radians(ang[1])
        ps = P(x0 + r * math.cos(a0), y0 + r * math.sin(a0))
        pm = P(x0 + r * math.cos((a0 + a1) / 2), y0 + r * math.sin((a0 + a1) / 2))
        pe = P(x0 + r * math.cos(a1), y0 + r * math.sin(a1))
        A.addByThreePoints(ps, pm, pe)
        nx0, ny0 = c[(i + 1) % 4]
        nang = [(0, 90), (90, 180), (180, 270), (270, 360)][(i + 1) % 4]
        L.addByTwoPoints(pe, P(nx0 + r * math.cos(math.radians(nang[0])), ny0 + r * math.sin(math.radians(nang[0]))))


def build(root, name, W, H, rc, eps, t):
    s = 1.0 / (1.0 + eps)
    wi, hi, ri = W * s, H * s, max(2.0, rc * s)         # 輪の内側（縮めた外形）
    wo, ho, ro = wi + 2 * t, hi + 2 * t, ri + t
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    comp = occ.component
    comp.name = 'ring_' + name
    sk = comp.sketches.add(comp.xYConstructionPlane)
    rrect(sk, wo, ho, ro)
    rrect(sk, wi, hi, ri)
    ring = None
    for pr in sk.profiles:                                 # 輪の帯（外輪郭と内輪郭の間）は、ループが 2 本の輪郭
        if pr.profileLoops.count == 2:
            ring = pr
    ext = comp.features.extrudeFeatures
    inp = ext.createInput(ring, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    inp.setDistanceExtent(False, adsk.core.ValueInput.createByReal(BAND / 10.0))
    body = ext.add(inp).bodies.item(0)
    # 引き抜き用の舌: 右辺の中央から外へ（A1 mini の台 180 mm に収めるため横に出す）。根元は輪に重ねる
    sk2 = comp.sketches.add(comp.xYConstructionPlane)
    xr = wo / 2.0
    sk2.sketchCurves.sketchLines.addTwoPointRectangle(P(xr - t * 0.5, -TAB_W / 2), P(xr + TAB_L, TAB_W / 2))
    sk2.sketchCurves.sketchCircles.addByCenterRadius(P(xr + HOLE_AT, 0), HOLE_D / 20.0)
    prof = None
    for pr in sk2.profiles:
        if pr.profileLoops.count == 2:
            prof = pr
    inp2 = ext.createInput(prof, adsk.fusion.FeatureOperations.JoinFeatureOperation)
    inp2.setDistanceExtent(False, adsk.core.ValueInput.createByReal(1.2 / 10.0))     # 舌は 1.2 mm 厚（刷るときは輪と同じ台の上）
    ext.add(inp2)
    return occ, comp.bRepBodies, dict(wo=wo, ho=ho, wi=wi, hi=hi, ri=ri, perimeter_inner=2 * (wi + hi) - (8 - 2 * math.pi) * ri)


def demo(root, x0, y0):
    """説明用（STL には出さない）: 壁に付いた VS-MGE20 の外形（80×123×24.5）に、伸びた輪を壁側（後ろ）にかぶせた姿。"""
    W, H, D, rc = 80.0, 123.0, 24.5, 14.0
    occ, bodies, info = build(root, 'demo_ring_on_mge20', W, H, rc, 0.0, 1.2)
    ext = occ.component.features.extrudeFeatures
    sk = occ.component.sketches.add(occ.component.xYConstructionPlane)
    rrect(sk, W, H, rc)
    inp = ext.createInput(sk.profiles.item(0), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    inp.setDistanceExtent(False, adsk.core.ValueInput.createByReal(D / 10.0))
    ext.add(inp).name = 'unit'
    sk2 = occ.component.sketches.add(occ.component.xYConstructionPlane)
    sk2.sketchCurves.sketchLines.addTwoPointRectangle(P(-70, -90), P(70, 90))
    inp2 = ext.createInput(sk2.profiles.item(0), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    inp2.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-5.0 / 10.0))
    ext.add(inp2).name = 'wall'
    m = adsk.core.Matrix3D.create()
    m.translation = adsk.core.Vector3D.create(x0 / 10.0, y0 / 10.0, 0)
    occ.transform = m


def run(_context):
    app = adsk.core.Application.get()
    doc = app.activeDocument
    if doc is None or doc.name.replace('*', '').strip() != 'MONBAN_ring_test':      # 他のセッションの書類には触れない。自分の書類だけ使い回す
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        doc.name = 'MONBAN_ring_test'
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    for i in reversed(range(root.occurrences.count)):
        root.occurrences.item(i).deleteMe()
    os.makedirs(OUT, exist_ok=True)
    em = des.exportManager
    x = 0.0
    for name, W, H, rc, eps, t in RINGS:
        occ, bodies, info = build(root, name, W, H, rc, eps, t)
        for i in range(bodies.count):
            opt = em.createSTLExportOptions(bodies.item(i), os.path.join(OUT, 'ring_%s.stl' % name))
            opt.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
            em.execute(opt)
        print(name, {k: round(v, 1) for k, v in info.items()})
        m = adsk.core.Matrix3D.create()                      # 見やすいように横に並べる（STL は原点のまま書き出し済み）
        m.translation = adsk.core.Vector3D.create(x / 10.0, 0, 0)
        occ.transform = m
        x += info['wo'] + TAB_L + 20.0
    demo(root, 0.0, -230.0)
    app.activeViewport.fit()
