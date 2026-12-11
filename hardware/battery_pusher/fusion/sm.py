# MONBAN 伸縮串 v7: 左右対称のなめらかな足 + プッシャー 2 個（概念モデル）
#
# 形（v8 のカプセルの言葉を保つ: 丸い、継ぎ目がない、前面がドーム）
#  - 左右の足は同じ大きさのペブル（小石）形。インターホンの側面に平らな背面で当たる。左は XIAO とばねのリール、右はスピーカーを内蔵。
#  - 串は角を大きく丸めた 3 段の入れ子（外形の 20 % の丸み）。プッシャー 2 個は v8 のカプセル（半円＋長方形、前面ドーム）。
#
# 仕組み
#  - 足を寄せる張力は、串の中を通るケーブルと、左のペブルの中の渦巻きばね（定荷重ばね）のリールが負う。ケーブルは串の軸（z = 5.75 mm）、
#    パッドは側面の平らな所（前縁 R4 の奥、z = -5.5〜-16 mm）に当たるので、張力の線とパッドは約 16 mm ずれる。
#    串が両方のペブルにしっかり固定されていれば、足と串は 1 つの C 形の枠になり、このずれのモーメント（T × 16.5 mm）は串の曲げで支えられる
#    （T = 30 N で M = 495 N·mm、串の応力は A 9.8、B 19、C 53 MPa）。串の継ぎ目と穴の遊びで枠が柔らかくなる。
#  - 串は、足を寄せる張力と、キーを押した反力を受ける。プッシャーへは串の外側の通電帯（5V、GND、信号 2 本）から給電する。
#
# 未検証: ばねの力（15〜20 N が目安）、パッドの摩擦、継ぎ目の遊びによる足の傾き（C 段の 90 mm で約 2°）、接点の接触、
#         ペブルの中の配置（位置の確認だけ）、実機の前縁の半径（R4 を仮定）。
import math
import adsk.core, adsk.fusion
import capsule as C
import pb
import tb
import cl

T = C.tbox
CY = C.tcyl
YR = pb.YRC
ZC = pb.ZC
XR = cl.XR
ZF = cl.ZF
TAN = cl.TAN
DRAFT = cl.DRAFT
ZHI = 11.0                       # ペブルの上端（前面より手前）
ZLO_MAX = -15.0
GAP = 2.6                        # ペブルの背面から、前面位置での側面まで（パッドの長さ）
PAD_H = 6.0                      # パッドの幅（y）
PAD_Z0 = -5.5                    # パッドの前の端（前縁 R4 の奥）
INS = 12.0                       # 串がペブルの中へ入る長さ
COL = dict(tb.COL)
COL.update({'pebble': (244, 240, 230), 'tpu': (240, 140, 50), 'ant': (60, 160, 110), 'cord': (235, 90, 160)})


def rot_y(b, ang):
    m = adsk.core.Matrix3D.create()
    m.setToRotation(ang, adsk.core.Vector3D.create(0, 1, 0), adsk.core.Point3D.create(0, 0, 0))
    c = C.copyb(b)
    C.tbm.transform(c, m)
    return c


def x_side(s, edge, z):
    return edge + s * (ZF - z) * TAN


def soft_block(w, l, t, rc, rf, rb):
    """角丸の箱（局所座標: x 幅、y 長さ、z 厚さ。背面が z=0）。縦の角 rc、前の縁 rf、背の縁 rb で丸める。"""
    root = C.design().rootComponent
    occ = C.new_occ(root, 'scratch')
    c = occ.component
    sk = c.sketches.add(c.xYConstructionPlane)
    sk.sketchCurves.sketchLines.addTwoPointRectangle(sk.modelToSketchSpace(C.P(-w / 2, -l / 2, 0)), sk.modelToSketchSpace(C.P(w / 2, l / 2, 0)))
    ext = c.features.extrudeFeatures.addSimple(sk.profiles.item(0), adsk.core.ValueInput.createByReal(C.cm(t)),
                                               adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    def fillet(sel, r):
        body = c.bRepBodies.item(0)
        col = adsk.core.ObjectCollection.create()
        for e in body.edges:
            if sel(e.boundingBox):
                col.add(e)
        fi = c.features.filletFeatures.createInput()
        fi.edgeSetInputs.addConstantRadiusEdgeSet(col, adsk.core.ValueInput.createByReal(C.cm(r)), True)
        c.features.filletFeatures.add(fi)
    fillet(lambda b: (b.maxPoint.z - b.minPoint.z) > C.cm(t) * 0.9, rc)
    fillet(lambda b: abs(b.minPoint.z - C.cm(t)) < 1e-5 and abs(b.maxPoint.z - C.cm(t)) < 1e-5, rf)
    if rb > 0.05:
        fillet(lambda b: abs(b.minPoint.z) < 1e-5 and abs(b.maxPoint.z) < 1e-5, rb)
    out = C.tbm.copy(c.bRepBodies.item(0))
    occ.deleteMe()
    return out


PEB_T = 15.0                     # ペブルの厚さ（x）
PEB_L = 40.0                     # 長さ（y）。FPC アンテナ（37.4 mm）を外面に貼るため 34 から伸ばした
RF = 3.0                         # 外面の縁の丸み（アンテナが貼れる平らな面を広げる）
PEB_YOFF = -13.9                 # ペブルの中心の y（串の中心から）。XIAO とスピーカーを串の下に置くので、串より下へ寄せる


def pebble(s, W, D):
    """足 1 個。s=+1 右（スピーカー）、-1 左（XIAO とばねのリール）。外形は左右とも同じ。"""
    edge = XR if s > 0 else XR - W
    zlo = max(ZLO_MAX, ZF - D + 2.0)
    zc = (zlo + ZHI) / 2.0
    w = ZHI - zlo
    t, ly = PEB_T, PEB_L
    tw = C.CAP_WALL
    xb = edge + s * GAP                                   # ペブルの平らな背面
    ang = math.pi / 2 if s > 0 else -math.pi / 2
    yc0 = YR + PEB_YOFF
    def world(b, dz=0.0):
        r = rot_y(C.moved(b, C.mtx(tz=dz)) if dz else b, ang)
        return C.moved(r, C.mtx(tx=xb, ty=yc0, tz=zc))
    sh = world(soft_block(w, ly, t, 5.0, RF, 2.0))
    hol = world(soft_block(w - 2 * tw, ly - 2 * tw, t - 2 * tw, 5.0 - tw, RF - tw, 0.5), dz=tw)
    xm = xb + s * t * 0.5
    inner = T(min(xb - s, xm), -300, -300, max(xb - s, xm), 300, 300)
    outer = T(min(xm, xb + s * (t + 1)), -300, -300, max(xm, xb + s * (t + 1)), 300, 300)
    base = C.inter(C.copyb(sh), inner)
    cap = C.inter(C.copyb(sh), outer)
    C.sub(base, C.copyb(hol))
    C.sub(cap, C.copyb(hol))
    tag = 'R' if s > 0 else 'L'
    hs = (tb.STAGES[0][1] if s < 0 else tb.STAGES[2][1]) + 2 * tb.ST + (0.5 if s < 0 else 0.3)
    hole = T(min(xb - s, xb + s * (INS + 1)), YR - hs / 2, ZC - hs / 2, max(xb - s, xb + s * (INS + 1)), YR + hs / 2, ZC + hs / 2)
    out = {}
    zp0, zp1 = PAD_Z0, max(-13.5, zlo + 1.5)
    zmid = (zp0 + zp1) / 2.0
    hz = (zp0 - zp1)
    xs = x_side(s, edge, zmid)
    L = abs(xb + s * 1.0 - xs)
    pads = []
    for k, yc in enumerate((YR - 22.0, YR - 3.0)):
        bar = C.rbar_x(min(0.0, s * L), max(0.0, s * L), yc - PAD_H / 2, -hz / 2, yc + PAD_H / 2, hz / 2, 2.2)
        bar = rot_y(bar, -s * math.radians(DRAFT))
        bar = C.moved(bar, C.mtx(tx=xs, tz=zmid))
        pads.append(('pad_%s%d' % (tag, k + 1), bar))
        C.sub(base, T(min(xb - s, xb + s * (tw + 0.2)), yc - PAD_H / 2 - 0.2, zp1 - 0.2, max(xb - s, xb + s * (tw + 0.2)), yc + PAD_H / 2 + 0.2, zp0 + 0.2))
    C.sub(base, hole)
    C.sub(cap, hole)
    out['pebble_base_' + tag] = (base, 'pebble')
    out['pebble_cap_' + tag] = (cap, 'pebble')
    for n, b in pads:
        out[n] = (b, 'tpu')
    info = dict(xb=xb, zlo=zlo, zc=zc)
    if s < 0:
        xq = xb + s * 2.6                                   # XIAO と BFF は、串の下（y 方向）に、背面に寄せて置く
        sth = 9.6                                           # 重ねた厚さ: XIAO 1.25 + 隙間 1.1 + BFF 1.57 + スピーカーのソケット（差した高さ 5.7）
        out['xiao_bff'] = (T(min(xq, xq + s * sth), YR - 25.5, zc - 8.9, max(xq, xq + s * sth), YR - 4.4, zc + 8.9), 'pcb')
        r = 5.0
        xr = xb + s * 7.0
        zt = 0.75                                           # リールの上端（串の下面 1.75 の下）
        out['reel_negator'] = (CY((xr, YR - 2.5, zt - r), (xr, YR + 2.5, zt - r), r), 'spring')
        info['reel_x'] = xr
        info['reel_top'] = zt
        C.sub(cap, T(xq - 5.0, YR - 31.0, zc - 4.5, xq + 5.0, YR - 25.0, zc + 4.5))        # USB-C の窓（下端）
        C.sub(base, T(xq - 5.0, YR - 31.0, zc - 4.5, xq + 5.0, YR - 25.0, zc + 4.5))
        # PDM マイク（LMD3526、約 3.5×2.65×0.9 mm）: XIAO の上に、前面の穴 ø1 の真下
        mxc, myc = xb - 6.5, YR - 10.0
        out['mic_pdm'] = (T(mxc - 1.3, myc - 1.75, 8.1, mxc + 1.3, myc + 1.75, 9.0), 'pcb')
        C.sub(base, CY((mxc, myc, 8.9), (mxc, myc, ZHI + 1.0), 0.5))
        # FPC アンテナ（37.4×17.5 mm）: 外面の浅いくぼみに貼る。足の中には入らない。U.FL から 65 mm のケーブルで出す
        xout = xb + s * t
        ycen = yc0
        C.sub(cap, T(xout - 0.2, ycen - 18.9, zc - 9.05, xout + 0.5, ycen + 18.9, zc + 9.05))
        out['antenna_fpc'] = (T(xout, ycen - 18.7, zc - 8.75, xout + 0.4, ycen + 18.7, zc + 8.75), 'ant')
        za = zc - 4.85
        C.sub(cap, T(xout - 0.2, YR - 4.5, za - 0.9, xout + 1.6, YR - 2.7, za + 0.9))        # ケーブルの通り道
        out['antenna_cable'] = (C.wire([(xq - 0.8, YR - 6.1, za), (xq - 0.8, YR - 3.6, za), (xout + 0.2, YR - 3.6, za)], r=0.35), 'ant')
    else:
        spk_y = YR - 14.5
        out['speaker'] = (CY((xb + s * 2.6, spk_y, zc), (xb + s * 6.2, spk_y, zc), 10.0), 'servo')
        # 音の出口: 前面（z = ZHI）に縦長の窓。小さなスピーカーは声の帯域でほぼ無指向なので、向きより穴までの距離が効く
        px0, px1 = xb + s * 7.6, xb + s * 9.6
        for b in (base, cap):
            C.sub(b, T(min(px0, px1), spk_y - 4.5, zc + 4.0, max(px0, px1), spk_y + 4.5, ZHI + 1.0))
        info['spk_y'] = spk_y
    return out, info


def system(W, D, keys):
    items = {}
    items.update(cl.intercom_parts(W, D, keys=keys))
    L, li = pebble(-1, W, D)
    R, ri = pebble(+1, W, D)
    items.update(L)
    items.update(R)
    ax0 = li['xb'] - INS                     # A の左端は左のペブルの中へ 14 mm（足と串を 1 つの枠にするため長く差す）
    cend = ri['xb'] + INS                    # C の右端も右のペブルの中へ 14 mm
    r, o = tb.rail_span(ax0, cend)
    items.update(r)
    items['cable_inside'] = (C.wire([(li['reel_x'], YR, li['reel_top']), (ax0, YR, ZC), (cend - 1.0, YR, ZC)], r=0.4), 'cable')
    # 音の線: 左の BFF のソケット → 串（A・B・C）の中を通る → 右の足のスピーカー。通電帯は 4 本とも埋まっているので、串の中を通す。
    # 余る長さ（幅 73〜220 mm の伸縮で最大 約 150 mm）は、串の中で曲がって収まる前提。A の中のコイルは、縮めたとき B・C が A の中に入るので置けない。
    xl, zl = li['xb'], li['zc']
    xr_, zr = ri['xb'], ri['zc']
    dz = 0.7                                                   # 引き込みケーブル（串の軸）から少しずらす
    items['speaker_cord'] = (C.wire([(xl - 12.4, YR - 15.0, zl), (xl - 12.6, YR - 7.0, 2.0), (xl - 12.6, YR + dz, ZC),
                                     (ax0 + 1.0, YR + dz, ZC), (cend + 0.5, YR + dz, ZC),
                                     (xr_ + 9.5, YR - 4.0, 3.5), (xr_ + 6.4, YR - 10.0, 3.0)], r=0.25), 'cord')
    return items, o


def place(root, name, items, dy=0.0):
    occ = C.new_occ(root, name)
    for n, (b, col) in items.items():
        body = C.moved(b, C.mtx(ty=dy)) if dy else C.copyb(b)
        C.add(occ.component, body, n, C.appearance('sm %s %s' % (col, COL[col]), COL[col]))
    return occ
