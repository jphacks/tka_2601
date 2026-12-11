# MONBAN v20: 帯・つなぎ・留め・翼を PLA の印刷だけで作る。calc/check_v20.py の配置で、機種ごとに実形状を置く。
#  レーン  : 上（左の翼から）と下（右の翼から）。1 本 5（高さ）×10（奥行き）。合わせ目に、あり（下が凸、上が溝）、留めの歯（下）と爪（上の先端）。
#            前の合わせ目に 3×3 の溝。溝の底に送りの歯（m0.75、ピッチ 2.356。留めの歯と同じピッチ）。
#  翼      : 印刷の殻。レーンの根元は翼の前の台に、M2 ねじ 2 本で止める。パッドは TPU の印刷。
#  親機    : XIAO と追加基板の重ね、スピーカー ø20×4、コンデンサ ø8×9。USB-C は翼の下の端から、L 字プラグで出す。
#  札      : 外形だけ（28×62×13.3）。中身の配置は未設計。
# 座標: インターホンの中心が x = 0、前面 z = -1。y は機種の中心が 0。寸法 mm。
import math
import adsk.core, adsk.fusion
import capsule as C
import cx, cx2, v19

T, CY = C.tbox, C.tcyl
ZF = cx2.ZF
LANES = {'L': 126.0, 'S': 62.0}
LH, LD, GAPZ, ROOT = 5.0, 10.0, 0.6, 28.0
P = 0.75 * math.pi
COL = dict(v19.COL)
COL.update({'lane': (244, 244, 240), 'lane2': (226, 228, 232), 'cable': (60, 62, 68)})


def lane(x0, x1, yr, up, teeth_from):
    """up=True: 上のレーン（y は yr..yr+5）。teeth_from: 歯の並びの原点（下のレーンの先端）。"""
    z0 = ZF + GAPZ
    y0, y1 = (yr, yr + LH) if up else (yr - LH, yr)
    b = C.rbox(x0, y0, z0, x1, y1, z0 + LD, 2.4)
    C.sub(b, T(x0 - 1, yr - 1.5, z0 + 7.0, x1 + 1, yr + 1.5, z0 + LD + 1))            # 前の溝（半分ずつ）
    n0, n1 = int(math.ceil((x0 - teeth_from) / P)), int(math.floor((x1 - teeth_from) / P))
    for k in range(n0, n1):                                                          # 送りの歯（溝の底）
        x = teeth_from + k * P
        ya, yb = (yr, yr + 1.5) if up else (yr - 1.5, yr)
        C.uni(b, T(x, ya, z0 + 7.0, x + 1.1, yb, z0 + 8.2))
    if up:
        C.sub(b, T(x0 - 1, yr - 0.1, z0 + 1.0, x1 + 1, yr + 0.85, z0 + 3.4))         # ありの溝（首）
        C.sub(b, T(x0 - 1, yr + 0.55, z0 + 0.45, x1 + 1, yr + 1.5, z0 + 3.95))       # ありの溝（頭）
        C.sub(b, T(x0 - 1, yr - 0.1, z0 + 4.6, x1 + 1, yr + 1.15, z0 + 6.6))         # 留めの歯の通り道
    else:
        C.uni(b, T(x0, yr, z0 + 1.15, x1, yr + 0.7, z0 + 3.25))                      # あり（首）
        C.uni(b, T(x0, yr + 0.7, z0 + 0.6, x1, yr + 1.35, z0 + 3.8))                 # あり（頭）
        for k in range(n0, n1):                                                      # 留めの歯
            x = teeth_from + k * P
            C.uni(b, T(x, yr, z0 + 4.8, x + 1.1, yr + 0.9, z0 + 6.4))
    return b


def scene(s, r, open_=0.0, runner_at=None):
    f = r['fit']
    W, H, D = s['W'], s['H'], s['D']
    xl, xr, yb = -W / 2.0, W / 2.0, -H / 2.0
    yr, L = f['band_y'], LANES[f['band_kit']]
    it = {}
    side = f.get('side') or {}
    sh, ins = float(side.get('shell') or D), float(side.get('inset') or 0.0)
    body = C.rbox(xl, yb, ZF - sh, xr, yb + H, ZF, float(s.get('rc', 7)))
    if ins:
        C.uni(body, C.rbox(xl + ins, yb + ins, ZF - D, xr - ins, yb + H - ins, ZF - sh, 2.0))
    it['intercom'] = (body, 'intercom')
    sc = s.get('screen')
    if sc:
        it['screen'] = (C.rbox(sc[0] - sc[2] / 2, sc[1] - sc[3] / 2, ZF, sc[0] + sc[2] / 2, sc[1] + sc[3] / 2, ZF + 0.3, 3.0), 'screen')
    press = set(p['label'] for p in f['presses'])
    for i, b in enumerate(s['buttons']):
        hu = b.get('h_up') or 1.6
        x, y = b['cx'], b['cy']
        kb = CY((x, y, ZF), (x, y, ZF + hu), b['w'] / 2.0) if b.get('shape') == 'round' else C.rbox(x - b['w'] / 2, y - b['h'] / 2, ZF, x + b['w'] / 2, y + b['h'] / 2, ZF + hu, max(0.3, min(3.0, b['h'] / 2 - 0.2, b['w'] / 2 - 0.2)))
        it['key%d' % i] = (kb, 'keyhit' if b['label'] in press else 'btn')
    st = s.get('stand')
    if st:
        it['stand'] = (C.rail_bar(-st['W'] / 2, st['W'] / 2, yb - st['lift'], ZF - D - 12.0, yb - st['lift'] + 21.0, ZF + 7.0, 4.0), 'btn')
    o = open_
    org = xr + o - L                                                                 # 歯の原点 = 下のレーンの先端
    snap = round((xl - o + L - org) / P) * P - (xl - o + L - org)                    # 上のレーンを、歯のピッチに合う位置へ（パッドのばねが吸う分）
    it['lane_upper'] = (lane(xl - o - ROOT + snap, xl - o + L + snap, yr, True, org), 'lane')
    it['lane_lower'] = (lane(xr + o - L, xr + o + ROOT, yr, False, org), 'lane2')
    xt = xl - o + L + snap                                                           # 爪: 上のレーンの先端の下面から、歯の谷へ
    k = math.floor((xt - 4.0 - org) / P)
    pw = None                                                                        # 爪は歯 3 枚（1 枚だと歯のせん断が 17 MPa になる）
    for j in range(3):
        tb = T(org + (k - j) * P + 1.25, yr + 0.05, ZF + GAPZ + 4.9, org + (k - j) * P + 2.25, yr + 1.1, ZF + GAPZ + 6.3)
        pw = tb if pw is None else (C.uni(pw, tb) or pw)
    it['pawl'] = (pw, 'tpu')
    main = f.get('main_side') or 'L'
    for sd, tg in ((-1, 'L'), (+1, 'R')):
        edge = (xl - o) if sd < 0 else (xr + o)
        y0, y1 = f.get('wing_y' + tg, f['wing_y'])
        xw = edge + sd * (6.0 + 12.0)
        shl = v19.shell(xw, y0, y1)
        ya, ybb = (yr, yr + LH) if tg == 'L' else (yr - LH, yr)
        # 根元: 翼の前の縦レール（T 形）に、レーンの根元の靴をはめる。高さは機種ごとに滑らせて決め、前から M2 の止めねじ 1 本で押す。翼の中へは貫通しない
        xc = edge + sd * 19.0
        rail = T(xc - 1.5, y0 + 4.0, ZF, xc + 1.5, y1 - 4.0, ZF + 1.2)                                 # 縦レール: 細い首と、端の丸い頭（翼の上から下まで 1 本の線）
        C.uni(rail, C.pill(xc, y0 + 2.5, y1 - 2.5, 5.0, ZF + 1.0, ZF + 2.4, 0.2, 0.8))
        it['rail_' + tg] = (rail, 'white')
        ln = it['lane_upper' if tg == 'L' else 'lane_lower'][0]
        ym = (ya + ybb) / 2
        C.uni(ln, C.pill(xc, ym - 7.0, ym + 7.0, 14.0, ZF + GAPZ, ZF + GAPZ + LD, 0.6, 3.0))            # 丸い留め（レーンの端がそのまま円盤になる）
        C.sub(ln, T(xc - 1.7, y0, ZF, xc + 1.7, y1, ZF + 1.4))
        C.sub(ln, T(xc - 2.7, y0, ZF + 0.8, xc + 2.7, y1, ZF + 2.6))
        C.sub(ln, CY((xc, ym, ZF + 2.5), (xc, ym, ZF + GAPZ + LD + 1), 1.0))
        it['set_screw_' + tg] = (CY((xc, ym, ZF + 2.45), (xc, ym, ZF + GAPZ + 6.0), 0.95), 'metal')
        zb = ZF - 12.0 + 1.2
        if tg == main:
            spk = CY((xw, y1 - 12.0, ZF - 5.0), (xw, y1 - 12.0, ZF - 1.0), 10.0)
            st0 = y0 + 22.5
            stack = T(xw - 8.89, st0, zb, xw + 8.89, st0 + 21.135, zb + 6.8)
            usb = T(xw - 4.47, st0 - 1.5, zb + 1.3, xw + 4.47, st0 + 5.85, zb + 4.5)
            C.sub(stack, C.copyb(usb))
            C.sub(shl, T(xw - 6.4, y0 - 1.0, zb, xw + 6.4, y0 + 4.5, zb + 7.0))
            for gx in (-6.5, 6.5):                                                                   # スピーカーの穴: レールの左右に 3 個ずつ
                for gy in (-4.0, 0.0, 4.0):
                    C.sub(shl, CY((xw + gx, y1 - 12.0 + gy, ZF - 1.5), (xw + gx, y1 - 12.0 + gy, ZF + 1.0), 0.9))                        # プラグを下から差す口
            plug = T(xw - 6.0, y0 + 4.0, zb + 0.2, xw + 6.0, st0 - 1.5, zb + 6.7)                        # まっすぐのプラグ（翼の中に隠れる）
            cab = CY((xw, y0 + 4.0, zb + 3.45), (xw, y0 - 70.0, zb + 3.45), 1.75)
            it.update({'speaker': (spk, 'dot'), 'xiao_stack': (stack, 'pcb'), 'usb_c': (usb, 'metal'), 'usb_plug': (plug, 'dot'), 'cable': (cab, 'cable')})
        it['wing_' + tg] = (shl, 'white')
        zp = 5.0 if side.get('shell') else min(6.5, D / 2.0)
        for n, yp in enumerate(f.get('pads_' + tg, (y0 + 13.0, y1 - 13.0))):                           # パッド: TPU の球（半分は翼に埋まる）
            it['pad_%s%d' % (tg, n + 1)] = (C.tbm.createSphere(C.P(edge + sd * 4.3, yp, ZF - zp), C.cm(4.5)), 'tpu')
    ps = sorted(f['presses'], key=lambda p: p['role'] != 'talk')
    rx = ps[0]['runner_x'] if runner_at is None else runner_at
    sg = f.get('sg', 1)
    ya, yc = sorted((yr - sg * 48.0, yr + sg * 14.0))
    run = C.pill(rx, ya, yc, 28.0, ZF + 2.1, ZF + 15.4, 1.5, 4.0)
    C.sub(run, T(rx - 15.0, yr - LH - 0.3, ZF, rx + 15.0, yr + LH + 0.3, ZF + GAPZ + LD + 0.3))       # 帯の通り道
    it['runner'] = (run, 'white')
    info = dict(L=L, overlap=2 * L - W - 2 * o, snap=round(snap, 2), yr=yr, main=main)
    return it, info


def place(root, name, items, dx=0.0, dy=0.0):
    occ = C.new_occ(root, name)
    for n, (b, col) in items.items():
        C.add(occ.component, C.moved(b, C.mtx(tx=dx, ty=dy)) if (dx or dy) else C.copyb(b), n, C.appearance('v20 %s %s' % (col, COL[col]), COL[col]))
    return occ
