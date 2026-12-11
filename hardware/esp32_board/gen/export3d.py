"""Write the wing board as simple 3D boxes in wing coordinates (u, v, height above the parts face) for the
Fusion model (hardware/battery_pusher/fusion/full37.py).

usage: BOARD=wing python3 export3d.py ../eagle/wing_3d.json
Heights are datasheet maxima; xy boxes are the package bodies (not the courtyards) where known.
"""
import json
import sys

import geom
import wing

# body (half sizes in the package frame, height) per part; None = use the package bbox
BODY = {
    'U1': ((-9.0, -12.75, 9.0, 12.75), 3.1),        # ESP32-S3-WROOM-1 18 x 25.5 x 3.1 (antenna end included)
    'J1': ((-4.47, -3.675, 4.47, 3.675), 3.26),     # GCT USB4110 8.94 x 7.35 x 3.26 (rear), mouth at -y
    'J2': ((-3.0, -3.5, 3.0, 3.5), 2.5), 'J3': ((-3.0, -3.5, 3.0, 3.5), 2.5), 'J5': ((-3.0, -3.5, 3.0, 3.5), 2.5), 'J4': ((-3.0, -3.5, 3.0, 3.5), 2.5),   # AVX 9296-200 2P
    'U3': ((-1.5, -1.5, 1.5, 1.5), 0.8),            # TQFN-16 3 x 3
    'U2': ((-1.5, -1.5, 1.5, 1.5), 1.45),           # SOT-23-5 incl. leads
    'D2': ((-1.5, -1.5, 1.5, 1.5), 1.45),           # SOT-23-6 incl. leads
    'MK1': ((-1.325, -1.75, 1.325, 1.75), 1.15),    # LMD3526T261 2.65 x 3.5 x 1.15
    'SW1': ((-1.5, -1.25, 1.5, 1.25), 1.6),         # Omron B3U-1000P 3 x 2.5 x 1.6
}
H_PASSIVE = {'0402': 0.55, '0603': 0.9, '0805': 1.45, '1206': 1.8}


def boxes(d):
    out = []
    for p in d.parts.values():
        name = p.name
        if name in BODY:
            (x0, y0, x1, y1), h = BODY[name]
        else:
            pk = p.ds.package.name
            size = '0402' if '0402' in pk else '0603' if '0603' in pk else '0805' if '0805' in pk else '1206' if '1206' in pk else None
            if size is None:
                raise ValueError('no body for %s (%s)' % (name, pk))
            x0, y0, x1, y1 = p.ds.package.bbox
            h = H_PASSIVE[size]
            # KiCad bboxes include the courtyard margin: shrink to the nominal body + pads
            L, W = {'0402': (1.0, 0.5), '0603': (1.6, 0.8), '0805': (2.0, 1.25), '1206': (3.2, 1.6)}[size]
            pl = {'0402': 1.4, '0603': 2.3, '0805': 2.9, '1206': 4.0}[size]
            x0, y0, x1, y1 = -pl / 2, -W / 2 - 0.05, pl / 2, W / 2 + 0.05
        x, y, rot, side = p.brd
        pts = [geom.xform(a, b, x, y, rot, side) for a, b in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        us = [wing.U0 - q[0] for q in pts]
        vs = [q[1] + wing.V0 for q in pts]
        out.append(dict(name=name, u0=round(min(us), 3), u1=round(max(us), 3), v0=round(min(vs), 3), v1=round(max(vs), 3), h=h))
    return out


if __name__ == '__main__':
    d = wing.build()
    mk = d.parts['MK1']
    port = geom.xform(0.0, 0.77, *mk.brd)            # sound port 0.77 from the body centre (datasheet), towards pin 1-3 end
    j = dict(outline=[(round(u, 3), round(v, 3)) for u, v in wing.outline_uv()], board_t=wing.BOARD_T,
             parts=boxes(d), mic_port=(round(wing.U0 - port[0], 3), round(port[1] + wing.V0, 3)),
             terminals={n: dict(entry=e) for n, e in (('J2', '+u'), ('J3', '+u'), ('J4', '-u'), ('J5', '+v'))})
    json.dump(j, open(sys.argv[1] if len(sys.argv) > 1 else '../eagle/wing_3d.json', 'w'), indent=1)
    for b in j['parts']:
        print(b)
    print('mic port', j['mic_port'])
