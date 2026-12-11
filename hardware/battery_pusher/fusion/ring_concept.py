# 説明用の概念図（外形のみ）。壁掛けの VL-MWD505 に、TPU の輪と「指ポッド」2 個を付けた姿。
# 座標: 前面の中心が原点、前面が z = 0、壁が z = -27、y が上。単位 mm（API は cm）。
# 輪: 後ろの箱（155×182、z -27〜-17）の外側に落ちる。前の殻（165×192、z -17〜0）の張り出しが、前へ抜けるのを止める。
# 指ポッド: 輪の下の辺に付き、舌が殻の下面を通って前面へ回り、先端の玉が通話キー・終了キーの上に来る。中身（サーボ・電池・基板）は未設計。
import math
import adsk.core, adsk.fusion

LIB = 'Fusion Appearance Library'


def P(x, y, z=0.0):
    return adsk.core.Point3D.create(x / 10.0, y / 10.0, z / 10.0)


def rrect(sk, cx, cy, w, h, r):
    L, A = sk.sketchCurves.sketchLines, sk.sketchCurves.sketchArcs
    hw, hh = w / 2.0, h / 2.0
    c = [(cx + hw - r, cy + hh - r), (cx - hw + r, cy + hh - r), (cx - hw + r, cy - hh + r), (cx + hw - r, cy - hh + r)]
    rng = [(0, 90), (90, 180), (180, 270), (270, 360)]
    pts = []
    for i in range(4):
        a0, a1 = [math.radians(a) for a in rng[i]]
        x0, y0 = c[i]
        s = P(x0 + r * math.cos(a0), y0 + r * math.sin(a0))
        m = P(x0 + r * math.cos((a0 + a1) / 2), y0 + r * math.sin((a0 + a1) / 2))
        e = P(x0 + r * math.cos(a1), y0 + r * math.sin(a1))
        A.addByThreePoints(s, m, e)
        pts.append((s, e))
    for i in range(4):
        L.addByTwoPoints(pts[i][1], pts[(i + 1) % 4][0])


class B:
    def __init__(self, root):
        self.root = root
        self.ext = root.features.extrudeFeatures

    def plane(self, z):
        pi = self.root.constructionPlanes.createInput()
        pi.setByOffset(self.root.xYConstructionPlane, adsk.core.ValueInput.createByReal(z / 10.0))
        return self.root.constructionPlanes.add(pi)

    def prism(self, name, z0, z1, draw, hole=None):
        """z0〜z1 の柱。draw(sketch) が輪郭を描く。hole(sketch) があれば、内側の輪郭（輪の帯）を使う。"""
        sk = self.root.sketches.add(self.plane(z0))
        draw(sk)
        if hole:
            hole(sk)
        prof = None
        for pr in sk.profiles:
            if hole is None or pr.profileLoops.count == 2:
                prof = pr
        inp = self.ext.createInput(prof, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        inp.setDistanceExtent(False, adsk.core.ValueInput.createByReal((z1 - z0) / 10.0))
        body = self.ext.add(inp).bodies.item(0)
        body.name = name
        return body

    def box(self, name, x0, y0, z0, x1, y1, z1, r=0.0):
        if r > 0:
            return self.prism(name, z0, z1, lambda sk: rrect(sk, (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, r))
        return self.prism(name, z0, z1, lambda sk: sk.sketchCurves.sketchLines.addTwoPointRectangle(P(x0, y0), P(x1, y1)))

    def cyl(self, name, x, y, z0, z1, rad):
        return self.prism(name, z0, z1, lambda sk: sk.sketchCurves.sketchCircles.addByCenterRadius(P(x, y), rad / 10.0))


def run(_context):
    app = adsk.core.Application.get()
    doc = app.activeDocument
    if doc is None or doc.name.replace('*', '').strip() != 'MONBAN_ring_concept':
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        doc.name = 'MONBAN_ring_concept'
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    for i in reversed(range(root.bRepBodies.count)):
        root.bRepBodies.item(i).deleteMe()
    b = B(root)
    W, H, D, SHELL, INSET = 165.0, 192.0, 27.0, 17.0, 5.0
    # 壁
    b.box('wall', -150, -170, -32, 150, 170, -27)
    # 本体: 前の殻と、後ろの箱（段）
    b.box('shell', -W / 2, -H / 2, -SHELL, W / 2, H / 2, 0, 8)
    b.box('rear', -W / 2 + INSET, -H / 2 + INSET, -D, W / 2 - INSET, H / 2 - INSET, -SHELL, 8)
    b.box('screen', -56, 30 - 32, 0, 56, 30 + 32, 0.3, 3)
    b.box('key_talk', -44 - 31, -78 - 13, 0, -44 + 31, -78 + 13, 0.9, 3)
    b.box('key_end', 44 - 31, -78 - 13, 0, 44 + 31, -78 + 13, 0.9, 3)
    # 輪: 後ろの箱の外側。厚み 2、幅（奥行き）8。段の溝（z -27〜-17）に収まる
    t, rw, rh = 2.0, W - 2 * INSET, H - 2 * INSET
    b.prism('ring', -26.0, -18.0,
            lambda sk: rrect(sk, 0, 0, rw + 2 * t, rh + 2 * t, 8 + t),
            lambda sk: rrect(sk, 0, 0, rw, rh, 8.0))
    ybot = -rh / 2 - t                                           # 輪の下の辺の外側（-93）
    # 指ポッド 2 個: 輪の下の辺に付く。幅 36、高さ 20、奥行き 18（中身は未設計）
    for nm, xc in (('pod_talk', -44.0), ('pod_end', 44.0)):
        b.box(nm, xc - 18, ybot - 24, -26.0, xc + 18, -97.0, -8.0, 5.0)          # 本体: 殻の下面の下（y < -97）に収まる
        b.box(nm + '_neck', xc - 10, -97.0, -26.0, xc + 10, ybot, -18.0)           # 輪の下の辺につなぐ首（段の溝 z -26〜-18 の中）
        # 舌: ポッドの前から、殻の下面（y = -96）の下を前へ回り、前面へ立ち上がる
        sy = -H / 2 - 3.5
        b.box(nm + '_tongue_h', xc - 6, sy, -10.0, xc + 6, sy + 3.0, 6.0)
        b.box(nm + '_tongue_v', xc - 6, sy, 3.0, xc + 6, -78.0 + 3.0, 6.0)
        b.cyl(nm + '_tip', xc, -78.0, 0.9, 3.5, 2.5)              # 先端の玉（通話・終了キーの中央の上）
    # 色
    lib = app.materialLibraries.itemByName(LIB)

    def ap(name, src):
        a = des.appearances.itemByName(name)
        return a if a else des.appearances.addByCopy(lib.appearances.itemByName(src), name)

    grey = ap('c_unit', 'Plastic - Matte (Gray)')
    dark = ap('c_screen', 'Plastic - Glossy (Black)') if lib.appearances.itemByName('Plastic - Glossy (Black)') else grey
    yellow = ap('c_ring', 'Plastic - Glossy (Yellow)')
    red = ap('c_key', 'Plastic - Matte (Red)')
    white = ap('c_pod', 'Plastic - Matte (White)') if lib.appearances.itemByName('Plastic - Matte (White)') else grey
    wall = ap('c_wall', 'Plastic - Translucent Matte (Gray)')
    for bd in root.bRepBodies:
        n = bd.name
        bd.appearance = (wall if n == 'wall' else dark if n == 'screen' else red if n.startswith('key') else yellow if n == 'ring'
                         else white if n.startswith('pod') else grey)
    print([bd.name for bd in root.bRepBodies])


def view(app, eye, up=(0, 1, 0), target=(0, 0, 0), scale=None):
    vp = app.activeViewport
    cam = vp.camera
    cam.cameraType = adsk.core.CameraTypes.OrthographicCameraType
    cam.target = P(*target)
    cam.eye = P(*eye)
    cam.upVector = adsk.core.Vector3D.create(*up)
    if scale:
        cam.viewExtents = scale / 10.0
    vp.camera = cam
    vp.refresh()
