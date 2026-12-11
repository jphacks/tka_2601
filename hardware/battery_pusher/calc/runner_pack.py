"""札（プッシャー）の中身が v20 の外形 28x62x13.3 に入るかを、箱の配置の探索だけで評価する（Fusion は使わない）。

座標: x = 帯（レーン）の方向、y = 帯に直交する面内、z = 札の底面（インターホン側）から手前。押す向きは -z。
壁は PLA 1.2、部品との隙間 0.3。部品どうしの隙間は PG（既定 0.3。仕切りを入れる厳しい想定は 1.5）。

出どころ（数値）
  v20 の溝: fusion/v20.py。札の底面は ZF+2.1、レーンは ZF+0.6 から 10 mm、帯の通り道は ZF から ZF+10.9。
            札の底面から見ると、溝の天井は z=8.8、屋根（天井から上面まで）は 13.3-8.8=4.5。送りの歯は溝の底 z=5.5〜6.7（レーンの上面 8.5）。
  サーボ・ピニオン・ラック: capsule.py（3d-print-capsule-design-292151）495〜535 行。ラックの上端は軸の上 STROKE+1.5。
仮定（実測なし）: 下の「仮定」ブロック。結果は仮定を変えると動く。探索は貪欲な DFS で、得た値は上界（本当の最小より大きいことがある）。
"""
import itertools, math, sys, json, os
import numpy as np

# ---------------- 仮定 ----------------
WALL, GAP = 1.2, 0.3
LO = WALL + GAP                                     # 部品が壁の内側に取れる位置
GROOVE_W, GROOVE_Z, ROOF_WALL = 5.6, 8.8, 1.2        # 溝の幅、溝の天井（底面から）。天井の上の壁
SV = (17.3, 20.0, 9.0)                              # サーボ（軸 a、面内 p、厚み z）。耳は無視（指示）
SV_SHAFT_FROM_END = 4.5
BOSS_D, BOSS_H = 7.8, 4.2
PIN_D, PIN_T, PIN_GAP = 10.6, 3.0, 0.3              # ピニオン歯先 ø10.6、厚み 3、ボスとの隙間
RK_B, RK_M, STROKE, RK_TOP = 3.0, 0.75, 4.0, 1.5     # ラック厚 3、m0.75、ストローク 4、上端の余り
RK_HALF = 1.125 * RK_M + RK_B / 2                   # ラックの y 方向の半幅 2.34（capsule.py の HR）
RK_CLR = 0.25 + 0.12                                # ガイドの余裕（CLR + RK_GROW）
RK_OFF = 4.5 + (0.25 * RK_M + RK_B) / 2             # ピニオン軸からラック中心まで 6.09
LEAD_KEEP = 3.0                                     # サーボ端壁の外側に、リード線の曲がり用に空ける
BATT, XIAO, BOOST, SOCK = (3.0, 19.0, 20.0), (17.8, 21.0, 3.5), (10.0, 12.0, 2.0), (8.0, 14.0, 3.0)
SENS = (3.0, 3.0, 1.0)
CABLE, CABLE_Z0 = (6.0, 5.0, 4.0), 5.0               # C: 4 芯の口と曲げ（仮）。z 5〜9 は、レーンの前の溝（5.5〜8.5）の高さ
MOTOR = (6.0, 16.0, 6.0)                            # ø6x16 を、軸 y・断面 6x6 の箱で置く
FEED_FLOOR = 5.5                                    # 送りの歯の溝の底（札の底面から）
FEED_Y = 1.5                                        # 送りの歯の幅
PIN8_TIP = 7.0                                      # 送りのピニオンの歯先径（指示 ø6〜7 の上限）
PG = 0.3                                            # 部品どうしの隙間
RK_TOP_USE = RK_TOP


def sep_gap(g):
    return g


class Obs:
    def __init__(s, kind, **k):
        s.kind, s.k = kind, k

    def bb(s):
        k = s.k
        if s.kind == 'box':
            return k['b']
        ax, lo, hi, cu, cz, r = k['ax'], k['lo'], k['hi'], k['cu'], k['cz'], k['r']
        if ax == 0:
            return (lo, cu - r, cz - r, hi, cu + r, cz + r)
        return (cu - r, lo, cz - r, cu + r, hi, cz + r)


def conflict(obs, xs, ys, zs, d, g):
    """候補の (xs,ys,zs の直積) で、箱 d が障害物 obs と g 未満に近づく所を True にした 3D 配列。"""
    dx, dy, dz = d
    if obs.kind == 'box':
        x0, y0, z0, x1, y1, z1 = obs.k['b']
        cx = (xs < x1 + g) & (xs + dx > x0 - g)
        cy = (ys < y1 + g) & (ys + dy > y0 - g)
        cz = (zs < z1 + g) & (zs + dz > z0 - g)
        return cx[:, None, None] & cy[None, :, None] & cz[None, None, :]
    k = obs.k
    ax, lo, hi, cu, cz0, r = k['ax'], k['lo'], k['hi'], k['cu'], k['cz'], k['r']
    zs0, zs1 = zs, zs + dz
    dzv = np.maximum(np.maximum(zs0 - cz0, cz0 - zs1), 0)
    if ax == 0:
        along = (xs < hi + g) & (xs + dx > lo - g)
        du = np.maximum(np.maximum(ys - cu, cu - (ys + dy)), 0)
        pl = (du[:, None] ** 2 + dzv[None, :] ** 2) < (r + g) ** 2
        return along[:, None, None] & pl[None, :, :]
    along = (ys < hi + g) & (ys + dy > lo - g)
    du = np.maximum(np.maximum(xs - cu, cu - (xs + dx)), 0)
    pl = (du[:, None] ** 2 + dzv[None, :] ** 2) < (r + g) ** 2
    return along[None, :, None] & pl[:, None, :]


def cands(lo, hi, d, bbs, gaps):
    v = {round(lo, 4), round(hi - d, 4)}
    for (b0, b1), g in zip(bbs, gaps):
        v.add(round(b1 + g, 4))
        v.add(round(b0 - g - d, 4))
    return np.array(sorted(x for x in v if lo - 1e-6 <= x <= hi - d + 1e-6))


def orients(dims, zmax):
    seen = set()
    for p in itertools.permutations(range(3)):
        d = tuple(dims[i] for i in p)
        if d in seen or d[2] > zmax + 1e-9:
            continue
        seen.add(d)
        yield p, d


def place_items(items, obs, cont, order, K=6, budget=None):
    """items: dict(name, dims, usb(bool), fixed=(y,z)|None)。obs: 固定の障害物。cont=(Xo,Yo,Zo)。成功なら {name: 箱}。"""
    Xo, Yo, Zo = cont
    lox, hix, loy, hiy, loz, hiz = LO, Xo - LO, LO, Yo - LO, LO, Zo - LO

    def rec(i, placed):
        if i == len(order):
            return placed
        it = items[order[i]]
        pos = []
        ors = [((0, 1, 2), it['dims'])] if it.get('noperm') else orients(it['dims'], hiz - loz)
        for p, d in ors:
            bbs = [o.bb() for o in obs]
            pl = [b for b in placed.values()]
            xs = cands(lox, hix, d[0], [(b[0], b[3]) for b in bbs] + [(b[0], b[3]) for b in pl], [GAP] * len(bbs) + [PG] * len(pl))
            ys = cands(loy, hiy, d[1], [(b[1], b[4]) for b in bbs] + [(b[1], b[4]) for b in pl], [GAP] * len(bbs) + [PG] * len(pl))
            zs = cands(loz, hiz, d[2], [(b[2], b[5]) for b in bbs] + [(b[2], b[5]) for b in pl], [GAP] * len(bbs) + [PG] * len(pl))
            if it.get('fixed'):
                ys = np.array([it['fixed'][0]]) if loy - 1e-6 <= it['fixed'][0] <= hiy - d[1] + 1e-6 else ys[:0]
                zs = np.array([it['fixed'][1]]) if loz - 1e-6 <= it['fixed'][1] <= hiz - d[2] + 1e-6 else zs[:0]
            if len(xs) == 0 or len(ys) == 0 or len(zs) == 0:
                continue
            bad = np.zeros((len(xs), len(ys), len(zs)), bool)
            for o in obs:
                bad |= conflict(o, xs, ys, zs, d, GAP)
            for b in pl:
                bad |= conflict(Obs('box', b=b), xs, ys, zs, d, PG)
            if it.get('usb'):                       # USB-C は 21 mm の辺の端。壁に接して窓を開ける。z 方向は不可
                ia = p.index(1)
                if ia == 2:
                    continue
                if ia == 0:
                    ok = (np.abs(xs - lox) < 1e-6) | (np.abs(xs + d[0] - hix) < 1e-6)
                    bad |= ~ok[:, None, None]
                else:
                    ok = (np.abs(ys - loy) < 1e-6) | (np.abs(ys + d[1] - hiy) < 1e-6)
                    bad |= ~ok[None, :, None]
            if it.get('pin'):                       # 送りのピニオンの箱（x 中心は軸の中央）が壁の内側に入ること
                pw = it['pin'][0]
                bad |= ~((xs + d[0] / 2 - pw / 2 >= lox - 1e-6) & (xs + d[0] / 2 + pw / 2 <= hix + 1e-6))[:, None, None]
            for ix, iy, iz in np.argwhere(~bad):
                pos.append((xs[ix], ys[iy], zs[iz], d))
        if not pos:
            return None
        pos.sort(key=lambda t: (t[0] + t[1] + t[2], t[0], t[1], t[2]))
        pick = pos if len(pos) <= K else [pos[int(j * (len(pos) - 1) / (K - 1))] for j in range(K)]
        for (x, y, z, d) in pick:
            nb = dict(placed, **{order[i]: (x, y, z, x + d[0], y + d[1], z + d[2])})
            if it.get('pin'):
                pw, py0, py1, pz0, pz1 = it['pin']
                cx = x + d[0] / 2
                nb[order[i] + '_pin'] = (cx - pw / 2, py0, pz0, cx + pw / 2, py1, pz1)
            r = rec(i + 1, nb)
            if r:
                return r
        return None

    return rec(0, {})


def servo_variants(Xo, Yo, Zo, yg, reach, zp, ax, sa, d, e, ao):
    """サーボ一式の障害物と配置。ax=軸の向き('x' か 'y')、sa=ボスの向き、d=ラックが軸の - 側(+1)か + 側(-1)、e=端壁が - 側か、ao=a 方向の寄せ(0=小さい側、1=大きい側)。"""
    ygc = yg + GROOVE_W / 2
    yf = ygc + reach
    zr = lambda: (zp - SV[2] / 2, zp + SV[2] / 2)
    A_body, A_boss0, A_pin0 = SV[0], SV[0] + BOSS_H, SV[0] + BOSS_H + PIN_GAP
    slab = (A_pin0 - RK_CLR, A_pin0 + PIN_T + RK_CLR)         # ラックのガイドの a 範囲（ローカル、sa=+1）
    ztop = zp + STROKE + RK_TOP_USE + GAP                      # ラックのガイドの上端
    tot = slab[1]
    if ax == 'x':
        # a=x, p=y。ラック中心は yf
        pr = yf
        ps = pr + d * RK_OFF
        pm = (ps - SV_SHAFT_FROM_END, ps - SV_SHAFT_FROM_END + SV[1]) if e == 1 else (ps + SV_SHAFT_FROM_END - SV[1], ps + SV_SHAFT_FROM_END)
        lead = (pm[0] - LEAD_KEEP, pm[0]) if e == 1 else (pm[1], pm[1] + LEAD_KEEP)
        if sa == 1:
            a_lo, a_hi = LO, Xo - WALL - tot
        else:
            a_lo, a_hi = WALL + tot, Xo - LO
        a0 = a_lo if ao == 0 else a_hi
        if a_hi < a_lo - 1e-9:
            return None
        ptot = (min(pm[0], lead[0], pr - RK_HALF - RK_CLR), max(pm[1], lead[1], pr + RK_HALF + RK_CLR))
        if ptot[0] < WALL - 1e-9 or ptot[1] > Yo - WALL + 1e-9 or pm[0] < LO - 1e-9 or pm[1] > Yo - LO + 1e-9:
            return None
    else:
        # a=y, p=x。ピニオンのスラブの中心が yf、ラックの x 位置は自由（寄せで決める）
        ac = yf
        if sa == 1:
            slab_a = (ac - PIN_T / 2 - RK_CLR, ac + PIN_T / 2 + RK_CLR)
        else:
            slab_a = (ac - PIN_T / 2 - RK_CLR, ac + PIN_T / 2 + RK_CLR)
        # ローカル a 座標の原点（本体の a=0 の面）をグローバル y に置く
        a0 = ac - PIN_T / 2 - A_pin0 if sa == 1 else ac + PIN_T / 2 + A_pin0
        ygl = lambda lo_, hi_: (a0 + lo_, a0 + hi_) if sa == 1 else (a0 - hi_, a0 - lo_)
        body_y = ygl(0, A_body)
        if body_y[0] < LO - 1e-9 or body_y[1] > Yo - LO + 1e-9 or slab_a[0] < WALL - 1e-9 or slab_a[1] > Yo - WALL + 1e-9:
            return None
        # p=x の寄せ: 本体 20 とラックのガイド
        # ps から本体 [ps-4.5e.., ] とラック ps - d*RK_OFF
        need_lo = min(-SV_SHAFT_FROM_END * (1 if e == 1 else -1) + (0 if e == 1 else SV[1] - 2 * SV_SHAFT_FROM_END) * 0, 0)
        pm_rel = (-SV_SHAFT_FROM_END, SV[1] - SV_SHAFT_FROM_END) if e == 1 else (SV_SHAFT_FROM_END - SV[1], SV_SHAFT_FROM_END)
        pr_rel = d * (-RK_OFF)                                  # ラック中心の、軸からの相対 p
        lead_rel = (pm_rel[0] - LEAD_KEEP, pm_rel[0]) if e == 1 else (pm_rel[1], pm_rel[1] + LEAD_KEEP)
        rel_lo = min(pm_rel[0], lead_rel[0], pr_rel - RK_HALF - RK_CLR)
        rel_hi = max(pm_rel[1], lead_rel[1], pr_rel + RK_HALF + RK_CLR)
        ps_lo = WALL - rel_lo
        ps_hi = Xo - WALL - rel_hi
        ps_lo = max(ps_lo, LO - pm_rel[0])
        ps_hi = min(ps_hi, Xo - LO - pm_rel[1])
        if ps_hi < ps_lo - 1e-9:
            return None
        ps = ps_lo if ao == 0 else ps_hi
        pm = (ps + pm_rel[0], ps + pm_rel[1])
        pr = ps + pr_rel
        lead = (ps + lead_rel[0], ps + lead_rel[1])
    z0, z1 = zr()
    if z0 < LO - 1e-9 or z1 > Zo - LO + 1e-9:
        return None
    if zp - PIN_D / 2 - GAP < WALL - 1e-9 or zp + PIN_D / 2 + GAP > Zo - WALL + 1e-9 or ztop > Zo - WALL + 1e-9:
        return None
    obs = []
    if ax == 'x':
        loc = lambda lo_, hi_: (a0 + lo_, a0 + hi_) if sa == 1 else (a0 - hi_, a0 - lo_)
        bx = loc(0, A_body)
        obs.append(Obs('box', b=(bx[0], pm[0], z0, bx[1], pm[1], z1)))
        bs = loc(A_body, A_boss0)
        obs.append(Obs('disc', ax=0, lo=bs[0], hi=bs[1], cu=ps, cz=zp, r=BOSS_D / 2))
        pn = loc(A_pin0, A_pin0 + PIN_T)
        obs.append(Obs('disc', ax=0, lo=pn[0] - RK_CLR, hi=pn[1] + RK_CLR, cu=ps, cz=zp, r=PIN_D / 2))
        gd = loc(slab[0], slab[1])
        obs.append(Obs('box', b=(gd[0], pr - RK_HALF - RK_CLR, GAP, gd[1], pr + RK_HALF + RK_CLR, ztop)))
        obs.append(Obs('box', b=(bx[0], lead[0], z0, bx[1], lead[1], z1)))
        place = dict(servo=(bx[0], pm[0], z0, bx[1], pm[1], z1), pinion_axis=(ps, zp), rack_y=pr, slab_x=gd)
    else:
        bx = (ps + pm_rel[0], ps + pm_rel[1])
        by = body_y
        obs.append(Obs('box', b=(bx[0], by[0], z0, bx[1], by[1], z1)))
        bs = ygl(A_body, A_boss0)
        obs.append(Obs('disc', ax=1, lo=bs[0], hi=bs[1], cu=ps, cz=zp, r=BOSS_D / 2))
        pn = ygl(A_pin0, A_pin0 + PIN_T)
        obs.append(Obs('disc', ax=1, lo=pn[0] - RK_CLR, hi=pn[1] + RK_CLR, cu=ps, cz=zp, r=PIN_D / 2))
        gdy = (ac - PIN_T / 2 - RK_CLR, ac + PIN_T / 2 + RK_CLR)
        obs.append(Obs('box', b=(pr - RK_HALF - RK_CLR, gdy[0], GAP, pr + RK_HALF + RK_CLR, gdy[1], ztop)))
        if e == 1:
            obs.append(Obs('box', b=(lead[0], by[0], z0, lead[1], by[1], z1)))
        else:
            obs.append(Obs('box', b=(lead[0], by[0], z0, lead[1], by[1], z1)))
        place = dict(servo=(bx[0], by[0], z0, bx[1], by[1], z1), pinion_axis=(ps, zp), rack_x=pr, slab_y=gdy)
    return obs, place


def groove_obs(Yo, yg, Xo):
    return Obs('box', b=(-1.0, yg - WALL, -1.0, Xo + 1.0, yg + GROOVE_W + WALL, GROOVE_Z + ROOF_WALL))


def feasible(variant, reach, cont, ygs, zp_steps=3, fast=True, want_all=False, axes=('x', 'y'), log=None):
    Xo, Yo, Zo = cont
    zpmin = WALL + GAP + PIN_D / 2
    for yg in ygs:
        if yg < WALL - 1e-9 or yg + GROOVE_W + WALL > Yo + 1e-9:
            continue
        g = groove_obs(Yo, yg, Xo)
        for zp in [zpmin + 0.5 * k for k in range(zp_steps)]:
            for ax, sa, d, e, ao in itertools.product(axes, (1, -1), (1, -1), (1, -1), (0, 1)):
                sv = servo_variants(Xo, Yo, Zo, yg, reach, zp, ax, sa, d, e, ao)
                if not sv:
                    continue
                obs, pl = sv
                obs = obs + [g]
                items = {'batt': dict(dims=BATT), 'xiao': dict(dims=XIAO, usb=True), 'sock': dict(dims=SOCK), 'boost': dict(dims=BOOST)}
                order = ['batt', 'xiao', 'sock', 'boost']
                feeds = [None]
                if variant == 'C':                  # 有線: 電池・基板・モーターなし。ケーブルの口だけ、溝の側壁の隣（レーンの前の溝の高さ）
                    items, order, feeds = {}, [], (1, -1)
                if variant == 'B':
                    zpin = FEED_FLOOR + PIN8_TIP / 2 + 0.2
                    if zpin + PIN8_TIP / 2 + GAP > Zo - WALL + 1e-9 or zpin + MOTOR[2] / 2 + GAP > Zo - WALL + 1e-9:
                        continue
                    feeds = (1, -1)
                    items['sens'] = dict(dims=SENS)
                    order = ['batt', 'xiao', 'sock', 'boost', 'sens']
                for fs in feeds:
                    its, ob2, ord2, extra = items, obs, order, {}
                    if variant == 'C':
                        my = (yg + GROOVE_W + WALL + GAP) if fs == 1 else (yg - WALL - GAP - CABLE[1])
                        if my < LO - 1e-9 or my + CABLE[1] > Yo - LO + 1e-9:
                            continue
                        its = {'cable': dict(dims=CABLE, fixed=(my, CABLE_Z0), noperm=True)}
                        ord2 = ['cable']
                    if variant == 'B':
                        my = (yg + GROOVE_W + WALL + GAP) if fs == 1 else (yg - WALL - GAP - MOTOR[1])
                        if my < LO - 1e-9 or my + MOTOR[1] > Yo - LO + 1e-9:
                            continue
                        e0 = yg + GROOVE_W / 2 + (GROOVE_W / 2 - 0.3 + 0.1) * fs                  # レーンの縁（送りの歯の溝側）
                        pin = (PIN8_TIP, min(e0, e0 - fs * (FEED_Y + 0.2)), max(e0, e0 - fs * (FEED_Y + 0.2)), zpin - PIN8_TIP / 2, zpin + PIN8_TIP / 2)
                        its = dict(items, motor=dict(dims=MOTOR, fixed=(my, zpin - MOTOR[2] / 2), noperm=True, pin=pin))
                        ord2 = ['motor'] + order
                    if variant == 'C':
                        r = place_items(its, ob2, cont, ord2)
                        if r:
                            r.update(pl); r.update(dict(yg=yg, zp=zp, ax=ax, sa=sa, d=d, e=e, ao=ao, fs=fs))
                            return r
                        continue
                    tries = [ord2, [ord2[0]] + [o for o in ord2[1:] if o == 'xiao'] + [o for o in ord2[1:] if o != 'xiao'],
                             [ord2[0]] + ['sock', 'xiao', 'batt', 'boost'] + (['sens'] if variant == 'B' else [])]
                    for od in tries:
                        r = place_items(its, ob2, cont, od)
                        if r:
                            r.update({k: v for k, v in pl.items()})
                            r.update(dict(yg=yg, zp=zp, ax=ax, sa=sa, d=d, e=e, ao=ao, fs=fs))
                            return r
    return None


def z_lower_bound(variant):
    zp = WALL + GAP + PIN_D / 2
    z = max(zp + STROKE + RK_TOP_USE + GAP + WALL, zp + PIN_D / 2 + GAP + WALL)   # ラックの上端、ピニオンの円の上端
    if variant == 'B':
        zpin = FEED_FLOOR + PIN8_TIP / 2 + 0.2
        z = max(z, zpin + PIN8_TIP / 2 + GAP + WALL, zpin + MOTOR[2] / 2 + GAP + WALL)
    return z


def ygrid(Yo, step):
    n = int((Yo - GROOVE_W - 2 * WALL) / step)
    return [WALL + step * i for i in range(n + 1)]


def min_z(variant, reach, Xo, Yo, step=1.0, zmax=22.0, zstep=0.1, **kw):
    z = z_lower_bound(variant)
    z = math.ceil(z * 10 - 1e-9) / 10
    while z <= zmax:
        r = feasible(variant, reach, (Xo, Yo, z), ygrid(Yo, step), **kw)
        if r:
            return z, r
        z = round(z + zstep, 2)
    return None, None


def fmt(r):
    names = {'servo': 'サーボ FS0307', 'motor': '送りモーター', 'batt': '電池', 'xiao': 'XIAO', 'boost': '昇圧', 'sock': 'ソケット', 'sens': '検出部品', 'cable': 'ケーブル口'}
    rows = []
    for k in ('servo', 'cable', 'motor', 'batt', 'xiao', 'boost', 'sock', 'sens'):
        if k in r:
            b = r[k]
            rows.append('| %s | %.1f–%.1f | %.1f–%.1f | %.1f–%.1f |' % (names[k], b[0], b[3], b[1], b[4], b[2], b[5]))
    return rows




# ---------------- 実行 ----------------
def min_y(variant, reach, X, Z, ymin=20.0, ymax=90.0, step=1.0, **kw):
    y = ymin
    while y <= ymax + 1e-9:
        r = feasible(variant, reach, (X, y, Z), ygrid(y, 1.0), **kw)
        if r:
            return y, r
        y += step
    return None, None


def _job(a):
    v, reach, Z, X = a
    y, r = min_y(v, reach, X, Z)
    return (v, reach, Z, X, y, r)


def volume_search(variants=('A', 'B', 'C'), reaches=(14, 32), xs=None, dz=(0, 0.5, 1.0, 2.0, 3.0), pool=None):
    xs = xs or [24 + 0.5 * i for i in range(0, 25)]            # 24〜36
    jobs = []
    for v in variants:
        zl = math.ceil(z_lower_bound(v) * 10 - 1e-9) / 10
        for reach in reaches:
            for d in dz:
                for X in xs:
                    jobs.append((v, reach, round(zl + d, 2), X))
    out = pool.map(_job, jobs, chunksize=4)
    best = {}
    for v, reach, Z, X, y, r in out:
        if y is None:
            continue
        vol = X * y * Z
        k = (v, reach)
        if k not in best or vol < best[k][0] - 1e-9:
            best[k] = (vol, X, y, Z, r)
    return best, out


def verify(r, cont, variant):
    """検算: 置いた箱どうし、壁、溝の保護域、ラック・ピニオンの障害物と、部品どうしの隙間を、別の書き方で確かめる。"""
    Xo, Yo, Zo = cont
    names = [k for k in ('batt', 'xiao', 'boost', 'sock', 'sens', 'motor', 'cable') if k in r]
    bad = []
    for k in names:
        b = r[k]
        if not (LO - 1e-6 <= b[0] and b[3] <= Xo - LO + 1e-6 and LO - 1e-6 <= b[1] and b[4] <= Yo - LO + 1e-6 and LO - 1e-6 <= b[2] and b[5] <= Zo - LO + 1e-6):
            bad.append(('wall', k))
        if b[1] < r['yg'] + GROOVE_W + WALL + GAP - 1e-6 and b[4] > r['yg'] - WALL - GAP + 1e-6 and b[2] < GROOVE_Z + ROOF_WALL + GAP - 1e-6:
            bad.append(('groove', k))
    for a, b_ in itertools.combinations(names + (['motor_pin'] if 'motor_pin' in r else []), 2):
        A, B = r[a], r[b_]
        if all(A[i] < B[i + 3] + PG - 1e-6 and B[i] < A[i + 3] + PG - 1e-6 for i in range(3)):
            bad.append(('pair', a, b_))
    sv = r['servo']
    for k in names:
        B = r[k]
        if all(sv[i] < B[i + 3] + GAP - 1e-6 and B[i] < sv[i + 3] + GAP - 1e-6 for i in range(3)):
            bad.append(('servo', k))
    return bad


def main():
    import multiprocessing as mp
    from datetime import date
    out = []
    zl = {v: math.ceil(z_lower_bound(v) * 10 - 1e-9) / 10 for v in 'ABC'}
    nm = {'A': 'A 固定', 'B': 'B 走る', 'C': 'C 有線固定'}
    res = {}
    with mp.Pool(18) as pool:
        # ① 28x62x13.3 と、その y での最小 z
        r1 = {}
        for v in 'ABC':
            for reach in (14, 32):
                ok = feasible(v, reach, (28, 62, 13.3), ygrid(62, 1.0))
                z, r = min_z(v, reach, 28, 62, step=1.0)
                r1[(v, reach)] = (bool(ok), z, r)
        # y 最小（x=28、z=その最小 z）と x 最小（y=62）
        ymin = {(v, reach): min_y(v, reach, 28, zl[v]) for v in 'ABC' for reach in (14, 32)}
        xmin = {}
        for v in 'ABC':
            for reach in (14, 32):
                x = 22.0
                while x < 40 and not feasible(v, reach, (x, 62, zl[v]), ygrid(62, 1.0)):
                    x += 0.5
                xmin[(v, reach)] = x
        # ② x 28〜36、y 50〜70 で z 最小の外形（体積最小）
        r2 = {}
        for v in 'ABC':
            for reach in (14, 32):
                best = None
                for X in range(28, 37):
                    y, r = min_y(v, reach, X, zl[v], ymin=50.0, ymax=70.0)
                    if y and (best is None or X * y < best[0] * best[1]):
                        best = (X, y, r)
                r2[(v, reach)] = best
        # ③ 外形の最小体積（x 24〜36、z は最小 z から +3 まで。z が +3 で止まる行は上限に当たっている）
        best3, _ = volume_search(pool=pool, dz=(0, 0.5, 1.0, 2.0, 3.0), xs=[24 + 1.0 * i for i in range(13)])
    # 感度（reach 32、x=28、y=62 で最小 z）
    sens = []
    def zmin_with(label, v, reach, **g):
        old = {k: globals()[k] for k in g}
        globals().update(g)
        z, _ = min_z(v, reach, 28, 62, step=1.0)
        globals().update(old)
        sens.append('%s: %s の最小 z = %s' % (label, nm[v], z))
    zmin_with('上端の余り 1.5→1.0', 'A', 32, RK_TOP_USE=1.0)
    zmin_with('上端の余り 1.5→0.5', 'A', 32, RK_TOP_USE=0.5)
    zmin_with('部品どうし 0.3→1.5（仕切り）', 'A', 32, PG=1.5)
    zmin_with('送りの歯先径 7.0→6.0', 'B', 32, PIN8_TIP=6.0)
    yp = {}
    for lab, g in (('リード線の曲がり 3→0', dict(LEAD_KEEP=0.0)), ('部品どうし 1.5（仕切り）', dict(PG=1.5))):
        old = {k: globals()[k] for k in g}
        globals().update(g)
        yp[lab] = {(v, reach): min_y(v, reach, 28, zl[v])[0] for v in 'ABC' for reach in (14, 32)}
        globals().update(old)
    L = []
    L.append('# 札の中身の配置探索（calc/runner_pack.py、%s）' % date.today())
    L.append('座標 x=帯方向、y=面内、z=底面から手前。壁 1.2、隙間 0.3、部品どうし 0.3。探索は貪欲な DFS で、値は上界。仮定は末尾。')
    L.append('')
    L.append('## ① 28x62x13.3 に入るか（reach 14 / 32）。入らないとき、28x62 での最小 z')
    L.append('| 変種 | 13.3 | 最小 z | 不足 | 最小 y（x=28、その z） | 最小 x（y=62） |')
    L.append('|---|---|---|---|---|---|')
    for v in 'ABC':
        for reach in (14, 32):
            ok, z, r = r1[(v, reach)]
            L.append('| %s r%d | %s | %.1f | %+.1f | %.0f | %.1f |' % (nm[v], reach, '入る' if ok else '入らない', z, z - 13.3, ymin[(v, reach)][0], xmin[(v, reach)]))
    L.append('')
    L.append('## ② x 28〜36、y 50〜70 での z 最小（体積最小の外形） / ③ 全域の体積最小（x 24〜36、y 20〜90、z は最小 z〜+3。+3 の行は z の上限に当たる）')
    L.append('| 変種 | ② x×y×z | ② 体積 | ③ x×y×z | ③ 体積 |')
    L.append('|---|---|---|---|---|')
    for v in 'ABC':
        for reach in (14, 32):
            X, y, r = r2[(v, reach)]
            b = best3[(v, reach)]
            L.append('| %s r%d | %d×%.0f×%.1f | %.0f | %.1f×%.0f×%.1f | %.0f |' % (nm[v], reach, X, y, zl[v], X * y * zl[v], b[1], b[2], b[3], b[0]))
    L.append('')
    L.append('## 配置表（28×62、最小 z。x, y, z の範囲 mm）')
    for v, reach in (('A', 32), ('B', 14), ('C', 14)):
        ok, z, r = r1[(v, reach)]
        bad = verify(r, (28, 62, z), v)
        L.append('%s r%d z=%.1f（検算 %s、溝 yg=%.1f、軸 %s）: ' % (nm[v], reach, z, 'OK' if not bad else bad, r['yg'], r['ax']) +
                 ' / '.join(row.split('|')[1].strip() + ' ' + ','.join(row.split('|')[2:5]).replace(' ', '') for row in fmt(r)))
    L.append('')
    L.append('## 感度')
    L.append('; '.join(sens))
    L.append('最小 y の変化: ' + '; '.join('%s → %s' % (k, ','.join('%s%d:%.0f' % (v, rr, y) for (v, rr), y in d.items())) for k, d in yp.items()))
    L.append('')
    L.append('## A・B・C の外形（x=28、reach 14 / 32 の最小 y、z は最小）')
    L.append('; '.join('%s 28×%.0f / %.0f×%.1f' % (nm[v], ymin[(v, 14)][0], ymin[(v, 32)][0], zl[v]) for v in 'ABC'))
    L.append('z の下限は 2 つ。ピニオンの円 13.6（ø10.6+隙間 0.6+壁 2.4）と、ラック上端 13.8（軸の上 4+1.5+0.3、壁 1.2）。余りを削っても 13.6 で、13.3 には届かない。')
    L.append('')
    L.append('## C の 2 個並べ')
    L.append('中心間隔の最小 = 外形 x + 1.0（滑りの隙間、仮定）。x=28 なら 29.0、x=27.6 なら 28.6。ケーブルは帯の前の溝（3×3）を通る。')
    L.append('リボン 2.4×0.8 なら 2 本が積めて通る。丸線 ø3 は 2 本が入らない（溝が詰まる）ので、遠い札のケーブルは近い札の下を通れない。')
    L.append('')
    L.append('## 仮定（実測なし）')
    L.append('サーボ軸の位置は厚み 9 の中央。耳は無視。ラック上端は軸の上 4+1.5（capsule.py）。ピニオン歯先 ø10.6。送りのピニオンは歯先 ø7.0、軸 y（x 軸だと帯の歯に噛まず、溝の天井より上に出るので不可）。')
    L.append('電池・基板・昇圧・ソケットは指示の寸法、すべて平置き。USB は XIAO の 21 の辺の端を外壁に付ける。C のケーブル口は 6×5×4 の箱を溝の側壁の隣（z 5〜9）に置き、リード線はそこで接続（ソケットなし）。')
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'runner_pack.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))
    print(len(L), 'lines')


if __name__ == '__main__':
    main()
