# MONBAN v17: 概念モデル 3 案（薄く、平らに。左右の箱をやめる。プッシャーは 1 種類・無線・電池式）
#
# 形の決まり: 縦長のカプセル（両端が半円）と、まっすぐな線だけ。左右は、インターホンの側面に沿う「翼」。前面と同じ高さで止まり、前へ出ない。
#
#  D「帯」          : 前面に 1 本の帯（3×10 の平棒を前後に 2 枚重ねる。奥は左から、手前は右から）。プッシャーは帯から下がる薄い札（30×50×12）。
#                      帯の余りは翼の前を通って、翼の外の端で止まる。札は裏のスライドで、帯に対して上下に 22 mm 動く（高さの違うキー用）。
#                      足は「ノギス」と同じ考え方（棒の根元が足の回転を受ける）なので、前面のリップがない。
#  E「アンダーライン」: 前面を横切るものがない。下面に 1 本の線（前後に重ねた 2 本の棒）。線は幅より左右 23 mm ずつ長く、余りはその中に隠れる。
#                      プッシャーの本体は下の線に付き、細い丸棒（ø3.5）だけが前面を上がってキーを押す。オレンジの玉をキーの高さへ滑らせる。
#                      親機は線の下に付く横長のカプセル。
#  F「ランナー」    : D と同じ帯と翼。札は 1 枚だけで、帯の上を走って、押すキーへ行く。ふだんは左の翼の前に止まり、そこで充電する。
#                      ふだんの前面には、帯しか残らない。
#
# 概念モデルなので、内部の部品（サーボ・電池・基板・走行のモーター）と干渉、締め付けの機構（ラチェットを想定）は未設計・未検査。
# 座標: x 右、y 上、z 手前、前面 z = -1、押すキー 1 が原点。
import math
import adsk.core, adsk.fusion
import capsule as C
import cl
import sn
import cx

T = C.tbox
CY = C.tcyl
XR, ZF, PIN, POUT = cl.XR, cl.ZF, cl.PLATE_IN, cl.PLATE_OUT
COL = dict(sn.COL)
COL.update({'white': (250, 250, 247), 'line': (176, 181, 188), 'tpu': (240, 140, 50), 'dot': (60, 62, 68), 'btn': (214, 217, 221)})

L_D = 104.0                 # D・F: 帯が自分の側の縁から出る長さ（W 80〜180 で、重なり 28 以上）
WING_W, WING_H = 24.0, 64.0 # 翼（縁から 6 離れて、幅 24）
TAG_W, TAG_Z = 30.0, 12.3   # 札の幅と厚み（概算: サーボを寝かせ、その下に小さい電池と基板）
TAG_DN, TAG_UP = 10.0, 40.0 # 札は、押す点の 10 下から 40 上まで
D_MIN, D_MAX = 11.0, 33.0   # 押す点から帯の中心までの距離（札の裏のスライドの範囲）
L_E = 126.0                 # E: 下の棒の長さ（W 80 で端がそろう）
FOOT = 23.0                 # E: 線が縁から外へ出る長さ


def hcap(xc, yc, L, h, z0, z1, rb, rf):
    """横長のカプセル（正面から見て、両端が半円）。"""
    b = C.pill(0.0, -L / 2.0, L / 2.0, h, z0, z1, rb, rf)
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.pi / 2.0, adsk.core.Vector3D.create(0, 0, 1), adsk.core.Point3D.create(0, 0, 0))
    C.tbm.transform(b, m)
    return C.moved(b, C.mtx(tx=xc, ty=yc))


def grille(xc, yc, z, rings=((0.0, 1), (3.6, 6), (7.2, 12)), rd=0.85):
    """スピーカーの穴（同心円に並べた点）。"""
    b = None
    for r, n in rings:
        for i in range(n):
            a = 2 * math.pi * i / n + (0.26 if r > 5 else 0.0)
            c = CY((xc + r * math.cos(a), yc + r * math.sin(a), z - 0.5), (xc + r * math.cos(a), yc + r * math.sin(a), z + 0.04), rd)
            if b is None:
                b = c
            else:
                C.uni(b, c)
    return b


def band_and_wings(W, D, yb, yr, big_grille, L=None, dz=0.0, depth=None, top=None):
    """L: 帯 1 枚の長さ。dz: 帯を前面から離す量（キーの出っ張りをよける）。depth: 翼の奥行き（None なら機種の奥行き − 3）。"""
    L = L_D if L is None else L
    xl = XR - W
    items = {}
    y0 = max(yb + 2.0, yr - 0.5 * WING_H - 2.0)
    y1 = y0 + WING_H
    if top is not None and y1 > top - 2.0:
        y1 = top - 2.0
        y0 = y1 - WING_H
    wz0 = ZF - D + 3.0 if depth is None else ZF - depth
    fz = 0.5 if depth is None else (depth / 2.0 + 0.5) / D
    for s in (+1, -1):
        edge = XR if s > 0 else xl
        tag = 'R' if s > 0 else 'L'
        items['wing_' + tag] = (C.pill(edge + s * (PIN + WING_W / 2.0), y0, y1, WING_W, wz0, -1.0, 3.0, 2.5), 'white')
        items.update(cx.pads(s, W, D, (y0 + 13.0, y1 - 13.0), fz, edge + s * PIN))
        items['band_post_' + tag] = (CY((edge + s * 26.0, yr, -1.2), (edge + s * 26.0, yr, 0.8 + dz), 3.0), 'white')
    xg = xl - PIN - WING_W / 2.0
    if big_grille:
        items['grille'] = (grille(xg, y0 + 14.0, -1.0, rings=((0.0, 1), (3.6, 6), (7.2, 12))), 'dot')
    else:
        items['grille'] = (grille(xg, y1 - 9.0, -1.0, rings=((0.0, 1), (3.4, 6))), 'dot')
    items['band_back_from_left'] = (C.rail_bar(xl - 28.0, xl + L, yr - 5.0, 0.6 + dz, yr + 5.0, 3.6 + dz, 1.0), 'line')
    items['band_front_from_right'] = (C.rail_bar(XR - L, XR + 28.0, yr - 5.0, 3.6 + dz, yr + 5.0, 6.6 + dz, 1.0), 'line')
    return items, xg


def tag(kx, ky, name, tip=True):
    out = {name + '_body': (C.pill(kx, ky - TAG_DN, ky + TAG_UP, TAG_W, 0.3, TAG_Z, 1.5, 4.0), 'white'),
           name + '_mark': (CY((kx, ky, TAG_Z - 0.3), (kx, ky, TAG_Z + 0.05), 2.2), 'tpu')}
    if tip:
        out[name + '_tip'] = (CY((kx, ky, ZF + 0.3), (kx, ky, 0.3), 2.6), 'tpu')
    return out


def concept_D(W, H, D, yb, keys, yr=None):
    """帯の高さ yr は、どのキーからも D_MIN〜D_MAX 上にする。"""
    kys = [k[1] for k in keys]
    yr = (max(kys) + D_MIN + min(kys) + D_MAX) / 2.0 if yr is None else yr
    assert max(kys) + D_MIN <= yr + 1e-6 and yr <= min(kys) + D_MAX + 1e-6, 'keys too far apart in height'
    items = cx.body_parts(W, H, D, yb, keys)
    bw, _ = band_and_wings(W, D, yb, yr, True)
    items.update(bw)
    for i, (kx, ky) in enumerate(keys):
        items.update(tag(kx, ky, 'pusher%d' % (i + 1)))
    return items


def concept_E(W, H, D, yb, keys, xm=None):
    xl = XR - W
    xm = (xl + XR) / 2.0 if xm is None else xm
    items = cx.body_parts(W, H, D, yb, keys)
    zb0 = max(ZF - D + 0.6, -15.4)
    for s in (+1, -1):
        edge = XR if s > 0 else xl
        tg = 'R' if s > 0 else 'L'
        xa, xb = sorted((edge - s * 1.0, edge + s * FOOT))
        items['foot_' + tg] = (C.rail_bar(xa, xb, yb - 12.6, zb0, yb, -0.6, 3.0), 'white')
        items['upright_' + tg] = (C.pill(edge + s * 10.0, yb - 12.6, yb + 31.0, 8.0, ZF - D + 3.0, -1.0, 2.0, 2.0), 'white')
        items.update(cx.pads(s, W, D, (yb + 9.0, yb + 24.0), 0.45, edge + s * PIN))
    items['line_back_from_left'] = (C.rail_bar(xl - FOOT + 1.0, xl - FOOT + L_E, yb - 12.2, -15.0, yb - 0.2, -8.0, 1.0), 'line')
    items['line_front_from_right'] = (C.rail_bar(XR + FOOT - L_E, XR + FOOT - 1.0, yb - 12.2, -8.0, yb - 0.2, -1.0, 1.0), 'line')
    ym = yb - 12.4 - 11.0
    items['main'] = (hcap(xm, ym, 56.0, 22.0, max(ZF - D + 1.5, -14.5), -1.0, 2.0, 3.0), 'white')
    items['grille'] = (grille(xm, ym, -1.0, rings=((0.0, 1), (3.6, 6), (7.2, 12))), 'dot')
    for i, (kx, ky) in enumerate(keys):
        n = 'pusher%d_' % (i + 1)
        items[n + 'base'] = (hcap(kx, yb - 6.2, 40.0, 22.0, -0.6, 11.4, 1.5, 4.0), 'white')
        items[n + 'rod'] = (CY((kx, yb + 3.0, 4.2), (kx, ky + 9.0, 4.2), 1.75), 'line')
        items[n + 'bead'] = (CY((kx, ky - 4.0, 4.2), (kx, ky + 4.0, 4.2), 4.0), 'tpu')
        items[n + 'tip'] = (CY((kx, ky, ZF + 0.3), (kx, ky, 1.2), 2.8), 'tpu')
    return items


def concept_F(W, H, D, yb, keys):
    yr = keys[0][1] + (D_MIN + D_MAX) / 2.0
    items = cx.body_parts(W, H, D, yb, keys)
    bw, xg = band_and_wings(W, D, yb, yr, False)
    items.update(bw)
    return items, dict(dock=xg, yk=keys[0][1])


def spec_scene(s, fit, L=120.0):
    """機種表（calc/intercoms.json）の 1 機種に F を当てる。画面とキーは表の位置と出っ張りで作る。戻り値: 部品、検査用の情報。"""
    W, H, D = s['W'], s['H'], s['D']
    roles = set(s['press']) | {'unlock'}
    pp_ = lambda b: (b.get('px', b['cx']), b.get('py', b['cy']))
    keys = [b for b in s['buttons'] if b['role'] in roles]
    sx, sy = XR - W / 2.0, -pp_(keys[0])[1]
    yb = -H / 2.0 + sy
    items = {'intercom_body': (cx.intercom(W, H, D, yb), 'intercom')}
    sc = s.get('screen')
    if sc:
        items['screen'] = (C.rbox(sc[0] - sc[2] / 2 + sx, sc[1] - sc[3] / 2 + sy, ZF, sc[0] + sc[2] / 2 + sx, sc[1] + sc[3] / 2 + sy, ZF + 0.3, 3.0), 'screen')
    btns = {}
    for i, b in enumerate(s['buttons']):
        hu = b.get('h_up', 1.6)
        x, y = b['cx'] + sx, b['cy'] + sy
        if b.get('shape') == 'round':
            body = CY((x, y, ZF), (x, y, ZF + hu), b['w'] / 2.0)
        else:
            r = max(0.3, min(b.get('r', 3), b['h'] / 2 - 0.2, b['w'] / 2 - 0.2))
            body = C.rbox(x - b['w'] / 2, y - b['h'] / 2, ZF, x + b['w'] / 2, y + b['h'] / 2, ZF + hu, r)
        btns[b['label']] = body
        items['btn%d' % i] = (body, 'keyhit' if b['role'] in roles else 'btn')
    yr = yb + fit['band_y_from_bottom']
    sgn = 1.0 if fit['band_side'] == '上' else -1.0
    dz = fit['runner_floor_z'] - 0.3
    bw, xg = band_and_wings(W, D, yb, yr, False, L=L, dz=dz, depth=12.0, top=yb + H)
    items.update(bw)
    yk = yr - sgn * 22.0
    def tag_at(x):
        b = C.pill(x, yk - TAG_DN, yk + TAG_UP, TAG_W, 0.3, TAG_Z, 1.5, 4.0)
        if sgn < 0:
            b = C.moved(b, C.mtx(ty=-(TAG_UP - TAG_DN)))
        return C.moved(b, C.mtx(tz=dz))
    dock = tag_at(xg)
    items['runner_docked'] = (dock, 'white')
    info = dict(btns=btns, tags=[(k['label'], tag_at(pp_(k)[0] + sx)) for k in keys], dock=dock, yr=yr, yb=yb, dz=dz,
                wings=[bw['wing_L'][0], bw['wing_R'][0]], bands=[bw['band_back_from_left'][0], bw['band_front_from_right'][0]],
                body=items['intercom_body'][0], screen=items.get('screen', (None,))[0],
                sweep=T(xg, min(yk - sgn * TAG_DN, yk + sgn * TAG_UP), 0.3 + dz, max(pp_(k)[0] for k in keys) + sx + TAG_W / 2,
                        max(yk - sgn * TAG_DN, yk + sgn * TAG_UP), TAG_Z + dz))
    return items, info


BANDS18 = {'S': 70.0, 'L': 120.0}


def spec_scene18(s, f):
    """v18: 機種表の 1 機種に、calc/check_v18.py が決めた配置（帯の高さ、指の長さ、床、翼の位置）でランナーを当てる。
    札は最初に押すキーの上に置く。戻り値: 部品、検査用の情報。座標は機種の中心が (XR − W/2, 0)。"""
    W, H, D = s['W'], s['H'], s['D']
    sx, yb, xl = XR - W / 2.0, -H / 2.0, XR - W
    side = f.get('side') or {}
    if side.get('shell'):                                     # 調査で分かった段付きの断面: 前の殻 + 引っ込んだ後ろの箱
        sh, ins, rc = float(side['shell']), float(side.get('inset') or 0.0), float(s.get('rc', 7))
        body = C.rbox(xl, yb, ZF - sh, XR, yb + H, ZF, rc)
        C.uni(body, C.rbox(xl + ins, yb + ins, ZF - D, XR - ins, yb + H - ins, ZF - sh, max(rc - ins, 1.0)))
    else:                                                     # 断面が分からない機種: 傾き 5° の仮の形
        body = cx.intercom(W, H, D, yb)
    items = {'intercom_body': (body, 'intercom')}
    sc = s.get('screen')
    if sc:
        items['screen'] = (C.rbox(sc[0] - sc[2] / 2 + sx, sc[1] - sc[3] / 2, ZF, sc[0] + sc[2] / 2 + sx, sc[1] + sc[3] / 2, ZF + 0.3, 3.0), 'screen')
    roles = set(s['press']) | {'unlock'}
    btns, hup = {}, {}
    for i, b in enumerate(s['buttons']):
        hu = b.get('h_up', 1.6)
        x, y = b['cx'] + sx, b['cy']
        if b.get('shape') == 'round':
            body = CY((x, y, ZF), (x, y, ZF + hu), b['w'] / 2.0)
        else:
            r = max(0.3, min(b.get('r', 3), b['h'] / 2 - 0.2, b['w'] / 2 - 0.2))
            body = C.rbox(x - b['w'] / 2, y - b['h'] / 2, ZF, x + b['w'] / 2, y + b['h'] / 2, ZF + hu, r)
        btns[b['label']], hup[b['label']] = body, hu
        items['btn%d' % i] = (body, 'keyhit' if b['role'] in roles else 'btn')
    st = s.get('stand')
    stand = None
    if st:                                                    # 充電台: 幅と縁の高さだけの粗い箱（奥行きと形は未確認）
        stand = C.rail_bar(-st['W'] / 2 + sx, st['W'] / 2 + sx, yb - st['lift'], ZF - D - 12.0, yb - st['lift'] + 21.0, ZF + 7.0, 4.0)
        items['stand'] = (stand, 'btn')
    yr, sg, fz, L = f['band_y'], f['sg'], f['floor_z'], BANDS18[f['band_kit']]
    wings = []
    main = f.get('main_side') or 'L'
    for sd in (+1, -1):
        edge = XR if sd > 0 else xl
        tg = 'R' if sd > 0 else 'L'
        y0, y1 = f.get('wing_y' + tg, f['wing_y'])
        if tg == main:
            gy = y1 - 9.0 if yr < (y0 + y1) / 2 else y0 + 9.0
            items['grille'] = (grille(edge + sd * (PIN + WING_W / 2.0), gy, -1.0, rings=((0.0, 1), (3.4, 6))), 'dot')
        w = C.pill(edge + sd * (PIN + WING_W / 2.0), y0, y1, WING_W, ZF - 12.0, -1.0, 3.0, 2.5)
        wings.append(w)
        items['wing_' + tg] = (w, 'white')
        items.update(cx.pads(sd, W, D, tuple(f.get('pads_' + tg, (y0 + 13.0, y1 - 13.0))), 6.5 / D, edge + sd * PIN))
        items['band_post_' + tg] = (CY((edge + sd * 26.0, yr, -1.2), (edge + sd * 26.0, yr, fz + 0.5), 3.0), 'white')
    xg = (xl - PIN - WING_W / 2.0) if main == 'L' else (XR + PIN + WING_W / 2.0)      # 札が止まる場所 = 親機の翼の前
    bands = [C.rail_bar(xl - 28.0, xl + L, yr - 5.0, fz + 0.3, yr + 5.0, fz + 3.3, 1.0),
             C.rail_bar(XR - L, XR + 28.0, yr - 5.0, fz + 3.3, yr + 5.0, fz + 6.3, 1.0)]
    items['band_back_from_left'], items['band_front_from_right'] = (bands[0], 'line'), (bands[1], 'line')
    ya, yc = sorted((yr - sg * 48.0, yr + sg * 14.0))

    def tag_at(x):
        return C.pill(x, ya, yc, 28.0, fz, fz + 12.3, 1.5, 4.0)
    ps = sorted(f['presses'], key=lambda p: p['role'] != 'talk')
    p0 = ps[0]
    items['runner_tag'] = (tag_at(p0['runner_x'] + sx), 'white')
    items['runner_mark'] = (CY((p0['x'] + sx, p0['y'], fz + 12.0), (p0['x'] + sx, p0['y'], fz + 12.35), 2.2), 'tpu')
    items['runner_tip'] = (CY((p0['x'] + sx, p0['y'], ZF + hup[p0['label']]), (p0['x'] + sx, p0['y'], fz + 0.1), 2.6), 'tpu')
    xs = [p['runner_x'] + sx for p in f['presses']]
    info = dict(btns=btns, tags=[(p['label'], tag_at(p['runner_x'] + sx)) for p in f['presses']], dock=tag_at(xg), wings=wings, bands=bands,
                body=items['intercom_body'][0], stand=stand, sweep=T(min(xs + [xg]) - 14.0, ya, fz, max(xs + [xg]) + 14.0, yc, fz + 12.3))
    return items, info


def place(root, name, items, dy=0.0, dx=0.0):
    occ = C.new_occ(root, name)
    for n, (b, col) in items.items():
        body = C.moved(b, C.mtx(tx=dx, ty=dy)) if (dy or dx) else C.copyb(b)
        C.add(occ.component, body, n, C.appearance('cx2 %s %s' % (col, COL[col]), COL[col]))
    return occ
