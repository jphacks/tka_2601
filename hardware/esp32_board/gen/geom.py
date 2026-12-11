"""Board-coordinate geometry of placed packages (EAGLE conventions).

EAGLE places an element by rotating the package about its origin, then (for 'M', bottom side)
mirroring x. This is checked against Fusion in check_fusion_xform() of build.py.
"""
import math


def xform(px, py, x, y, rot, side):
    a = math.radians(rot)
    qx = px * math.cos(a) - py * math.sin(a)
    qy = px * math.sin(a) + py * math.cos(a)
    if side == 'bottom':
        qx = -qx
    return x + qx, y + qy


def pad_rect(px, py, w, h, prot, x, y, rot, side):
    """Corners of a rectangular pad in board coordinates."""
    a = math.radians(prot)
    pts = []
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        lx, ly = sx * w / 2, sy * h / 2
        lx, ly = lx * math.cos(a) - ly * math.sin(a), lx * math.sin(a) + ly * math.cos(a)
        pts.append(xform(px + lx, py + ly, x, y, rot, side))
    return pts


def placed(part):
    """Yield ('smd'|'pad'|'hole'|'wire'|'rect', board geometry..., pad name) for one Part."""
    x, y, rot, side = part.brd
    for g in part.ds.package.geo:
        if g[0] == 'smd':
            _, name, px, py, w, h, prot = g
            yield ('smd', name, pad_rect(px, py, w, h, prot, x, y, rot, side), side)
        elif g[0] == 'pad':
            _, name, px, py, drill, dia, shape, prot = g
            cx, cy = xform(px, py, x, y, rot, side)
            yield ('pad', name, (cx, cy, drill, dia, shape), side)
        elif g[0] == 'hole':
            _, px, py, d = g
            cx, cy = xform(px, py, x, y, rot, side)
            yield ('hole', None, (cx, cy, d), side)
        elif g[0] == 'wire':
            _, x1, y1, x2, y2, layer, w = g
            yield ('wire', layer, (xform(x1, y1, x, y, rot, side), xform(x2, y2, x, y, rot, side), w), side)
        elif g[0] == 'rect':
            _, x1, y1, x2, y2, layer = g
            pts = [xform(a_, b_, x, y, rot, side) for a_, b_ in ((x1, y1), (x2, y1), (x2, y2), (x1, y2))]
            yield ('rect', layer, pts, side)


def pad_center(part, padname):
    x, y, rot, side = part.brd
    for g in part.ds.package.geo:
        if g[0] in ('smd', 'pad') and g[1] == padname:
            return xform(g[2], g[3], x, y, rot, side)
    raise KeyError('%s has no pad %s' % (part.name, padname))


def courtyard(part):
    """Axis-aligned courtyard box in board coordinates (from the package bbox)."""
    x0, y0, x1, y1 = part.ds.package.bbox
    x, y, rot, side = part.brd
    pts = [xform(a, b, x, y, rot, side) for a, b in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)
