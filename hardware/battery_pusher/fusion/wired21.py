# 有線の固定札 2 個を、帯の前の溝のケーブルでつないだ構成。VL-MWD505。レーン L=150（印刷 178 mm、台 180 に入る）。
# 親機の翼は右。ケーブルは右のレーン（下のレーン）の前の溝を通り、カバーで隠す。札は右のレーンに固定し、上のレーンは札の溝を滑る。
# mech21.py の部品（レーン、爪、段フック、パッド）を使う。座標は mech21 と同じ。
import math
import adsk.core, adsk.fusion

MP = '/Users/atsushi/Desktop/projects/hackathon/JPHacks2026/tka_2601/.claude/worktrees/fusion-smooth-design-f57363/hardware/battery_pusher/fusion/mech21.py'
g = {'__name__': 'mech21_lib'}
exec(compile(open(MP).read(), MP, 'exec'), g)
g['L'] = 150.0
g['g']['COL'].update({'cover': (236, 236, 232), 'ribbon': (40, 44, 52), 'pusher': (250, 250, 250), 'usb': (60, 62, 68)})
tbox, tcyl, sph, uni, sub, rbox, add, des_ = g['tbox'], g['tcyl'], g['sph'], g['uni'], g['sub'], g['rbox'], g['add'], None
app = g['app']
XL, XR, YB, H, D, SH, INS, YR = g['XL'], g['XR'], g['YB'], g['H'], g['D'], g['SH'], g['INS'], g['YR']
L = g['L']
KEYS = ((-44.0, -78.0), (44.0, -78.0))
PUSH_Y = (-86.0, -39.5)
PUSH_W = 28.0


def lane_lower_wired():
    b = g['lane_lower']()
    x0 = XR - L
    sub(b, tbox(x0 + 8.0, YR - 4.2, 7.6, XR + 19.0, YR - 1.3, 10.7))              # 前の溝 2.9×3（ケーブルとカバー）
    return b


def pusher(x, ky):
    y0, y1 = PUSH_Y
    b = rbox(x - PUSH_W / 2, y0, 2.1, x + PUSH_W / 2, y1, 15.9, 5.0)
    sub(b, tbox(x - PUSH_W / 2 - 1, YR - 5.3, 0.0, x + PUSH_W / 2 + 1, YR + 5.3, 10.9))   # 帯の通り道
    uni(b, tcyl((x, ky, 1.0), (x, ky, 2.5), 2.5))                                    # 指（キーの上）
    return b


def build():
    doc = app.activeDocument
    if doc is None or doc.name.replace('*', '').strip() != 'MONBAN_wired_v21':
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        doc.name = 'MONBAN_wired_v21'
    des = adsk.fusion.Design.cast(app.activeProduct)
    if des.designType != adsk.fusion.DesignTypes.DirectDesignType:
        des.designType = adsk.fusion.DesignTypes.DirectDesignType
    root = des.rootComponent
    for i in reversed(range(root.occurrences.count)):
        root.occurrences.item(i).deleteMe()
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component
    c.name = 'wired21_vlmwd505'
    body = rbox(XL, YB, -SH, XR, YB + H, 0, 8.0)
    uni(body, rbox(XL + INS, YB + INS, -D, XR - INS, YB + H - INS, -SH, 2.0))
    add(c, des, body, 'intercom', 'handset')
    add(c, des, rbox(-56, 30 - 32, 0, 56, 30 + 32, 0.3, 3.0), 'screen', 'screen')
    for i, (kx, ky) in enumerate(KEYS):
        add(c, des, rbox(kx - 31, ky - 13, 0, kx + 31, ky + 13, 0.9, 5.0), 'key%d' % i, 'keyhit')
    add(c, des, g['lane_upper'](), 'lane_upper_with_release', 'lane')
    add(c, des, lane_lower_wired(), 'lane_lower_with_teeth', 'lane')
    # 翼（楕円形に近い角丸）。右が親機
    for sd, tg in ((-1, 'L'), (1, 'R')):
        edge = XL if sd < 0 else XR
        xa, xb = sorted((edge + sd * 6.0, edge + sd * 30.0))
        y0, y1 = g['WING_Y']
        add(c, des, rbox(xa, y0, -12.0, xb, y1, 0.0, 11.9), 'wing_' + tg, 'wing')
        add(c, des, g['hook'](sd, edge), 'hook_' + tg, 'hook')
        for n, yp in enumerate(g['PADS']):
            add(c, des, sph((edge + sd * 4.3, yp, -5.0), 4.5), 'pad_%s%d' % (tg, n + 1), 'pad')
    # 右の翼から出る USB-C ケーブル（下へ）
    xc = XR + 18.0
    add(c, des, tcyl((xc, g['WING_Y'][0] + 1.0, -6.0), (xc, g['WING_Y'][0] - 80.0, -6.0), 1.8), 'usb_cable', 'usb')
    # ケーブル（リボン 2.4×0.8）と、カバー（1 mm）
    add(c, des, tbox(KEYS[0][0], YR - 3.95, 7.7, XR + 19.0, YR - 1.55, 8.5), 'ribbon', 'ribbon')
    add(c, des, tbox(KEYS[0][0] + 14.0, YR - 4.1, 9.5, XR + 19.0, YR - 1.4, 10.6), 'cover', 'cover')
    for i, (kx, ky) in enumerate(KEYS):
        add(c, des, pusher(kx, ky), 'pusher%d' % i, 'pusher')
    return c, des


def run(_context):
    c, des = build()
    for r in g['interference'](c, des):
        print(r)
