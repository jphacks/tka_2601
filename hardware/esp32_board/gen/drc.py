"""Exact-geometry checks on the generated copper (before Fusion's DRC):
clearance between different nets per layer, copper to board edge / holes, and dangling wire ends.
Objects: wires (segment + width), vias (circle on all layers), SMD pads (convex polygon on one layer),
PTH pads (circle on all layers), NPTH holes.
"""
import math

from boardsel import board
import geom

LAYER_OF = {'top': 1, 'bottom': 16}


def seg_seg(a, b, c, d):
    """Minimum distance between segments ab and cd (0 if they cross)."""
    def cross(o, p, q):
        return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])
    d1, d2, d3, d4 = cross(c, d, a), cross(c, d, b), cross(a, b, c), cross(a, b, d)
    if ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0)) and d1 and d2 and d3 and d4:
        return 0.0
    return min(pt_seg(a, c, d), pt_seg(b, c, d), pt_seg(c, a, b), pt_seg(d, a, b))


def pt_seg(p, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]
    L2 = vx * vx + vy * vy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L2))
    return math.hypot(p[0] - (a[0] + t * vx), p[1] - (a[1] + t * vy))


def inside(p, poly):
    c = False
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]:
            c = not c
    return c


class Obj:
    """kind 'seg' (a, b, r), 'circ' (c, r), 'poly' (pts)."""

    def __init__(self, kind, net, layers, geo, label):
        self.kind, self.net, self.layers, self.geo, self.label = kind, net, layers, geo, label
        if kind == 'seg':
            (a, b, r) = geo
            self.box = (min(a[0], b[0]) - r, min(a[1], b[1]) - r, max(a[0], b[0]) + r, max(a[1], b[1]) + r)
        elif kind == 'circ':
            (c, r) = geo
            self.box = (c[0] - r, c[1] - r, c[0] + r, c[1] + r)
        else:
            xs = [p[0] for p in geo]
            ys = [p[1] for p in geo]
            self.box = (min(xs), min(ys), max(xs), max(ys))


def dist(o1, o2):
    """Edge-to-edge distance (0 when overlapping)."""
    def core(o):
        if o.kind == 'seg':
            return 'seg', (o.geo[0], o.geo[1]), o.geo[2]
        if o.kind == 'circ':
            return 'seg', (o.geo[0], o.geo[0]), o.geo[1]
        return 'poly', o.geo, 0.0
    k1, g1, r1 = core(o1)
    k2, g2, r2 = core(o2)
    if k1 == 'seg' and k2 == 'seg':
        return max(0.0, seg_seg(g1[0], g1[1], g2[0], g2[1]) - r1 - r2)
    if k1 == 'poly' and k2 == 'poly':
        if any(inside(p, g2) for p in g1) or any(inside(p, g1) for p in g2):
            return 0.0
        return min(seg_seg(g1[i], g1[(i + 1) % len(g1)], g2[j], g2[(j + 1) % len(g2)])
                   for i in range(len(g1)) for j in range(len(g2)))
    if k1 == 'poly':
        g1, g2, r1, r2 = g2, g1, r2, r1
    # g1 segment (radius r1) vs polygon g2
    if inside(g1[0], g2) or inside(g1[1], g2):
        return 0.0
    m = min(seg_seg(g1[0], g1[1], g2[j], g2[(j + 1) % len(g2)]) for j in range(len(g2)))
    return max(0.0, m - r1)


def collect(d, wires, vias):
    objs = []
    for p in d.parts.values():
        for kind, name, g, side in geom.placed(p):
            net = None
            if kind in ('smd', 'pad'):
                for pin, pads in p.ds.connects.items():
                    if name in pads:
                        net = p.pins.get(pin)
                net = net or ('<nc %s.%s>' % (p.name, name))
            if kind == 'smd':
                objs.append(Obj('poly', net, (LAYER_OF[side],), g, '%s.%s' % (p.name, name)))
            elif kind == 'pad':
                objs.append(Obj('circ', net, (1, 2, 15, 16), ((g[0], g[1]), max(g[3], g[2] + 0.3) / 2), '%s.%s' % (p.name, name)))
            elif kind == 'hole':
                objs.append(Obj('circ', '<hole>', ('hole',), ((g[0], g[1]), g[2] / 2), '%s hole' % p.name))
    for (net, layer, x1, y1, x2, y2, w) in wires:
        objs.append(Obj('seg', net, (layer,), ((x1, y1), (x2, y2), w / 2), 'wire %s L%d (%.2f,%.2f)-(%.2f,%.2f)' % (net, layer, x1, y1, x2, y2)))
    for (net, x, y, *_r) in vias:
        objs.append(Obj('circ', net, (1, 2, 15, 16), ((x, y), 0.25), 'via %s (%.2f,%.2f)' % (net, x, y)))
    return objs


def check(d, wires, vias, clear=0.12, edge=0.3, hole=0.25, drill=0.25):
    objs = collect(d, wires, vias)
    errs = []
    cu = [o for o in objs if o.net != '<hole>']
    holes = [o for o in objs if o.net == '<hole>']
    for i in range(len(cu)):
        a = cu[i]
        for j in range(i + 1, len(cu)):
            b = cu[j]
            if a.net == b.net or not set(a.layers) & set(b.layers):
                continue
            if a.box[0] > b.box[2] + clear or b.box[0] > a.box[2] + clear or a.box[1] > b.box[3] + clear or b.box[1] > a.box[3] + clear:
                continue
            dd = dist(a, b)
            if dd < clear - 1e-4:
                errs.append(('clearance %.3f' % dd, a.label, b.label))
    # copper to board edge and to NPTH holes
    n = len(board.OUTLINE)
    for o in cu:
        for k in range(n):
            e = Obj('seg', None, (), (board.OUTLINE[k], board.OUTLINE[(k + 1) % n], 0.0), 'edge')
            if dist(o, e) < edge - 1e-4:
                errs.append(('edge %.3f' % dist(o, e), o.label, 'board edge'))
        for h in holes:
            if dist(o, h) < hole - 1e-4:
                errs.append(('hole %.3f' % dist(o, h), o.label, h.label))
    # hole to hole (any nets): Fusion's 'Drill Distance'
    drills = []
    for p in d.parts.values():
        for kind, name, g, side in geom.placed(p):
            if kind in ('pad', 'hole'):
                drills.append(((g[0], g[1]), g[2], '%s.%s' % (p.name, name)))
    drills += [((x, y), 0.3, 'via %s (%.2f,%.2f)' % (net, x, y)) for (net, x, y, *_r) in vias]
    for i in range(len(drills)):
        for j in range(i + 1, len(drills)):
            (c1, d1, l1), (c2, d2, l2) = drills[i], drills[j]
            gap = math.hypot(c1[0] - c2[0], c1[1] - c2[1]) - (d1 + d2) / 2
            if gap < drill - 1e-4:
                errs.append(('drill %.3f' % gap, l1, l2))
    # via next to an SMD pad of its own net (Fusion still reports it)
    for v in [o for o in cu if o.label.startswith('via')]:
        for s in cu:
            if s.kind == 'poly' and s.net == v.net and set(s.layers) & set(v.layers) and dist(v, s) < clear - 1e-4:
                errs.append(('via-smd %.3f' % dist(v, s), v.label, s.label))
    return errs


def dangling(d, wires, vias):
    """Wire ends that do not sit on a same-net pad, via or another wire of the same layer."""
    objs = collect(d, wires, vias)
    by_net = {}
    for o in objs:
        by_net.setdefault(o.net, []).append(o)
    out = []
    for k, (net, layer, x1, y1, x2, y2, w) in enumerate(wires):
        for p in ((x1, y1), (x2, y2)):
            ok = False
            for o in by_net.get(net, []):
                if layer not in o.layers:
                    continue
                if o.kind == 'poly' and inside(p, o.geo):
                    ok = True
                elif o.kind == 'circ' and math.hypot(p[0] - o.geo[0][0], p[1] - o.geo[0][1]) < 1e-3:
                    ok = True
                elif o.kind == 'circ' and o.label.startswith(('J', 'MK', 'U', 'C', 'R', 'S', 'L')) and math.hypot(p[0] - o.geo[0][0], p[1] - o.geo[0][1]) <= o.geo[1]:
                    ok = True
                elif o.kind == 'seg' and o.geo != ((x1, y1), (x2, y2), w / 2):
                    a, b, r = o.geo
                    if math.hypot(p[0] - a[0], p[1] - a[1]) < 1e-3 or math.hypot(p[0] - b[0], p[1] - b[1]) < 1e-3:
                        ok = True
                if ok:
                    break
            if not ok:
                out.append((net, layer, p))
    return out
