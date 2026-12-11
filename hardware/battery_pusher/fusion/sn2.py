# MONBAN v15: 無線・電池式のプッシャー + かぎ形の足 + 2 段の入れ子の串（串の中には電気の線が一本もない）
#
#  - v14（sn.py）との違い: プッシャーが電池と BLE を持つので、サーボの線も、串のスリットも、右の足から親機への線の戻しもない。
#    串 A は閉じた中空の管（スリットなし）。串の中を通るのは、足を寄せる引き込みケーブル（機械だけ）。
#  - プッシャーは 2 種類（同じ殻、違いはトンネルだけ）:
#      A 用: 太い串 A（8×8）に載る。親機側の端から約 82 mm まで動ける。
#      B 用: 細い串 B（5.2×3.8）に載る。A の先端から右の足までの間（W が広いほど長い）。左の端に A の先端が当たって止まる。
#    どの機種でも、キーは A の区間か B の区間のどちらかに入る（A の先端の前後を除く）ので、串を左右反転する必要がない。
#  - 向き: 押す点の左に殻が出る向き（N）が基本。足の板に当たるときは左右反転した向き（F）にする。
#
# 未検証: 無線（BLE）の遅延と待機電流、電池の持ち（寸法 3.0×19×20、約 90 mAh は仮定）、充電の手間、B 用プッシャーの保持力（スポンジ 1.8 mm）、
#         A の先端の前後（約 ±15 mm）にあるキーは押せない、キーを押す力（5 N 仮定）に対する FS0307 の余裕。
import math
import adsk.core, adsk.fusion
import capsule as C
import cl
import pp
import pw
import sn

T = C.tbox
CY = C.tcyl
XR, ZF, PIN, POUT = cl.XR, cl.ZF, cl.PLATE_IN, cl.PLATE_OUT
YR, ZC, RAIL = pp.YRC, pp.ZC, pp.RAIL
LA, LB, ZB, INS = sn.LA, sn.LB, sn.ZB, sn.INS
COL = dict(sn.COL)
COL.update(pw.COL)


def rail_A(W):
    """閉じた管（スリットなし）。"""
    ax0 = XR - W - POUT - INS
    ro = C.rbar_x(ax0, ax0 + LA, YR - RAIL / 2, ZC - RAIL / 2, YR + RAIL / 2, ZC + RAIL / 2, 2.0)
    ri = C.rbar_x(ax0 - 1, ax0 + LA + 1, YR - RAIL / 2 + pp.RW, ZC - RAIL / 2 + pp.RW, YR + RAIL / 2 - pp.RW, ZC + RAIL / 2 - pp.RW, 0.8)
    C.sub(ro, ri)
    return ro, ax0


def system(W, D, keys):
    items = {}
    items.update(cl.intercom_parts(W, D, keys=keys))
    items.update(sn.jaw(+1, W, D))
    items.update(sn.jaw(-1, W, D))
    mp, info = sn.main_pebble(W)
    items.update(mp)
    rb, rinfo = sn.right_body()
    items.update(rb)
    a, ax0 = rail_A(W)
    items['rail_A'] = (a, 'railA')
    b, bx0, bx1 = sn.rail_B(W)
    items['rail_B'] = (b, 'railB')
    items['cable_pull'] = (C.wire([(info['xc'], YR, ZB), (bx1 + 0.4, YR, ZB)], r=0.45), 'cord')
    items['cable_ball'] = (CY((bx1 + 0.2, YR, ZB), (bx1 + 2.0, YR, ZB), 1.9), 'cord')
    return items, dict(ax0=ax0, a_tip=ax0 + LA, bx0=bx0, ov=(ax0 + LA) - bx0, xl=XR - W)


def pick(W, x):
    """押す点 x に対して、種類（A/B）と向き（N/F）を決める。"""
    xl = XR - W
    a_tip = xl - POUT - INS + LA
    kind = 'A' if x + 3.5 <= a_tip - 1.0 else ('B' if x - 26.5 >= a_tip + 1.0 else None)
    flip = not (x - 26.5 >= xl - PIN + 0.5)          # N の殻が左の足の板に当たる → 反転
    if flip:
        kind = 'A' if x + 26.5 <= a_tip - 1.0 else ('B' if x - 3.5 >= a_tip + 1.0 else None)
    return kind, flip


def place_pushers(root, tag, W, xs, dy):
    out = []
    cache = {}
    for i, x in enumerate(xs):
        kind, flip = pick(W, x)
        if kind is None:
            out.append((x, None, flip))
            continue
        if kind not in cache:
            cache[kind] = pw.parts(kind)
        pw.place(root, '%s pusher%d %s%s' % (tag, i + 1, kind, 'F' if flip else 'N'), cache[kind], dy=dy, dx=x, mirror=flip)
        out.append((x, kind, flip))
    return out, cache


def place(root, name, items, dy=0.0, dx=0.0):
    occ = C.new_occ(root, name)
    for n, (b, col) in items.items():
        body = C.moved(b, C.mtx(tx=dx, ty=dy)) if (dy or dx) else C.copyb(b)
        C.add(occ.component, body, n, C.appearance('sn2 %s %s' % (col, COL[col]), COL[col]))
    return occ
