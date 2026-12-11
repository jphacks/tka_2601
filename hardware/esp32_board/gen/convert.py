"""KiCad footprint -> eagle.Package, with the few special cases this board needs."""
import kicad_mod as K
from eagle import Package

SILK, DOCU, KEEP = 21, 51, 39
MILL = 46


def slot(pk, cx, cy, w, length, vertical):
    """Closed obround contour (slot outline) on the Milling layer."""
    r, s = w / 2, length / 2 - w / 2
    if vertical:
        pk.wire(cx + r, cy - s, cx + r, cy + s, MILL, 0)
        pk.wire(cx + r, cy + s, cx - r, cy + s, MILL, 0, curve='180')
        pk.wire(cx - r, cy + s, cx - r, cy - s, MILL, 0)
        pk.wire(cx - r, cy - s, cx + r, cy - s, MILL, 0, curve='180')
    else:
        pk.wire(cx - s, cy - r, cx + s, cy - r, MILL, 0)
        pk.wire(cx + s, cy - r, cx + s, cy + r, MILL, 0, curve='180')
        pk.wire(cx + s, cy + r, cx - s, cy + r, MILL, 0)
        pk.wire(cx - s, cy + r, cx - s, cy - r, MILL, 0, curve='180')


def from_kicad(path, name, description='', silk=True, keepout=False, text_y=None, custom=None):
    """custom: {pad number: (w, h)} for KiCad 'custom' pads, drawn as plain rectangles."""
    custom = custom or {}
    fp = K.load(path)
    pk = Package(name, description)
    for p in K.pads(fp):
        cu = any(l in ('F.Cu', '*.Cu') for l in p['layers'])
        if p['kind'] == 'npth':
            d = p['drill']
            if d[0] != 'round':
                raise ValueError('%s: oval NPTH not supported' % name)
            pk.hole(p['x'], p['y'], d[1])
            continue
        if p['kind'] == 'pth':
            d = p['drill']
            if d[0] == 'oval':
                # EAGLE has no slotted drill: round drill + 'long' copper + slot contour on Milling (46).
                # The milling contour goes out with the board profile; JLCPCB plates slots that sit in copper pads.
                sw, sl = min(d[1], d[2]), max(d[1], d[2])
                vertical = (d[2] > d[1]) == (abs((p['rot'] % 180) - 90) > 1e-6)
                pk.pad(p['name'], p['x'], p['y'], sw, min(p['w'], p['h']), 'long', rot=90 if vertical else 0)
                slot(pk, p['x'], p['y'], sw, sl, vertical)
                continue
            shape = 'square' if p['shape'] == 'rect' else 'round'
            pk.pad(p['name'], p['x'], p['y'], d[1], max(p['w'], p['h']), shape)
            continue
        if not cu:
            # paste-only aperture (e.g. split paste on an exposed pad)
            pk.rect(p['x'] - p['w'] / 2, p['y'] - p['h'] / 2, p['x'] + p['w'] / 2, p['y'] + p['h'] / 2, 31)
            continue
        if p['name'] == '':
            raise ValueError('%s: unnamed copper pad' % name)
        w, h, rot = p['w'], p['h'], p['rot'] % 180
        if p['shape'] == 'custom':
            if p['number'] not in custom:
                raise ValueError('%s: custom pad %s needs an explicit size' % (name, p['name']))
            w, h = custom[p['number']]
        if abs(rot - 90) < 1e-6:
            w, h, rot = h, w, 0
        roundness = min(100, round(p['rratio'] * 200)) if p['shape'] in ('roundrect', 'oval', 'circle') else 0
        if p['shape'] in ('oval', 'circle'):
            roundness = 100
        pk.smd(p['name'], p['x'], p['y'], w, h, rot=rot, roundness=roundness,
               cream='F.Paste' in p['layers'], stop='F.Mask' in p['layers'])
    want = {'F.SilkS': SILK, 'F.Fab': DOCU}
    if keepout:
        want['F.CrtYd'] = KEEP          # off by default: courtyard overlaps are checked by build.py, not by Fusion's DRC
    for l in K.lines(fp, tuple(want)):
        layer = want[l[0]]
        if layer == SILK and not silk:
            continue
        if l[1] == 'circle':
            pk.circle(l[2], l[3], l[4], layer, l[5])
        else:
            pk.wire(l[1], l[2], l[3], l[4], layer, max(l[5], 0.1) if layer == SILK else l[5])
    x0, y0, x1, y1 = K.bbox(fp)
    pk.text('>NAME', x0, (y1 + 0.2) if text_y is None else text_y, 25, 0.5)
    pk.text('>VALUE', x0, y0 - 0.7, 27, 0.5)
    pk.bbox = (x0, y0, x1, y1)
    return pk
