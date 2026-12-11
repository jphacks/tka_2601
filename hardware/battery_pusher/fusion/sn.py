# MONBAN v14: かぎ形の足 + 2 段の入れ子の串（線もひもも全部、串の中）
#
#  - 足は「かぎ形」（v13 と同じ）: 側面に TPU のパッド 2 列、前面の端にリップ。足の回転モーメントは足自身が受けるので、串は曲げを受けない。
#    串は「位置合わせ」「線の覆い」「引き込みケーブルの通り道」だけを担う。
#  - 串 A（外側、8×8 mm、肉厚 1.2、長さ 104）: 左の足（親機）に固定。プッシャー 2 個はここに載る。全長が同じ断面なので段差がない。
#    上の壁の中央に幅 3 mm の通しスリット。プッシャーのサーボの線（各 3 本）は、スリットから A の中の上の溝（高さ 1.7 mm）を通って親機へ行く。
#  - 串 B（内側、5.2×3.8 mm の中空）: 右の足に固定。A の底の溝を滑って出入りする。幅の違いは B が A に出入りして吸収する。
#    B の中を引き込みケーブル（ø1）が通る。見える部分は、広いときの B（細い首）だけで、線は見えない。
#  - 親機（左）: 定荷重ばねのリール、XIAO+BFF、スピーカー、PDM マイク、FPC アンテナ、USB-C。サーボは持たない（鳥ではなく v10 のプッシャー）。
#  - 右の足: 受動。B を差し込む筒と、ケーブルの玉を止める壁だけ。電気部品なし。
#  - 幅の範囲: 80〜170 mm。プッシャーが動けるのは、親機側の端から約 88 mm（外へ出る A の長さ）。ボタンが遠いときは、全体を左右反転して使う。
#
# 未検証: リップのかぎ形の摩擦と足の釣り合い、A・B の遊び（0.2 mm 片側）とこじれ、余ったサーボの線が A の溝にたまる様子、定荷重ばね、
#         親機の大きさ（36×31×22）、Wi-Fi と音（スピーカーとマイクが同じ親機: エコー除去はファームウェア）。
import math
import adsk.core, adsk.fusion
import capsule as C
import cl
import pp

T = C.tbox
CY = C.tcyl
XR, ZF, PIN, POUT = cl.XR, cl.ZF, cl.PLATE_IN, cl.PLATE_OUT
YR, ZC, RAIL = pp.YRC, pp.ZC, pp.RAIL
LA, LB = 104.0, 125.0                  # 串 A / B の長さ
B_Y, B_Z = 5.2, 3.8                    # 串 B の外形
ZB = ZC - 0.8                          # B の中心 z（A の底の溝）
INS = 12.0                             # 筒へ差し込む長さ
LIP = 14.0
YP0, YP1 = -34.0, 6.0                  # 足の板の y
COL = dict(cl.COL)
COL.update({'cream': (244, 240, 230), 'tpu': (240, 140, 50), 'cord': (225, 70, 60), 'spring': (200, 160, 60), 'pcb': (40, 120, 70),
            'spk': (110, 165, 190), 'ant': (225, 170, 40), 'railA': (235, 232, 225), 'railB': (190, 194, 200), 'wire': (235, 190, 40)})
for _k, _v in pp.COL.items():
    COL.setdefault(_k, _v)


def jaw(s, W, D):
    edge = XR if s > 0 else XR - W
    x_in, x_out = edge + s * PIN, edge + s * POUT
    xa, xb = min(x_in, x_out), max(x_in, x_out)
    tag = 'R' if s > 0 else 'L'
    plate = C.rbar_x(xa, xb, YP0, ZF - D + 3.0, YP1, 13.0, 3.0)
    inner = edge - s * LIP
    lx0, lx1 = min(inner, edge + s * POUT), max(inner, edge + s * POUT)
    out = {}
    C.uni(plate, C.rbar_x(lx0, lx1, -28.0, -0.6, -15.0, 2.8, 1.2))
    out['lip_pad_' + tag] = (T(min(inner, edge) + 0.5, -27.5, ZF, max(inner, edge) - 0.5, -15.5, -0.6), 'tpu')
    r = max(3.0, min(6.0, 0.2 * D))
    for n, yc in enumerate((-26.0, -3.0)):
        xs = edge + s * (ZF - (ZF - 0.14 * D)) * cl.TAN
        zc = ZF - 0.14 * D
        nrm = (s * math.cos(math.radians(cl.DRAFT)), 0.0, math.sin(math.radians(cl.DRAFT)))
        p0 = (xs, yc, zc)
        p1 = tuple(p0[i] + nrm[i] * 3.0 for i in range(3))
        disc = CY(p0, p1, r)
        C.uni(disc, CY(p1, (x_in + s * 0.5, yc, p1[2]), min(2.2, r * 0.6)))
        out['pad_%s%d' % (tag, n + 1)] = (disc, 'tpu')
    # 串の穴（A は左、B は右）
    if s < 0:
        C.sub(plate, T(xa - 1, YR - 4.1, ZC - 4.1, xb + 1, YR + 4.1, ZC + 4.1))
    else:
        C.sub(plate, T(xa - 1, YR - B_Y / 2 - 0.1, ZB - B_Z / 2 - 0.1, xb + 1, YR + B_Y / 2 + 0.1, ZB + B_Z / 2 + 0.1))
    out['jaw_plate_' + tag] = (plate, 'cream')
    return out


def main_pebble(W):
    """左の親機（足の外側）。A を 12 mm 差し込む筒、リール、XIAO+BFF、スピーカー、マイク、アンテナ。"""
    x1 = XR - W - POUT
    x0 = x1 - 36.0
    xc = x1 - 23.2
    sh = C.rbar_x(x0, x1, -33.0, 0.0, -1.5, 22.0, 5.0)
    C.sub(sh, C.rbar_x(x0 + 1.6, x1 - 1.6, -31.4, 1.6, -3.1, 20.4, 3.0))
    C.sub(sh, T(x1 - 1.7, YR - 4.1, ZC - 4.1, x1 + 0.1, YR + 4.1, ZC + 4.1))                  # A の通る穴
    sleeve = C.rbar_x(x1 - INS, x1, YR - 5.4, ZC - 5.4, YR + 5.4, ZC + 5.4, 2.5)             # A を受ける筒
    C.sub(sleeve, T(x1 - INS - 1, YR - 4.1, ZC - 4.1, x1 + 1, YR + 4.1, ZC + 4.1))
    C.uni(sh, sleeve)
    C.sub(sh, T(xc - 5.0, -34.0, 9.0, xc + 5.0, -30.0, 16.0))                                  # USB-C の窓（下の端）
    C.sub(sh, T(xc - 7.0, -25.0, 20.2, xc + 7.0, -11.0, 23.0))                                 # スピーカーの窓（前面）
    out = {'main_pebble': (sh, 'cream')}
    ry = YR - 11.0
    out['reel_negator'] = (CY((xc, ry, ZB - 3.0), (xc, ry, ZB + 3.0), 11.0), 'spring')
    out['xiao_bff'] = (T(xc - 8.9, ry - 10.5, 9.6, xc + 8.9, ry + 10.5, 15.4), 'pcb')
    out['speaker'] = (CY((xc, ry, 16.6), (xc, ry, 20.2), 10.0), 'spk')
    out['mic_pdm'] = (T(xc + 4.0 - 1.3, -13.0 - 1.75, 15.5, xc + 4.0 + 1.3, -13.0 + 1.75, 16.4), 'pcb')
    out['antenna_fpc'] = (T(x0 - 0.5, -30.0, 4.0, x0, -5.0, 19.0), 'ant')
    return out, dict(x1=x1, xc=xc, ry=ry)


def right_body():
    """右の足の外側。受動。B を差し込む筒と、ケーブルの玉を止める空間。"""
    x0 = XR + POUT
    x1 = x0 + 17.0
    sh = C.rbar_x(x0, x1, YR - 11.0, 0.0, YR + 7.0, 13.0, 4.0)
    C.sub(sh, C.rbar_x(x0 + 1.6, x1 - 1.6, YR - 9.4, 1.6, YR + 5.4, 11.4, 2.5))
    C.sub(sh, T(x0 - 0.1, YR - B_Y / 2 - 0.1, ZB - B_Z / 2 - 0.1, x0 + 1.7, YR + B_Y / 2 + 0.1, ZB + B_Z / 2 + 0.1))
    sleeve = C.rbar_x(x0, x0 + INS, YR - 4.2, ZB - 3.4, YR + 4.2, ZB + 3.4, 1.5)
    C.sub(sleeve, T(x0 - 1, YR - B_Y / 2 - 0.1, ZB - B_Z / 2 - 0.1, x0 + INS + 1, YR + B_Y / 2 + 0.1, ZB + B_Z / 2 + 0.1))
    C.uni(sh, sleeve)
    return {'right_body': (sh, 'cream')}, dict(x0=x0)


def rail_A(W):
    ax0 = XR - W - POUT - INS
    ro = C.rbar_x(ax0, ax0 + LA, YR - RAIL / 2, ZC - RAIL / 2, YR + RAIL / 2, ZC + RAIL / 2, 2.0)
    ri = C.rbar_x(ax0 - 1, ax0 + LA + 1, YR - RAIL / 2 + pp.RW, ZC - RAIL / 2 + pp.RW, YR + RAIL / 2 - pp.RW, ZC + RAIL / 2 - pp.RW, 0.8)
    C.sub(ro, ri)
    C.sub(ro, T(XR - W - PIN + 0.5, YR + RAIL / 2 - pp.RW - 0.3, ZC - 1.5, ax0 + LA - 2.0, YR + RAIL / 2 + 0.3, ZC + 1.5))
    return ro, ax0


def rail_B(W):
    bx1 = XR + POUT + INS
    bx0 = bx1 - LB
    b = C.rbar_x(bx0, bx1, YR - B_Y / 2, ZB - B_Z / 2, YR + B_Y / 2, ZB + B_Z / 2, 0.8)
    C.sub(b, T(bx0 - 1, YR - 1.6, ZB - 0.9, bx1 + 1, YR + 1.6, ZB + 0.9))
    return b, bx0, bx1


def system(W, D, keys):
    items = {}
    items.update(cl.intercom_parts(W, D, keys=keys))
    items.update(jaw(+1, W, D))
    items.update(jaw(-1, W, D))
    mp, info = main_pebble(W)
    items.update(mp)
    rb, rinfo = right_body()
    items.update(rb)
    a, ax0 = rail_A(W)
    items['rail_A'] = (a, 'railA')
    b, bx0, bx1 = rail_B(W)
    items['rail_B'] = (b, 'railB')
    items['cable_pull'] = (C.wire([(info['xc'], YR, ZB), (bx1 + 0.4, YR, ZB)], r=0.45), 'cord')
    items['cable_ball'] = (CY((bx1 + 0.2, YR, ZB), (bx1 + 2.0, YR, ZB), 1.9), 'cord')
    return items, dict(ax0=ax0, bx0=bx0, ov=(ax0 + LA) - bx0)


def place(root, name, items, dy=0.0, dx=0.0):
    occ = C.new_occ(root, name)
    for n, (b, col) in items.items():
        body = C.moved(b, C.mtx(tx=dx, ty=dy)) if (dy or dx) else C.copyb(b)
        C.add(occ.component, body, n, C.appearance('sn %s %s' % (col, COL[col]), COL[col]))
    return occ
