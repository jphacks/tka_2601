# MONBAN v19: 帯を「入れ子の平たい真鍮角パイプ」で作る。留めはダイヤルでワイヤーを巻く。翼の中に実部品を入れる。
#
#  帯     : 外 K&S 8268（9.53×4.76、肉厚 0.36）を親機の翼に固定。内 K&S 8266（7.94×3.97）を反対の翼に固定。内が外の中を滑る。
#           札は外側だけに触れる。外のパイプの先で、前後 0.4、上下 0.36〜1.24 の段差（内は自重で下に寄る）。
#  つなぎ : 親機側は、パイプの端に差す栓（15 mm）と、端のふた、背面のひれ（札の裏の爪の間を通る幅 5）。反対側は、端を外から包む受け。
#  留め   : PE ライン ø0.8 を、親機側の栓から 2 本のパイプの中を通し、反対の翼の中の巻き取り軸（ø8）へ。ダイヤル（ø18）と爪車（ø13）。
#  親機   : XIAO + 追加基板の重ね、スピーカー ø20×4、コンデンサ ø8×9、USB-C は翼の下の端から。
# 座標: x 右、y 上、z 手前、前面 z = -1。親機の翼は右、巻き取りの翼は左（左右は入れ替えられる）。寸法 mm。
import adsk.core, adsk.fusion
import capsule as C
import cx, cx2

T, CY = C.tbox, C.tcyl
XR, ZF, PIN = cx2.XR, cx2.ZF, cx2.PIN
OUT = (9.53, 4.76, 0.36)      # 外のパイプ: 高さ、厚み、肉厚
INN = (7.94, 3.97, 0.36)
LO, LI, ROOT, RF = 112.0, 112.0, 30.0, 22.0   # RF: 反対側は翼の中ほどで受ける（ワイヤーが翼の中へ下りる）
WING_W, WING_H, WING_D, WALL = 24.0, 64.0, 12.0, 1.2
COL = dict(cx2.COL)
COL.update({'brass': (201, 168, 96), 'wire': (40, 44, 52), 'pcb': (38, 92, 62), 'metal': (150, 154, 160), 'dial': (236, 236, 232)})


def tube(x0, x1, yc, zc, sec):
    h, t, w = sec
    b = T(x0, yc - h / 2, zc - t / 2, x1, yc + h / 2, zc + t / 2)
    C.sub(b, T(x0 - 1, yc - h / 2 + w, zc - t / 2 + w, x1 + 1, yc + h / 2 - w, zc + t / 2 - w))
    return b


def shell(xc, y0, y1):
    """翼の殻（中は空洞）。"""
    b = C.pill(xc, y0, y1, WING_W, ZF - WING_D, ZF, 3.0, 2.5)
    C.sub(b, C.pill(xc, y0 + WALL, y1 - WALL, WING_W - 2 * WALL, ZF - WING_D + WALL, ZF - 1.0, 1.0, 1.0))
    return b


def scene(s, f):
    """戻り値: 部品 {名前: (形, 色)}、検査用の情報。"""
    W, H, D = s['W'], s['H'], s['D']
    xl, yb = XR - W, -H / 2.0
    yr, fz = f['band_y'], f['floor_z']
    zc = fz + 0.3 + OUT[1] / 2.0                               # 帯の中心（前後）
    it = {}
    side = f.get('side') or {}
    sh, ins = float(side.get('shell') or D), float(side.get('inset') or 0.0)
    body = C.rbox(xl, yb, ZF - sh, XR, yb + H, ZF, 7.0)
    if ins:
        C.uni(body, C.rbox(xl + ins, yb + ins, ZF - D, XR - ins, yb + H - ins, ZF - sh, 2.0))
    it['intercom'] = (body, 'intercom')
    for i, b in enumerate(s['buttons']):
        hu = b.get('h_up') or 1.6
        x, y = b['cx'] + XR - W / 2.0, b['cy']
        it['key%d' % i] = (C.rbox(x - b['w'] / 2, y - b['h'] / 2, ZF, x + b['w'] / 2, y + b['h'] / 2, ZF + hu, 3.0), 'keyhit')
    # --- 帯
    yin = yr - (OUT[0] / 2 - OUT[2]) + INN[0] / 2             # 内は外の穴の底に乗る
    outer = tube(XR - LO, XR + ROOT, yr, zc, OUT)
    inner = tube(xl - RF, xl + LI, yin, zc, INN)
    it['tube_outer'], it['tube_inner'] = (outer, 'brass'), (inner, 'brass')
    # --- 親機の翼（右）
    y0, y1 = f.get('wing_yR', f['wing_y'])
    xm = XR + PIN + WING_W / 2.0
    it['main_shell'] = (shell(xm, y0, y1), 'white')
    hi, ti = OUT[0] - 2 * OUT[2], OUT[1] - 2 * OUT[2]
    plug = T(XR + ROOT - 15.0, yr - hi / 2, zc - ti / 2, XR + ROOT, yr + hi / 2, zc + ti / 2)            # パイプの中の栓
    C.uni(plug, T(XR + ROOT, yr - OUT[0] / 2 - 1.0, ZF, XR + ROOT + 2.0, yr + OUT[0] / 2 + 1.0, zc + OUT[1] / 2 + 1.0))   # 端のふた（翼の前面から立つ）
    fin = T(XR + 8.0, yr - 2.5, ZF, XR + ROOT, yr + 2.5, zc - OUT[1] / 2)                                # 背面のひれ
    it['main_plug_cap'], it['main_fin'] = (plug, 'white'), (fin, 'white')
    zb = ZF - WING_D + WALL                                    # 空洞の奥の面
    spk = CY((xm, y1 - 12.0, ZF - 1.0 - 4.0), (xm, y1 - 12.0, ZF - 1.0), 10.0)
    st0 = y0 + 8.5                                             # XIAO の重ねの下端
    stack = T(xm - 8.89, st0, zb, xm + 8.89, st0 + 21.135, zb + 6.8)
    usb = T(xm - 4.47, st0 - 1.5, zb + 1.3, xm + 4.47, st0 - 1.5 + 7.35, zb + 1.3 + 3.2)
    plugc = T(xm - 6.0, y0 - 14.0, zb + 0.2, xm + 6.0, st0 - 1.5, zb + 0.2 + 6.5)                         # USB-C のプラグ（外形 12×6.5）
    cap = CY((xm - 4.5, st0 + 21.135 + 5.0, zb + 4.2), (xm + 4.5, st0 + 21.135 + 5.0, zb + 4.2), 4.0)
    C.sub(stack, C.copyb(usb))                                                                       # USB-C は重ねの下の切り欠きに載る
    ms = it['main_shell'][0]
    C.sub(ms, T(xm - 6.4, y0 - 1.0, zb, xm + 6.4, st0, zb + 7.0))                                    # プラグの口（翼の下の端）
    for k in range(7):                                                                               # スピーカーの穴
        import math
        r, a = (0.0, 0.0) if k == 0 else (3.4, math.radians(60 * k))
        C.sub(ms, CY((xm + r * math.cos(a), y1 - 12.0 + r * math.sin(a), ZF - 1.5), (xm + r * math.cos(a), y1 - 12.0 + r * math.sin(a), ZF + 1.0), 0.8))
    it['speaker'], it['xiao_stack'], it['usb_c'], it['usb_plug'], it['cap_470uF'] = (spk, 'dot'), (stack, 'pcb'), (usb, 'metal'), (plugc, 'dot'), (cap, 'dot')
    # --- 巻き取りの翼（左）
    y0l, y1l = f.get('wing_yL', f['wing_y'])
    xf = xl - PIN - WING_W / 2.0
    it['far_shell'] = (shell(xf, y0l, y1l), 'white')
    sock = T(xl - RF - 2.0, yin - INN[0] / 2 - 1.5, ZF, xl - RF + 9.0, yin + INN[0] / 2 + 1.5, zc + INN[1] / 2 + 1.5)   # 端を外から包む受け
    C.sub(sock, T(xl - RF, yin - INN[0] / 2, zc - INN[1] / 2, xl - RF + 10.0, yin + INN[0] / 2, zc + INN[1] / 2))
    C.sub(sock, T(xl - RF - 1.8, yin - 0.8, ZF - 0.1, xl - RF, yin + 0.8, zc + 0.8))                 # ワイヤーが曲がって下りる溝
    it['far_socket'] = (sock, 'white')
    yd = yr + 17.0                                             # ダイヤルの軸（受けの上）
    it['spool'] = (CY((xf, yd, zb + 0.4), (xf, yd, zb + 4.4), 4.0), 'metal')
    it['ratchet'] = (CY((xf, yd, zb + 4.4), (xf, yd, zb + 7.4), 6.5), 'dial')
    it['pawl'] = (T(xf + 6.6, yd - 1.2, zb + 4.4, xf + 10.0, yd + 6.0, zb + 7.4), 'tpu')
    fs = it['far_shell'][0]
    C.sub(fs, CY((xf, yd, ZF - 1.5), (xf, yd, ZF + 1.0), 2.8))                                        # ダイヤルの軸の穴
    C.sub(fs, CY((xl - RF - 1.0, yin, ZF - 1.5), (xl - RF - 1.0, yin, ZF + 1.0), 0.8))            # ワイヤーの穴
    knob = CY((xf, yd, ZF + 0.2), (xf, yd, ZF + 2.7), 9.0)
    C.uni(knob, CY((xf, yd, zb + 7.4), (xf, yd, ZF + 0.2), 2.5))
    C.sub(knob, T(xf - 7.0, yd - 0.9, ZF + 1.5, xf + 7.0, yd + 0.9, ZF + 3.0))                           # コインの溝
    it['dial_knob'] = (knob, 'dial')
    # --- ワイヤー: 親機の栓 → パイプの中 → 受け → 翼の中 → 巻き取り軸
    xa, xe = XR + ROOT - 15.0, xl - RF - 1.0
    w = CY((xa, yin, zc), (xe, yin, zc), 0.4)
    C.uni(w, CY((xe, yin, zc), (xe, yin, zb + 2.4), 0.4))
    C.uni(w, CY((xe, yin, zb + 2.4), (xf + 4.4, yd, zb + 2.4), 0.4))
    it['wire'] = (w, 'wire')
    # --- パッド
    for sd, tg in ((+1, 'R'), (-1, 'L')):
        edge = XR if sd > 0 else xl
        a, b2 = f.get('wing_y' + tg, f['wing_y'])
        it.update(cx.pads(sd, W, D, tuple(f.get('pads_' + tg, (a + 13.0, b2 - 13.0))), 6.5 / D, edge + sd * PIN))
    info = dict(overlap=xl + LI - (XR - LO), zc=zc, yr=yr, yin=yin, dock=(XR + 2.0, XR + ROOT), xm=xm, xf=xf, yd=yd)
    return it, info


def place(root, name, items, names=None):
    occ = C.new_occ(root, name)
    for n, (b, col) in items.items():
        if names is None or n in names:
            C.add(occ.component, C.copyb(b), n, C.appearance('v19 %s %s' % (col, COL[col]), COL[col]))
    return occ
