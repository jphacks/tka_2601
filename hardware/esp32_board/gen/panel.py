"""JLCPCB order panels: one board in a frame, held by mouse-bite tabs on its straight left and right edges
(clear of the antenna end and the USB-C edge).
- oyadori: 70 x 70 mm frame (Standard PCBA needs 70 x 70 mm or more), four tabs.
- bff (XIAO add-on): 5 mm rails around a 2 mm milled gap, two tabs, three 1.152 mm tooling holes on the rails
  (Economic PCBA needs them).

usage: [BOARD=bff] python3 panel.py <eagle_dir>
Reads route_result.json and writes <stem>.brd (the board alone, design rules refreshed) and <stem>_panel.brd.
Board coordinates are kept, so the panel centre is the board centre and the CPL needs no offset.
"""
import json
import os
import sys

from boardsel import board
import build
import route
from eagle import a, f

FRAME = 35.0                         # frame half size: 70 x 70 mm
WIN = 13.0                           # cut-out half size: 2 mm milled gap around the 22 x 22 mm board
TABS = ((-5.5, -2.5), (0.5, 3.5))    # y ranges of the tabs on x = -11 and x = +11
BITE_D, BITE_PITCH = 0.5, 0.8        # mouse-bite holes, just outside the board edge


def contours_oyadori():
    (l0, l1), (u0, u1) = TABS
    frame = [(-FRAME, -FRAME), (FRAME, -FRAME), (FRAME, FRAME), (-FRAME, FRAME)]
    top = [(-WIN, u1), (-11, u1), (-11, 4.5), (-10.5, 5), (-8.2, 5), (-8.2, 11), (8.2, 11), (8.2, 5), (10.5, 5), (11, 4.5),
           (11, u1), (WIN, u1), (WIN, WIN), (-WIN, WIN)]
    bottom = [(-WIN, l0), (-WIN, -WIN), (WIN, -WIN), (WIN, l0), (11, l0), (11, -10), (10, -11), (-10, -11), (-11, -10), (-11, l0)]
    left = [(-WIN, l1), (-11, l1), (-11, u0), (-WIN, u0)]
    right = [(11, l1), (WIN, l1), (WIN, u0), (11, u0)]
    assert [tuple(p) for p in board.OUTLINE] == [(-10, -11), (10, -11), (11, -10), (11, 4.5), (10.5, 5.0), (8.2, 5.0), (8.2, 11),
                                                 (-8.2, 11), (-8.2, 5.0), (-10.5, 5.0), (-11, 4.5), (-11, -10)], 'outline changed: update panel.py'
    return [frame, top, bottom, left, right]


def plain_oyadori():
    items = []
    for side in (-1, 1):
        x = side * (11 + BITE_D / 2 + 0.05)           # hole edge 0.05 mm outside the board edge
        for y0, y1 in TABS:
            n = int(round((y1 - y0 - BITE_D) / BITE_PITCH)) + 1
            start = (y0 + y1) / 2 - (n - 1) * BITE_PITCH / 2
            for k in range(n):
                items.append('<hole %s/>' % a(x=f(x), y=f(start + k * BITE_PITCH), drill=f(BITE_D)))
    # JLCPCB prints its order number where this text sits (order option "Specify a location")
    items.append('<text %s>JLCJLCJLCJLC</text>' % a(x='-8', y='-24', size='1.5', layer=21, ratio='15'))
    items.append('<text %s>MONBAN oyadori v1 panel</text>' % a(x='-12', y='20', size='1.5', layer=21, ratio='15'))
    return '\n'.join(items)


# ---------------------------------------------------------------- XIAO add-on board
BFF_GAP, BFF_RAIL = 2.0, 5.0
BFF_TAB = (-0.2, 2.8)                 # y range of the tab on each long edge (between header pins D3/D2 and D10/3V3)
TOOLING_D = 1.152                     # JLCPCB Economic tooling holes (NPTH), on the rails


def contours_bff():
    """Frame plus two milled pockets: everything between the frame window and the board except the two tabs."""
    hw, hh = board.W / 2, board.H / 2
    wx, wy = hw + BFF_GAP, hh + BFF_GAP
    fx, fy = wx + BFF_RAIL, wy + BFF_RAIL
    t0, t1 = BFF_TAB
    pts = board.OUTLINE                     # counter-clockwise, straight long edges at x = +-hw
    assert all(abs(abs(x) - hw) > 1e-6 or not (t0 - 1e-6 <= y <= t1 + 1e-6) for x, y in pts), 'tab must sit on a straight edge'
    upper = [p for p in pts if p[1] > t1]
    lower = [p for p in pts if p[1] < t0]
    k = pts.index(upper[0])                 # rotate so the run starts on the right edge going up
    ring = pts[k:] + pts[:k]
    upper = [p for p in ring if p[1] > t1]
    k = pts.index(lower[0])
    ring = pts[k:] + pts[:k]
    lower = [p for p in ring if p[1] < t0]
    if lower[0][0] > 0:                     # start the lower run on the left edge going down
        i = next(j for j, p in enumerate(lower) if p[0] < 0)
        lower = lower[i:] + lower[:i]
    frame = [(-fx, -fy), (fx, -fy), (fx, fy), (-fx, fy)]
    top = [(hw, t1)] + upper + [(-hw, t1), (-wx, t1), (-wx, wy), (wx, wy), (wx, t1)]
    bottom = [(-hw, t0)] + lower + [(hw, t0), (wx, t0), (wx, -wy), (-wx, -wy), (-wx, t0)]
    return [frame, top, bottom]


def plain_bff():
    hw, hh = board.W / 2, board.H / 2
    rx, ry = hw + BFF_GAP + BFF_RAIL / 2, hh + BFF_GAP + BFF_RAIL / 2
    items = []
    for side in (-1, 1):
        x = side * (hw + BITE_D / 2 + 0.05)
        y0, y1 = BFF_TAB
        n = int(round((y1 - y0 - BITE_D) / BITE_PITCH)) + 1
        start = (y0 + y1) / 2 - (n - 1) * BITE_PITCH / 2
        for k in range(n):
            items.append('<hole %s/>' % a(x=f(x), y=f(start + k * BITE_PITCH), drill=f(BITE_D)))
    for x, y in ((-rx, -ry), (rx, -ry), (-rx, ry)):          # three corners, two of them diagonal
        items.append('<hole %s/>' % a(x=f(x), y=f(y), drill=f(TOOLING_D)))
    items.append('<text %s>JLCJLCJLCJLC</text>' % a(x='-6', y=f(-ry - 0.6), size='1.2', layer=21, ratio='15'))
    items.append('<text %s>MONBAN XIAO BFF v1</text>' % a(x='-7', y=f(ry - 0.6), size='1.2', layer=21, ratio='15'))
    return '\n'.join(items)


# ---------------------------------------------------------------- wing board (ESP32-S3 module on board, hardware/esp32_board)
# Board coordinates: x = U0 - u, y = v - V0. Straight long edges at x = XR_E (u 4.0) and x = XL_E (u 25.5).
# The module antenna hangs over the x = XL_E edge (y -9.5..8.5, 6 mm), the USB-C shell over the bottom tab (1.05 mm).
WING_TABS = ((-13.5, -10.5), (12.0, 15.0))   # y ranges of the tabs on both long edges, clear of the antenna overhang


def _wing_edges():
    xs = [p[0] for p in board.OUTLINE]
    ys = [p[1] for p in board.OUTLINE]
    return max(xs), min(xs), max(ys), min(ys)


def _run(pts, cond):
    """Consecutive outline points (counter-clockwise) that satisfy cond, starting right after one that does not."""
    n = len(pts)
    k = next(i for i in range(n) if cond(pts[i]) and not cond(pts[i - 1]))
    out = []
    while cond(pts[k % n]):
        out.append(pts[k % n])
        k += 1
    return out


def contours_wing():
    xr, xl, yt, yb = _wing_edges()
    wx, wxl, wyt, wyb = xr + 2.0, -xl + 6.0 + 2.0, yt + 2.0, -yb + 1.05 + 2.0
    (a0, a1), (b0, b1) = WING_TABS
    pts = [tuple(p) for p in board.OUTLINE]
    for y0, y1 in WING_TABS:      # tabs must sit on the straight edges
        for x in (xr, xl):
            assert any(abs(p[0] - x) < 1e-6 and p[1] <= y0 for p in pts) and any(abs(p[0] - x) < 1e-6 and p[1] >= y1 for p in pts), 'tab off the straight edge'
    top = _run(pts, lambda p: p[1] > b1)
    bot = _run(pts, lambda p: p[1] < a0)
    frame = [(-FRAME, -FRAME), (FRAME, -FRAME), (FRAME, FRAME), (-FRAME, FRAME)]
    p_top = [(xr, b1)] + top + [(xl, b1), (-wxl, b1), (-wxl, wyt), (wx, wyt), (wx, b1)]
    p_bot = [(xl, a0)] + bot + [(xr, a0), (wx, a0), (wx, -wyb), (-wxl, -wyb), (-wxl, a0)]
    p_r = [(xr, a1), (wx, a1), (wx, b0), (xr, b0)]
    p_l = [(xl, a1), (xl, b0), (-wxl, b0), (-wxl, a1)]
    return [frame, p_top, p_bot, p_r, p_l]


def plain_wing():
    xr, xl, yt, yb = _wing_edges()
    items = []
    for x in (xr + BITE_D / 2 + 0.05, xl - BITE_D / 2 - 0.05):
        for y0, y1 in WING_TABS:
            n = int(round((y1 - y0 - BITE_D) / BITE_PITCH)) + 1
            start = (y0 + y1) / 2 - (n - 1) * BITE_PITCH / 2
            for k in range(n):
                items.append('<hole %s/>' % a(x=f(x), y=f(start + k * BITE_PITCH), drill=f(BITE_D)))
    items.append('<text %s>JLCJLCJLCJLC</text>' % a(x='-8', y='-31', size='1.5', layer=21, ratio='15'))
    items.append('<text %s>MONBAN wing v1 panel</text>' % a(x='-10', y='29', size='1.5', layer=21, ratio='15'))
    return '\n'.join(items)


contours = globals()['contours_' + board.NAME]
plain = globals()['plain_' + board.NAME]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '../eagle'
    res = json.load(open(os.path.join(out, 'route_result.json')))
    d = board.build()

    class _B:
        wires = [tuple(w) for w in res['wires']]
        vias = [tuple(v) for v in res['vias']]
    build.write_eagle(d, out, signals_extra=route.signals_xml(_B, d))
    brd = d.brd_xml(contours(), plain_extra=plain(), designrules=build.designrules_xml(), autorouter=build.autorouter_xml(),
                    signals_extra=route.signals_xml(_B, d))
    path = os.path.join(out, board.FILE_STEM + '_panel.brd')
    open(path, 'w', encoding='utf-8').write(brd)
    print('wrote', path)
