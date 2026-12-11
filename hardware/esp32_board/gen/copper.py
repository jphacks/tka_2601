"""GND pours on all four layers and GND stitching vias, written into the GND signal."""
import math

from boardsel import board
import geom
from eagle import a, f

VIA_DRILL, VIA_DIA = 0.3, 0.5
POUR_TOP = getattr(board, 'POUR_TOP', 99.0)   # pours stop below an antenna keep-out, if the board has one


POUR_INSET = 0.375         # polygon centre line from the board edge: copper edge 0.3 mm in (wire width 0.15)


def inset(poly, d):
    """Offset a simple counter-clockwise polygon inwards by d (edges moved, corners re-intersected)."""
    n = len(poly)
    lines = []
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        L = math.hypot(x2 - x1, y2 - y1)
        nx, ny = -(y2 - y1) / L, (x2 - x1) / L          # left normal = inside for CCW
        lines.append(((x1 + nx * d, y1 + ny * d), (x2 - x1, y2 - y1)))
    out = []
    for i in range(n):
        (p, r), (q, s) = lines[i - 1], lines[i]
        den = r[0] * s[1] - r[1] * s[0]
        t = ((q[0] - p[0]) * s[1] - (q[1] - p[1]) * s[0]) / den
        out.append((p[0] + t * r[0], p[1] + t * r[1]))
    return out


def pour_outline():
    """Board outline moved 0.3 mm in and clipped at POUR_TOP."""
    area = sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(board.OUTLINE, board.OUTLINE[1:] + board.OUTLINE[:1]))
    assert area > 0, 'OUTLINE must be counter-clockwise'
    pts = []
    for x, y in inset(board.OUTLINE, POUR_INSET):
        pts.append((x, min(y, POUR_TOP)))
    out = []
    for p in pts:                       # drop repeated vertices created by the clip
        if not out or (abs(out[-1][0] - p[0]) > 1e-6 or abs(out[-1][1] - p[1]) > 1e-6):
            out.append(p)
    return out


def polygon(layer, rank, pts, isolate=0.2, width=0.15):
    v = ''.join('<vertex %s/>' % a(x=f(x), y=f(y)) for x, y in pts)
    return '<polygon %s>%s</polygon>' % (a(width=f(width), layer=layer, isolate=f(isolate), rank=rank, thermals='yes', orphans='no'), v)


def copper_items(d):
    """All copper features (pads) as (x, y, radius, layers) circles for clearance tests."""
    items = []
    for p in d.parts.values():
        for kind, name, g, side in geom.placed(p):
            if kind == 'smd':
                xs = [q[0] for q in g]
                ys = [q[1] for q in g]
                cx, cy = sum(xs) / 4, sum(ys) / 4
                r = max(math.hypot(q[0] - cx, q[1] - cy) for q in g)
                items.append((cx, cy, r, (1,) if side == 'top' else (16,), p.name, name, (min(xs), min(ys), max(xs), max(ys))))
            elif kind == 'pad':
                items.append((g[0], g[1], g[3] / 2, (1, 2, 15, 16), p.name, name, None))
            elif kind == 'hole':
                items.append((g[0], g[1], g[2] / 2 + 0.1, (1, 2, 15, 16), p.name, 'hole', None))
    return items


def rect_dist(px, py, box):
    x0, y0, x1, y1 = box
    dx = max(x0 - px, 0, px - x1)
    dy = max(y0 - py, 0, py - y1)
    return math.hypot(dx, dy)


def free_for_via(x, y, items, clear=0.3, extra=()):
    if y > POUR_TOP - 0.5:
        return False
    if not inside_board(x, y, 0.6):
        return False
    for cx, cy, r, layers, part, pad, box in items:
        dist = rect_dist(x, y, box) if box else math.hypot(x - cx, y - cy) - r
        if dist < VIA_DIA / 2 + clear:
            return False
    for ex, ey in extra:
        if math.hypot(x - ex, y - ey) < VIA_DIA + 0.25:
            return False
    return True


def inside_board(x, y, margin):
    poly = board.OUTLINE
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
        # distance to edge
        vx, vy = x2 - x1, y2 - y1
        t = max(0, min(1, ((x - x1) * vx + (y - y1) * vy) / (vx * vx + vy * vy)))
        if math.hypot(x - (x1 + t * vx), y - (y1 + t * vy)) < margin:
            return False
    return inside


def stitching(d, pitch=1.3, grid=False):
    """GND vias between the module's centre pads (Espressif land pattern); with grid=True also a grid on free copper."""
    items = copper_items(d)
    vias = []
    ux, uy = board.U1_XY
    for sx in (-0.825, 0.825):
        for sy in (-0.825, 0.825):
            vias.append((ux + sx, uy + sy))
    y = -10.4
    while grid and y < POUR_TOP:
        x = -10.4
        while x < 10.5:
            if free_for_via(x, y, items, extra=vias):
                vias.append((x, y))
            x += pitch
        y += pitch
    return vias


def signals_extra(d, vias):
    pts = pour_outline()
    gnd = [polygon(layer, 1 if layer in (2,) else 2, pts) for layer in (1, 2, 15, 16)]
    gnd += ['<via %s/>' % a(x=f(x), y=f(y), extent='1-16', drill=f(VIA_DRILL), diameter=f(VIA_DIA)) for x, y in vias]
    return {'GND': '\n'.join(gnd)}
