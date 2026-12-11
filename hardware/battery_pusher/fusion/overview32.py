# 複数のインターホンに取り付けた全体図（v31 の形、部品の中身は入れない）。確認をお願いするときは、この全体図を付ける。
# 親機が左の機種（main_side=L）は、取り付け部を 180° 回して使うので、取り付け部の座標で作り、最後に全体を 180° 回す。
import json, math
import adsk.core, adsk.fusion

F31 = '/Users/atsushi/Desktop/projects/hackathon/JPHacks2026/tka_2601/.claude/worktrees/fusion-smooth-design-f57363/hardware/battery_pusher/fusion/full32.py'
g = {'__name__': 'full31_lib'}
exec(compile(open(F31).read(), F31, 'exec'), g)
tbox, tcyl, sph, uni, sub, rbox, add, app, tbm, cm, P = (g[n] for n in ('tbox', 'tcyl', 'sph', 'uni', 'sub', 'rbox', 'add', 'app', 'tbm', 'cm', 'P'))
inter, horn, tunnel, rround, rbox_x, tail = (g[n] for n in ('inter', 'horn', 'tunnel', 'rround', 'rbox_x', 'tail'))
g['g']['COL'].update({'sponge': (222, 186, 84)})
CALC = '/Users/atsushi/Desktop/projects/hackathon/JPHacks2026/tka_2601/.claude/worktrees/fusion-smooth-design-f57363/hardware/battery_pusher/calc/'
FIT = {x['id']: x for x in json.load(open(CALC + 'results/fit_v20.json'))['blade 5×10']}
ICS = json.load(open(CALC + 'intercoms.json'))
# 11/24 ユーザー決定: VS-MGE20 は通話キーだけ押す。レールがキーの下側に来るので、取り付け部ごと 180° 回す（親機が左と同じ扱い）
FIT['vsmge20']['main_side'] = 'L'; FIT['vsmge20']['fit']['main_side'] = 'L'
FIT['vsmge20']['fit']['presses'] = [p for p in FIT['vsmge20']['fit']['presses'] if p.get('role') == 'talk']
for p in FIT['vsmge20']['fit']['presses']: p['y'] = -20.0; p['h'] = 12.0          # 実測（マニュアル p.10 の正面図）。通話キーの高さは 12 mm
# 採用する帯 A の長さ（calc/results/column_sweep.md の strict のキット割り当て。gbm2ms は L_A_req=132.5 で、左の根元の下をくぐらせる）
KIT = {'vlme30': 115, 'vlmwd302': 130, 'vlmwd505': 150, 'wk2me': 140, 'vlx70': 170, 'vlmwh705': 200, 'js1me': 115, 'gbm2ms': 135,
       'vlme50': 150, 'vsmge20': 92, 'jq1me': 115, 'ws2med': 115, 'dearis': 170}
ROUGH = 'rough'


def model_params(mid):
    x = FIT[mid]
    f = x['fit']
    ic = ICS[mid]
    rot = (x.get('main_side') == 'L')
    sgn = -1.0 if rot else 1.0
    side = f.get('side') or {}
    sh = side.get('shell') or 14.0
    ins = side.get('inset') or 3.0
    keys = [(sgn * p['runner_x'], p['reach']) for p in f['presses'] if p.get('role', p.get('label')) in ('talk', 'end', '通話／終了')]
    btn = []
    for b in ic['buttons']:
        btn.append(dict(cx=sgn * b['cx'], cy=sgn * b['cy'], w=b['w'], h=b['h'], shape=b.get('shape', 'rect')))
    sc = ic.get('screen')
    return dict(id=mid, name=ic['name'], W=float(f['W']), H=float(f['H']), D=float(f['D']), SH=float(sh), INS=float(ins), rc=float(ic.get('rc', 8)),
                wing_y=tuple(sorted((sgn * f['wing_y'][0], sgn * f['wing_y'][1]))), YR=sgn * float(f['band_y']), rot=rot, buttons=btn, screen=(None if not sc else (sgn * sc[0], sgn * sc[1], sc[2], sc[3])),
                pushers=keys, LA=float(KIT.get(mid, 150)), reach=max(r for _, r in keys))


# ---- 札を1種類（指の距離 PEB_REACH 固定）にした配置。レールの y を機種ごとに決め直す（calc/reach_fixed.py と同じ条件）
PEB_REACH = 31.0
# 帯 A・帯 B のキット長（calc/fixed_sweep.py、12 機種）
KIT_A_FIXED = {'vlme30': 134, 'js1me': 134, 'jl1m': 134, 'jq1me': 134, 'ws2med': 134, 'vlmwd302': 155, 'wk2me': 155, 'vlme50': 155,
               'vlmwd505': 177, 'dearis': 177, 'vlx70': 177, 'vlmwh705': 222, 'vsmge20': 92}
KIT_B_FIXED = {'vlme30': 35, 'js1me': 35, 'vsmge20': 35, 'jl1m': 120, 'jq1me': 120, 'ws2med': 120, 'wk2me': 120, 'vlmwd302': 120,
               'vlmwd505': 120, 'vlme50': 120, 'vlx70': 170, 'dearis': 170, 'vlmwh705': 200}
BODY_MARGIN = {'vsmge20': 1.0}                      # レールの端と本体端の余裕。VS-MGE20 は下の段のキーの下が 13 mm しかなく、1 mm に詰める（実測 11/24）
SLANT = {'vsmge20': 4.0}                            # 仮定（11/24）: 側面は前が広い。片側の傾き t mm / 翼の奥行き 12 mm。実測ではない。calc/slant_pad.py
FINGER_DX = 10.2                                    # 札の中心から指までの x（full31 の指の位置）


def model_params_fixed(mid):
    x = FIT[mid]; f = x['fit']; ic = ICS[mid]
    rot = (x.get('main_side') == 'L'); sgn = -1.0 if rot else 1.0
    R, C, M = 5.5, 1.0, 2.0
    pr = [p for p in f['presses'] if p.get('role', p.get('label')) in ('talk', 'end', 'unlock', '通話／終了')] or f['presses']
    bands = [(b['cy'] - b['h'] / 2, b['cy'] + b['h'] / 2) for b in ic['buttons']]
    sc = ic.get('screen')
    if sc:
        bands.append((sc[1] - sc[3] / 2, sc[1] + sc[3] / 2))
    H = float(f['H'])
    lo = max(p['y'] - p['h'] / 2 + M for p in pr); hi = min(p['y'] + p['h'] / 2 - M for p in pr)
    c0 = sum(p['y'] for p in pr) / len(pr)
    band = None
    cands = sorted([lo + i * 0.25 for i in range(int((hi - lo) / 0.25) + 1)], key=lambda v: abs(v - c0)) if lo <= hi else []
    for yh in cands:
        yr = yh + (-PEB_REACH if rot else PEB_REACH)       # 親機が左の機種は取り付け部ごと 180° 回すので、実際の向きではレールがキーの下側
        if abs(yr) + R <= H / 2 - BODY_MARGIN.get(mid, 3.0) + 1e-6 and all(yr + R + C <= b0 + 1e-6 or yr - R - C >= b1 - 1e-6 for b0, b1 in bands):
            band = yr
            break
    if band is None:
        return None
    m = model_params(mid)
    m['YR'] = sgn * band
    m['wing_y'] = tuple(sorted((sgn * (band - 35.0), sgn * (band + 35.0))))
    m['pushers'] = [(sgn * p['x'] - FINGER_DX, PEB_REACH) for p in pr]
    W = m['W']
    xpmin = min(px for px, _ in m['pushers'])
    la = (W / 2 - (xpmin - 20.0)) - 0.0
    m['LA'] = float(KIT_A_FIXED.get(mid) or math.ceil(la / 5.0) * 5)
    if mid in KIT_B_FIXED:
        m['LB'] = float(KIT_B_FIXED[mid])
    m['reach'] = PEB_REACH
    m['slant'] = SLANT.get(mid, 0.0)
    return m


def make_model(des, root, m, ox, oy):
    G = g
    W, H, D, SH, INS, YR = m['W'], m['H'], m['D'], m['SH'], m['INS'], m['YR']
    G['YR'] = YR
    ZC, R, SG = G['ZC'], G['R'], G['SG']
    XL, XR, YB = -W / 2, W / 2, -H / 2
    LA = m['LA']
    LB = m.get('LB') or min(LA, W - 10.0, 150.0)
    XC_OFF = G['XC_OFF']
    XC_OFF_R = G['XC_OFF_R']
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component
    c.name = 'ov_' + m['id']
    body = rbox(XL, YB, -SH, XR, YB + H, 0, m['rc'])
    uni(body, rbox(XL + INS, YB + INS, -D, XR - INS, YB + H - INS, -SH, 2.0))
    t_sl = m.get('slant', 0.0)
    cutb = {}
    if t_sl > 0:
        th = math.atan(t_sl / 12.0)
        for sd in (-1, 1):
            edge_ = XL if sd < 0 else XR
            cb = tbox(min(edge_, edge_ + sd * 60.0), YB - 5.0, -80.0, max(edge_, edge_ + sd * 60.0), YB + H + 5.0, 40.0)
            mr = adsk.core.Matrix3D.create()
            mr.setToRotation(sd * th, adsk.core.Vector3D.create(0, 1, 0), P(edge_, 0, 0))
            tbm.transform(cb, mr)
            cutb[sd] = cb
            sub(body, tbm.copy(cb))
    add(c, des, body, 'intercom', 'body')
    if m['screen']:
        cx, cy, w, h = m['screen']
        add(c, des, rbox(cx - w / 2, cy - h / 2, 0, cx + w / 2, cy + h / 2, 0.3, 3.0), 'screen', 'screen')
    for i, b in enumerate(m['buttons']):
        if b['shape'] == 'round':
            add(c, des, tcyl((b['cx'], b['cy'], 0), (b['cx'], b['cy'], 0.9), b['w'] / 2), 'key%d' % i, 'keygrey')
        else:
            add(c, des, rbox(b['cx'] - b['w'] / 2, b['cy'] - b['h'] / 2, 0, b['cx'] + b['w'] / 2, b['cy'] + b['h'] / 2, 0.9, max(0.3, min(5.0, b['h'] / 2 - 0.2))), 'key%d' % i, 'keygrey')
    y0, y1 = m['wing_y']
    wings = {}
    for sd, tg in ((-1, 'L'), (1, 'R')):
        edge = XL if sd < 0 else XR
        xa, xb = sorted((edge + sd * G['LINER'], edge + sd * (G['LINER'] + (G['WING_WR'] if sd > 0 else G['WING_W']))))
        w_ = rround(xa, y0, -12.0, xb, (y1 + 3.2) if sd > 0 else y1, 0.0, 2.5, 11.9)
        la, lb = sorted((edge, edge + sd * G['LINER']))
        if sd in cutb:
            lw = tbox(min(edge - sd * 12.0, edge + sd * G['LINER']), y0 + 13.0, -9.4, max(edge - sd * 12.0, edge + sd * G['LINER']), y1 - 13.0, -2.6)
            inter(lw, tbm.copy(cutb[sd]))
            add(c, des, lw, 'sponge_wedge_' + tg, 'sponge')
        else:
            add(c, des, rbox_x(la, lb, y0 + 13.0, y1 - 13.0, -9.4, -2.6, 3.4), 'liner_' + tg, 'padtpu')
        wings[tg] = w_
    XCR, XCL = XR + XC_OFF_R, XL - XC_OFF
    xt, org = XL + LB, XR - LA
    nkA, x2A = horn(XCR, -1, (18.0 + XC_OFF_R - XC_OFF) / 18.0)
    sub(nkA, tbox(x2A - 1.0, YR - SG, -30, x2A + 5.0, YR + 30, 40))
    uni(nkA, inter(sph((x2A + 5.0, YR, ZC), R), tbox(x2A - 1.0, YR - SG, -30, x2A + 5.0, YR + 30, 40)))
    lowerA = inter(uni(tcyl((x2A + 0.5, YR, ZC), (org + R, YR, ZC), R), sph((org + R, YR, ZC), R)), tbox(-400, YR - 30, -30, 400, YR - SG, 40))
    uni(lowerA, G['rib_key'](org + R, x2A + 3.0, 3.0, 1.5))
    A = uni(nkA, lowerA)
    nkB, x2B = horn(XCL, 1)
    nkB = inter(nkB, tbox(-400, YR + SG, -30, 400, YR + 30, 40))
    upperB = inter(uni(tcyl((x2B - 0.5, YR, ZC), (xt - R, YR, ZC), R), sph((xt - R, YR, ZC), R)), tbox(-400, YR + SG, -30, 400, YR + 30, 40))
    B = uni(nkB, upperB)
    wR = wings['R']
    uni(wR, A)
    add(c, des, wR, 'wing_A_main', 'colA')
    add(c, des, tail(XCR, y0), 'usb_tail', 'cable')
    wL = wings['L']
    uni(wL, B)
    uni(wL, tbox(xt - 4.0, YR + 1.3, ZC + 1.9, xt - 1.0, YR + 2.4, 12.8))
    uni(wL, tbox(xt - 4.05, YR + 0.8, 11.7, xt - 0.15, YR + 3.2, 15.6), tcyl((xt - 4.05, YR + 0.8, 13.65), (xt - 4.05, YR + 3.2, 13.65), 1.95),
        tcyl((xt - 0.15, YR + 0.8, 13.65), (xt - 0.15, YR + 3.2, 13.65), 1.95))
    add(c, des, wL, 'wing_B_tab', 'colB')
    for i, (px, reach) in enumerate(m['pushers']):
        fy = YR - reach
        p = rround(px - 14.0, fy - 11.7, 2.1, px + 14.0, YR + 7.5, 15.9, 3.0, 7.0)
        sub(p, tunnel(px))
        add(c, des, p, 'pusher%d' % i, 'pusher')
    mt = adsk.core.Matrix3D.create()
    if m['rot']:
        mt.setToRotation(math.pi, adsk.core.Vector3D.create(0, 0, 1), adsk.core.Point3D.create(0, 0, 0))
    tr = adsk.core.Matrix3D.create()
    tr.translation = adsk.core.Vector3D.create(ox / 10.0, oy / 10.0, 0)
    mt.transformBy(tr)
    occ.transform = mt
    return occ


def build_overview(ids, ncol=3, dx=300.0, dy=290.0, fixed=False):
    doc = app.activeDocument
    if doc is None or doc.name.replace('*', '').strip() != 'MONBAN_overview_v32':
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        doc.name = 'MONBAN_overview_v32'
    des = adsk.fusion.Design.cast(app.activeProduct)
    des.designType = adsk.fusion.DesignTypes.DirectDesignType
    root = des.rootComponent
    for i in reversed(range(root.occurrences.count)):
        root.occurrences.item(i).deleteMe()
    out = []
    for n, mid in enumerate(ids):
        m = model_params_fixed(mid) if fixed else model_params(mid)
        if m is None:
            out.append((mid, 'no place'))
            continue
        make_model(des, root, m, (n % ncol) * dx, -(n // ncol) * dy)
        out.append((mid, m['W'], m['LA'], m['rot'], m['wing_y']))
    return out
