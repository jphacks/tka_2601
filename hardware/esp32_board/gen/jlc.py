"""JLCPCB assembly files: BOM (Comment, Designator, Footprint, LCSC Part #) and CPL
(Designator, Mid X, Mid Y, Layer, Rotation).

Rotation is the IPC-7351 orientation (pin 1 top-left at 0 deg) as seen from the side the
part sits on; for bottom parts that is the view from below, which equals EAGLE's angle in MRxx.
JLCPCB shows every part on its placement preview before the order; check pin 1 there
(README_JLCPCB.md lists where pin 1 must be).
"""
import csv
import os

import geom

def pad_centre(pk):
    """Centre of the pads' bounding box (package coordinates). JLCPCB's part models use this point as
    their origin: checked in the placement viewer on 2026-10-26 (the ESP32 module matched it, and the
    USB-C, whose KiCad origin is the body centre, sat 1.2 mm off until moved to it)."""
    xs, ys = [], []
    for g in pk.geo:
        if g[0] == 'smd':
            _, _n, x, y, w, h, rot = g
            dx, dy = (w / 2, h / 2) if round(rot) % 180 == 0 else (h / 2, w / 2) if round(rot) % 180 == 90 else (max(w, h) / 2,) * 2
        elif g[0] == 'pad':
            x, y, dx = g[2], g[3], g[5] / 2
            dy = dx
        else:
            continue
        xs += [x - dx, x + dx]
        ys += [y - dy, y + dy]
    return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2


# Extra rotation JLCPCB's part models need on top of ours (degrees, our convention above). Their
# SOT-23-5 and TQFN-16 models sit 90 deg off KiCad's: in the viewer on 2026-10-26 both had to be turned
# 90 deg clockwise as seen from below. That order (oyadori_v1_panel_gerber) carries the fix; after a
# re-upload, check pin 1 of U2 and U3 in the viewer again (README).
ROT_FIX = {'SOT-23-5': -90, 'TQFN-16_3X3_EP1.23': -90}


def write(d, out):
    rows = {}
    for p in d.parts.values():
        lcsc = p.ds.attrs.get('LCSC')
        if not lcsc:
            continue
        key = (lcsc, p.value if p.ds.prefix in ('R', 'C') else p.ds.attrs.get('MPN'), p.ds.package.name)
        rows.setdefault(key, []).append(p.name)
    with open(os.path.join(out, 'BOM_JLCPCB.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh)
        w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #'])
        for (lcsc, comment, fp), names in sorted(rows.items(), key=lambda kv: kv[1][0]):
            w.writerow([comment, ','.join(sorted(names, key=lambda n: (n.rstrip('0123456789'), int(''.join(c for c in n if c.isdigit()) or 0)))), fp, lcsc])
    with open(os.path.join(out, 'CPL_JLCPCB.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh)
        w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
        for p in sorted(d.parts.values(), key=lambda q: q.name):
            if not p.ds.attrs.get('LCSC'):
                continue
            x, y, rot, side = p.brd
            ox, oy = pad_centre(p.ds.package)
            mx, my = geom.xform(ox, oy, x, y, rot, side)
            r = (rot + ROT_FIX.get(p.ds.package.name, 0)) % 360
            w.writerow([p.name, '%.3fmm' % mx, '%.3fmm' % my, 'Top' if side == 'top' else 'Bottom', '%d' % r])
    return rows
