# MONBAN 印刷だけの串 v10: 串は 1 本の中空の樹脂管。インターホンの幅ごとに長さを変えて印刷する（伸縮しない）。
#
# 考え方
#  - 串（8×8 mm、肉厚 1.2、角 R2.0）は全長が同じ断面なので、段差がない。プッシャーは窓の長さ（±4 mm）の範囲で動かせる。
#  - 左の足: 串を 12 mm 差し込んで固定（足の中に樹脂の筒がある）。XIAO、BFF、PDM マイク、定荷重ばねのリールを内蔵し、外面に FPC アンテナを貼る。
#  - 右の足: 串が 8 mm 入る止まり穴（深さ 12 mm、奥は壁）を滑る。足の中のケーブルが、串の中を通って右の足の奥の壁につながり、
#    左のリールが右の足を左へ引く（足を寄せる力）。幅の誤差（-2 〜 +4 mm）はここで吸収する。スピーカーを内蔵。
#  - 線は全部、串の中: プッシャー 2 個のサーボの線（各 3 本）、スピーカーの線（2 本）、引き込みケーブル。見える導体も、段差もない。
#  - 串の長さ = 幅 W + 26.2 mm。A1 mini の平らな印刷は 180 mm まで（W 約 150 mm）。それ以上は斜めに置くか、2 本をつなぐ。
#
# 未検証: 串のたわみ（PETG で中央 約 2 mm）、足と串の筒の遊び、ばねの力、線の通し方、パッドの摩擦、Wi-Fi、音が穴に届く距離。
import math
import adsk.core, adsk.fusion
import capsule as C
import cl
import pp
import sm

T = C.tbox
CY = C.tcyl
YR = pp.YRC
ZC = pp.ZC
RAIL = pp.RAIL
XR, ZF, TAN, DRAFT = cl.XR, cl.ZF, cl.TAN, cl.DRAFT
ZHI, ZLO_MAX, GAP, PAD_H, PAD_Z0 = 11.0, -15.0, 2.6, 6.0, -5.5
PEB_T, PEB_L, PEB_YOFF, RF = 17.0, 40.0, -13.9, 3.0
INS_L = 12.0                      # 左の足へ入る長さ
BORE_R = 12.0                     # 右の足の止まり穴の深さ
INS_R = 8.0                       # 右の足へ入る長さ（基準）
SLEEVE = RAIL + 0.1 + 2 * 1.2     # 足の中の樹脂の筒の外形
COL = dict(cl.COL)
COL.update({'pebble': (244, 240, 230), 'tpu': (240, 140, 50), 'ant': (60, 160, 110), 'cord': (235, 90, 160), 'rail': (235, 232, 225),
            'cable': (225, 70, 60), 'wire1': (235, 190, 40), 'wire2': (70, 140, 230)})
for _k, _v in pp.COL.items():
    COL.setdefault(_k, _v)


def pebble(s, W, D):
    """足 1 個。s=+1 右（スピーカー、滑る穴）、-1 左（XIAO、リール、串を固定）。外形は左右とも同じ（17×40×26 mm）。"""
    edge = XR if s > 0 else XR - W
    zlo = max(ZLO_MAX, ZF - D + 2.0)
    zc = (zlo + ZHI) / 2.0
    w = ZHI - zlo
    t, ly = PEB_T, PEB_L
    tw = C.CAP_WALL
    xb = edge + s * GAP
    ang = math.pi / 2 if s > 0 else -math.pi / 2
    yc0 = YR + PEB_YOFF
    def world(b, dz=0.0):
        r = sm.rot_y(C.moved(b, C.mtx(tz=dz)) if dz else b, ang)
        return C.moved(r, C.mtx(tx=xb, ty=yc0, tz=zc))
    sh = world(sm.soft_block(w, ly, t, 5.0, RF, 2.0))
    hol = world(sm.soft_block(w - 2 * tw, ly - 2 * tw, t - 2 * tw, 5.0 - tw, RF - tw, 0.5), dz=tw)
    xm = xb + s * t * 0.5
    inner = T(min(xb - s, xm), -300, -300, max(xb - s, xm), 300, 300)
    outer = T(min(xm, xb + s * (t + 1)), -300, -300, max(xm, xb + s * (t + 1)), 300, 300)
    base = C.inter(C.copyb(sh), inner)
    cap = C.inter(C.copyb(sh), outer)
    C.sub(base, C.copyb(hol))
    C.sub(cap, C.copyb(hol))
    # 串を受ける樹脂の筒（左は通し穴、右は止まり穴）。足の殻の背面の壁から生えて、串の曲げを受ける
    dep = INS_L if s < 0 else BORE_R + 1.2
    sleeve = C.rbar_x(min(xb, xb + s * dep), max(xb, xb + s * dep), YR - SLEEVE / 2, ZC - SLEEVE / 2, YR + SLEEVE / 2, ZC + SLEEVE / 2, 2.5)
    C.uni(base, C.inter(C.copyb(sleeve), C.copyb(inner)))
    C.uni(cap, C.inter(C.copyb(sleeve), C.copyb(outer)))
    hs = RAIL + (0.1 if s < 0 else 0.3)
    hd = (INS_L + 1.0) if s < 0 else BORE_R
    hole = T(min(xb - s, xb + s * hd), YR - hs / 2, ZC - hs / 2, max(xb - s, xb + s * hd), YR + hs / 2, ZC + hs / 2)
    C.sub(base, hole)
    C.sub(cap, hole)
    tag = 'R' if s > 0 else 'L'
    out = {}
    zp0, zp1 = PAD_Z0, max(-13.5, zlo + 1.5)
    zmid = (zp0 + zp1) / 2.0
    hz = (zp0 - zp1)
    xs = sm.x_side(s, edge, zmid)
    L = abs(xb + s * 1.0 - xs)
    pads = []
    for k, yc in enumerate((YR - 22.0, YR - 3.0)):
        bar = C.rbar_x(min(0.0, s * L), max(0.0, s * L), yc - PAD_H / 2, -hz / 2, yc + PAD_H / 2, hz / 2, 2.2)
        bar = sm.rot_y(bar, -s * math.radians(DRAFT))
        bar = C.moved(bar, C.mtx(tx=xs, tz=zmid))
        pads.append(('pad_%s%d' % (tag, k + 1), bar))
        C.sub(base, T(min(xb - s, xb + s * (tw + 0.2)), yc - PAD_H / 2 - 0.2, zp1 - 0.2, max(xb - s, xb + s * (tw + 0.2)), yc + PAD_H / 2 + 0.2, zp0 + 0.2))
    info = dict(xb=xb, zlo=zlo, zc=zc)
    if s < 0:
        xq = xb + s * 2.6
        sth = 9.6                                           # 重ねた厚さ: XIAO 1.25 + 隙間 1.1 + BFF 1.57 + スピーカーのソケット（差した高さ 5.7）
        ys0, ys1 = YR - 31.7, YR - 10.6                     # XIAO+BFF の y 範囲（USB-C を足の下の端の窓へ向ける）
        out['xiao_bff'] = (T(min(xq, xq + s * sth), ys0, zc - 8.9, max(xq, xq + s * sth), ys1, zc + 8.9), 'pcb')
        xr = xb + s * 7.0
        zt = -0.1                                           # リールの上端（串の筒の下面 0.6 の下）
        out['reel_negator'] = (CY((xr, YR - 2.5, zt - 5.0), (xr, YR + 2.5, zt - 5.0), 5.0), 'spring')
        info.update(reel_x=xr, reel_top=zt, stack_face=xq + s * sth, ys0=ys0, ys1=ys1)
        for b in (base, cap):
            C.sub(b, T(xq - 5.0, YR - 36.0, zc - 4.5, xq + 5.0, ys0 + 0.5, zc + 4.5))              # USB-C の窓（下の端の壁を抜く）
        mxc, myc = xb - 6.5, YR - 18.0                      # PDM マイク（LMD3526 約 3.5×2.65×0.9 mm）: XIAO の上、前面の ø1 の穴の下
        out['mic_pdm'] = (T(mxc - 1.3, myc - 1.75, 8.1, mxc + 1.3, myc + 1.75, 9.0), 'pcb')
        C.sub(base, CY((mxc, myc, 8.9), (mxc, myc, ZHI + 1.0), 0.5))
        xout = xb + s * t                                   # FPC アンテナ（37.4×17.5 mm）: 外面のくぼみに貼る
        C.sub(cap, T(xout - 0.2, yc0 - 18.9, zc - 9.05, xout + 0.5, yc0 + 18.9, zc + 9.05))
        out['antenna_fpc'] = (T(xout, yc0 - 18.7, zc - 8.75, xout + 0.4, yc0 + 18.7, zc + 8.75), 'ant')
        za, yu = zc - 4.85, YR - 8.0
        C.sub(cap, T(xout - 0.2, yu - 0.9, za - 0.9, xout + 1.6, yu + 0.9, za + 0.9))
        out['antenna_cable'] = (C.wire([(xq - 0.8, ys1 - 1.7, za), (xq - 0.8, yu, za), (xout + 0.2, yu, za)], r=0.35), 'ant')
    else:
        spk_y = YR - 16.5
        out['speaker'] = (CY((xb + s * 2.6, spk_y, zc), (xb + s * 6.2, spk_y, zc), 10.0), 'servo')
        px0, px1 = xb + s * 7.6, xb + s * 9.6                # 音の出口: 前面の縦長の窓
        for b in (base, cap):
            C.sub(b, T(min(px0, px1), spk_y - 4.5, zc + 4.0, max(px0, px1), spk_y + 4.5, ZHI + 1.0))
        for b in (base, cap):                                # スピーカーの線が筒の止まり穴から出る窓（筒の下の壁）
            C.sub(b, T(xb + 8.5, YR - 5.6, ZC - 1.4, xb + 12.0, YR - 2.0, ZC + 1.4))
        info['spk_y'] = spk_y
    out['pebble_base_' + tag] = (base, 'pebble')
    out['pebble_cap_' + tag] = (cap, 'pebble')
    for n, b in pads:
        out[n] = (b, 'tpu')
    return out, info


def rail_tube(ax0, cend, slit):
    """中空の串。上の面（+y）の壁の中央に、幅 3 mm の通しスリット。プッシャーの線はどこからでも入れる。
    端の 12 mm（足の筒の中）は閉じたまま。長めに印刷して、幅に合わせて切る（切り口は足の中に隠れる）。"""
    ro = C.rbar_x(ax0, cend, YR - RAIL / 2, ZC - RAIL / 2, YR + RAIL / 2, ZC + RAIL / 2, 2.0)
    ri = C.rbar_x(ax0 - 1.0, cend + 1.0, YR - RAIL / 2 + pp.RW, ZC - RAIL / 2 + pp.RW, YR + RAIL / 2 - pp.RW, ZC + RAIL / 2 - pp.RW, 0.8)
    C.sub(ro, ri)
    C.sub(ro, T(slit[0], YR + RAIL / 2 - pp.RW - 0.3, ZC - 1.5, slit[1], YR + RAIL / 2 + 0.3, ZC + 1.5))
    return ro


def system(W, D, keys):
    items = {}
    items.update(cl.intercom_parts(W, D, keys=keys))
    L, li = pebble(-1, W, D)
    R, ri = pebble(+1, W, D)
    items.update(L)
    items.update(R)
    ax0 = li['xb'] - INS_L
    cend = ri['xb'] + INS_R
    pxs = [k[0] for k in keys]
    items['rail_tube'] = (rail_tube(ax0, cend, (li['xb'] + 1.0, ri['xb'] - 1.0)), 'rail')
    xl, zl = li['xb'], li['zc']
    xr_, zr = ri['xb'], ri['zc']
    # 引き込みケーブル: 左のリール → 串の左の口 → 串の中 → 右の足の止まり穴の奥の壁（左のリールが右の足を左へ引く）
    items['cable_pull'] = (C.wire([(li['reel_x'], YR, li['reel_top']), (xl - 15.2, YR, li['reel_top']), (xl - 15.2, YR, ZC),
                                   (ax0 + 1.0, YR, ZC), (cend, YR, ZC), (xr_ + BORE_R - 0.6, YR, ZC)], r=0.4), 'cable')
    # 線: 左の足の XIAO から、串の左の口を通り、串の中を走る。各プッシャーの窓から上がる。スピーカーの線は右の足まで通る。
    def harness(y0, z0, oy, oz, win, name, col, r, xv):
        pts = [(xl - 12.4, y0, z0), (xv, y0, z0), (xv, YR + oy, ZC + oz), (ax0 + 1.0, YR + oy, ZC + oz)]
        if win is None:
            pts += [(cend + 0.5, YR + oy, ZC + oz), (xr_ + 9.5, YR - 4.5, ZC - 1.0), (xr_ + 6.4, ri['spk_y'] + 6.0, 3.0)]
        else:
            pts += [(win + pp.LEAD_X, YR + oy, ZC + oz), (win + pp.LEAD_X, YR + RAIL / 2 + 0.3, ZC + oz)]
        items[name] = (C.wire(pts, r=r), col)
    harness(li['ys0'] + 6.0, zl + 3.0, +1.8, +0.8, pxs[0], 'wires_pusher1', 'wire1', 0.55, xl - 12.8)
    harness(li['ys0'] + 9.0, zl - 3.0, +1.8, -0.8, pxs[1], 'wires_pusher2', 'wire2', 0.55, xl - 13.6)
    harness(li['ys0'] + 12.0, zl, -1.5, 0.0, None, 'wires_speaker', 'cord', 0.45, xl - 14.4)
    return items


def place(root, name, items, dy=0.0):
    occ = C.new_occ(root, name)
    for n, (b, col) in items.items():
        body = C.moved(b, C.mtx(ty=dy)) if dy else C.copyb(b)
        C.add(occ.component, body, n, C.appearance('sp %s %s' % (col, COL[col]), COL[col]))
    return occ
