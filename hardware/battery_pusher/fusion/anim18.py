# MONBAN v18: ランナーの動きを Fusion のモデルでコマ撮りする（説明用の動画）
#
# cx2.spec_scene18 の部品を、動く単位ごとの部品（オカレンス）に分ける。
#   left   : 左の翼、左のパッド、奥の帯（左の翼に固定）
#   right  : 右の翼、右のパッド、手前の帯（右の翼に固定）
#   runner : 札        tip : 指（札の中から出る棒）       key<i> : 押されるキー        intercom : それ以外
# 動かすのは位置だけ。締め付けのロック、札の走行、指を動かす機構は未設計なので、形には入っていない。
# 指の棒は説明用に、札の中まで伸ばして描く（実際の指の形は未設計）。キーの沈みは仮の値。
import json, os
import adsk.core, adsk.fusion
import capsule as C
import cx2

XR, ZF = cx2.XR, cx2.ZF
KEY_TRAVEL = 0.6            # キーの沈み（仮）
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'calc')


def load(mid):
    s = json.load(open(os.path.join(BASE, 'intercoms.json')))[mid]
    f = {x['id']: x for x in json.load(open(os.path.join(BASE, 'results', 'fit_v18.json')))}[mid]
    return s, f


def meta(mid):
    s, f = load(mid)
    ps = sorted(f['presses'], key=lambda p: p['role'] != 'talk')
    hup = {b['label']: (b.get('h_up') or 1.6) for b in s['buttons']}
    keys = {b['label']: 'key%d' % i for i, b in enumerate(s['buttons']) if b['label'] in [p['label'] for p in ps]}
    return dict(s=s, f=f, ps=ps, x0=ps[0]['runner_x'], dock=f['dock_x'], fz=f['floor_z'], keys=keys,
                gap=f['floor_z'] - (ZF + hup[ps[0]['label']]), open_max=(2 * cx2.BANDS18[f['band_kit']] - 28.0 - s['W']) / 2.0)


def group_of(name, main, keyset):
    if name.startswith(('wing_L', 'pad_L', 'band_post_L')) or name == 'band_back_from_left':
        return 'left'
    if name.startswith(('wing_R', 'pad_R', 'band_post_R')) or name == 'band_front_from_right':
        return 'right'
    if name == 'grille':
        return 'left' if main == 'L' else 'right'
    if name in ('runner_tag', 'runner_mark'):
        return 'runner'
    if name == 'runner_tip':
        return 'tip'
    if name.startswith('btn') and ('key' + name[3:]) in keyset:
        return 'key' + name[3:]
    return 'intercom'


def build(root, mid):
    """機種 1 つを、中心が原点になるように置く。部品名は '<機種>:<単位>'。"""
    m = meta(mid)
    s, f = m['s'], m['f']
    items, _info = cx2.spec_scene18(s, f)
    p0 = m['ps'][0]
    sx = XR - s['W'] / 2.0
    hu = m['fz'] - m['gap'] - ZF
    items['runner_tip'] = (cx2.CY((p0['x'] + sx, p0['y'], ZF + hu), (p0['x'] + sx, p0['y'], m['fz'] + 9.0), 2.6), 'tpu')
    occs = {}
    keyset = set(m['keys'].values())
    for n, (b, col) in items.items():
        g = group_of(n, f.get('main_side') or 'L', keyset)
        if g not in occs:
            occs[g] = C.new_occ(root, '%s:%s' % (mid, g))
        C.add(occs[g].component, C.moved(b, C.mtx(tx=-sx)), n, C.appearance('cx2 %s %s' % (col, cx2.COL[col]), cx2.COL[col]))
    return sorted(occs)


def occ_map(root):
    return {root.occurrences.item(i).component.name: root.occurrences.item(i) for i in range(root.occurrences.count)}


def pose(root, mid, open=0.0, lift=0.0, rx=None, tip=0.0, press=None, ghost=False, only=True):
    """open: 翼を片側あたり何 mm 開くか。lift: 帯ごと手前へ何 mm 離すか。rx: 札の中心（機種の中心から）。
    tip: 0 = 指が札の中、1 = キーに触れる、2 = キーを押し切る。press: 押しているキーのラベル。"""
    m = meta(mid)
    om = occ_map(root)
    rx = m['dock'] if rx is None else rx
    tz = m['gap'] * (1.0 - min(tip, 1.0)) - KEY_TRAVEL * max(tip - 1.0, 0.0)
    kz = -KEY_TRAVEL * max(tip - 1.0, 0.0)
    for name, o in om.items():
        k, _, g = name.partition(':')
        if only:
            o.isLightBulbOn = (k == mid)
        if k != mid:
            continue
        if g == 'left':
            o.transform2 = C.mtx(tx=-open, tz=lift)
        elif g == 'right':
            o.transform2 = C.mtx(tx=open, tz=lift)
        elif g == 'runner':
            o.transform2 = C.mtx(tx=rx - m['x0'] + (open if m['dock'] > 0 else -open) * (1.0 if rx == m['dock'] else 0.0), tz=lift)
            for i in range(o.component.bRepBodies.count):
                b = o.component.bRepBodies.item(i)
                if b.name == 'runner_tag':
                    b.opacity = 0.22 if ghost else 1.0
        elif g == 'tip':
            o.transform2 = C.mtx(tx=rx - m['x0'] + (open if m['dock'] > 0 else -open) * (1.0 if rx == m['dock'] else 0.0), tz=lift + tz)
        elif g.startswith('key'):
            o.transform2 = C.mtx(tz=kz if (press and m['keys'].get(press) == g) else 0.0)
        else:
            o.transform2 = C.mtx()


def shoot(path, eye, target, up=(0, 1, 0), w=1200, h=760, angle=24.0):
    """カメラを固定して撮る（自動で寄せない。コマの間で画角が動かない）。"""
    import math
    app = adsk.core.Application.get()
    vp = app.activeViewport
    vp.visualStyle = adsk.core.VisualStyles.ShadedVisualStyle
    for _ in range(2):                                        # 1 回目で種類と画角、2 回目で位置が確定する
        cam = vp.camera
        cam.isSmoothTransition = False
        cam.isFitView = False
        cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
        cam.perspectiveAngle = math.radians(angle)
        cam.target, cam.eye, cam.upVector = C.P(*target), C.P(*eye), C.V(*up)
        vp.camera = cam
        adsk.doEvents()
    vp.refresh()
    adsk.doEvents()
    o = adsk.core.SaveImageFileOptions.create(path)
    o.width, o.height, o.isAntiAliased, o.isBackgroundTransparent = w, h, True, False
    return vp.saveAsImageFileWithOptions(o)
