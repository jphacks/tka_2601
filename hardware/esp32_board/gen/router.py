"""Grid A* router for the generated boards (oyadori, XIAO add-on).

Routing layers: 1 (top), 15 (inner 2), 16 (bottom). Layer 2 is kept as a solid GND plane.
Grid: 0.05 mm. A cell is usable for a net when its centre keeps (half trace width + clearance
+ half a cell diagonal) away from copper of every other net, so the result meets the clearance
on the real geometry; Fusion's DRC checks it again afterwards.
"""
import heapq
import math

import numpy as np

from boardsel import board
import geom

RES = 0.05
_G = getattr(board, 'GRID', (-11.2, -11.2, 11.2, 11.2))   # router area (x0, y0, x1, y1), mm
X0, Y0 = _G[0], _G[1]
NX = int(round((_G[2] - _G[0]) / RES))
NY = int(round((_G[3] - _G[1]) / RES))
N = max(NX, NY)   # legacy name, do not use for array shapes
LAYERS = (1, 15, 16)
LI = {1: 0, 15: 1, 16: 2}
CLEAR = 0.13                 # DRC rule is 0.12 mm
EDGE = 0.32                  # copper to board edge (rule 0.3 mm)
SLOP = RES * 1.0             # grid rounding allowance
VIA_D, VIA_DRILL = 0.5, 0.3
VIA_COST = 20.0
WIDTH = {'+5V': 0.4, '+3V3': 0.3, 'GND': 0.3}
SIGNAL_W = 0.15
NECK_W = 0.2

# board coordinates of every cell centre
CX = X0 + (np.arange(NX) + 0.5) * RES
CY = Y0 + (np.arange(NY) + 0.5) * RES
GX, GY = np.meshgrid(CX, CY, indexing='ij')      # [i, j] -> x, y


def to_cell(x, y):
    return int(math.floor((x - X0) / RES)), int(math.floor((y - Y0) / RES))


def disk(r):
    k = int(math.ceil(r / RES))
    return [(di, dj) for di in range(-k, k + 1) for dj in range(-k, k + 1) if math.hypot(di, dj) * RES <= r]


def dilate(mask, r):
    if r <= 0:
        return mask.copy()
    out = np.zeros_like(mask)
    for di, dj in disk(r):
        src = mask[max(0, -di):NX - max(0, di), max(0, -dj):NY - max(0, dj)]
        out[max(0, di):NX - max(0, -di), max(0, dj):NY - max(0, -dj)] |= src
    return out


def dilate_stack(m, r):
    return np.stack([dilate(m[k], r) for k in range(m.shape[0])])


def poly_mask(pts):
    """Cells whose centre lies inside the polygon."""
    m = np.zeros((NX, NY), bool)
    n = len(pts)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    i0, j0 = to_cell(min(xs), min(ys))
    i1, j1 = to_cell(max(xs), max(ys))
    i0, j0, i1, j1 = max(i0, 0), max(j0, 0), min(i1 + 1, NX - 1), min(j1 + 1, NY - 1)
    sx, sy = GX[i0:i1 + 1, j0:j1 + 1], GY[i0:i1 + 1, j0:j1 + 1]
    inside = np.zeros(sx.shape, bool)
    for k in range(n):
        xa, ya = pts[k]
        xb, yb = pts[(k + 1) % n]
        cond = ((ya > sy) != (yb > sy))
        with np.errstate(divide='ignore', invalid='ignore'):
            xint = (xb - xa) * (sy - ya) / (yb - ya + 1e-12) + xa
        inside ^= cond & (sx < xint)
    m[i0:i1 + 1, j0:j1 + 1] = inside
    return m


def circle_mask(cx, cy, r):
    return (GX - cx) ** 2 + (GY - cy) ** 2 <= r * r


def seg_mask(x1, y1, x2, y2, r):
    """Cells within r of the segment."""
    vx, vy = x2 - x1, y2 - y1
    L2 = vx * vx + vy * vy
    i0, j0 = to_cell(min(x1, x2) - r, min(y1, y2) - r)
    i1, j1 = to_cell(max(x1, x2) + r, max(y1, y2) + r)
    i0, j0, i1, j1 = max(i0, 0), max(j0, 0), min(i1 + 1, NX - 1), min(j1 + 1, NY - 1)
    sx, sy = GX[i0:i1 + 1, j0:j1 + 1], GY[i0:i1 + 1, j0:j1 + 1]
    t = np.clip(((sx - x1) * vx + (sy - y1) * vy) / (L2 if L2 > 0 else 1), 0, 1)
    d2 = (sx - (x1 + t * vx)) ** 2 + (sy - (y1 + t * vy)) ** 2
    m = np.zeros((NX, NY), bool)
    m[i0:i1 + 1, j0:j1 + 1] = d2 <= r * r
    return m


class Board:
    def __init__(self, design):
        self.d = design
        self.nets = sorted(design.nets)
        self.nid = {n: k + 1 for k, n in enumerate(self.nets)}
        self.nid[None] = -1
        # copper owner per layer (index 0..2 = routing layers, 3 = layer 2): 0 free, -1 foreign/no net, >0 net id
        self.occ = np.zeros((4, NX, NY), np.int16)
        self.smd = np.zeros((3, NX, NY), np.int16)      # SMD pads only (for via-in-pad avoidance)
        self.pads = {}                                  # (part, pad) -> (net, [layer idx], mask)
        self.padgeo = []                                # (net, layer idx set, 'poly'|'circ', geometry, centre, (part, pad))
        self.static = np.zeros((4, NX, NY), bool)        # board edge / antenna / holes
        self.keepouts = []                              # (layer idx or 'via', mask, nets allowed inside)
        self.wires = []                                 # (net, layer, x1, y1, x2, y2, width)
        self.vias = []                                  # (net, x, y)
        self._load()

    def pad_net(self, part, padname):
        for pin, pads in part.ds.connects.items():
            if padname in pads:
                return part.pins.get(pin)
        return None

    def _load(self):
        outline = poly_mask(board.OUTLINE)
        edge_ok = ~dilate(~outline, EDGE)
        for k in range(4):
            self.static[k] = ~edge_ok
        if board.ANTENNA:
            ax0, ay0, ax1, ay1 = board.ANTENNA
            ant = (GX > ax0 - 0.3) & (GX < ax1 + 0.3) & (GY > ay0 - 0.15)
            for k in range(4):
                self.static[k] |= ant
        for p in self.d.parts.values():
            for kind, name, g, side in geom.placed(p):
                if kind == 'smd':
                    net = self.nid[self.pad_net(p, name)]
                    m = poly_mask(g)
                    li = LI[1] if side == 'top' else LI[16]
                    self.occ[li][m] = np.where(self.occ[li][m] == 0, net, self.occ[li][m])
                    self.smd[li][m] = net
                    self.pads[(p.name, name)] = (self.pad_net(p, name), [li], m)
                    cx, cy = sum(q[0] for q in g) / len(g), sum(q[1] for q in g) / len(g)
                    self.padgeo.append((self.pad_net(p, name), {li}, 'poly', g, (cx, cy), (p.name, name)))
                elif kind == 'pad':
                    net = self.nid[self.pad_net(p, name)]
                    cx, cy, drill, dia = g[0], g[1], g[2], g[3]
                    dia = max(dia, drill + 0.3)
                    m = circle_mask(cx, cy, dia / 2)
                    for li in range(4):
                        self.occ[li][m] = net
                    self.pads[(p.name, name)] = (self.pad_net(p, name), [0, 1, 2], m)
                    self.padgeo.append((self.pad_net(p, name), {0, 1, 2}, 'circ', ((cx, cy), dia / 2), (cx, cy), (p.name, name)))
                elif kind == 'hole':
                    m = circle_mask(g[0], g[1], g[2] / 2)
                    for li in range(4):
                        self.occ[li][m] = -1

    # ------------------------------------------------------------ blocking
    def blocked(self, net, width):
        n = self.nid[net]
        r = width / 2 + CLEAR + SLOP
        out = np.zeros((3, NX, NY), bool)
        for li in range(3):
            foreign = (self.occ[li] != 0) & (self.occ[li] != n)
            out[li] = dilate(foreign, r) | dilate(self.static[li], width / 2)
        for li, m, allowed in self.keepouts:
            if li != 'via' and net not in allowed:
                out[li] |= dilate(m, width / 2)
        return out

    def via_blocked(self, net, ignore_pads=()):
        n = self.nid[net]
        r = VIA_D / 2 + CLEAR + SLOP
        out = np.zeros((NX, NY), bool)
        for li in range(4):
            foreign = (self.occ[li] != 0) & (self.occ[li] != n)
            out |= dilate(foreign, r) | dilate(self.static[li], VIA_D / 2)
        for li in (0, 2):                     # no via in or touching an SMD pad, even of the same net
            sm = self.smd[li] != 0
            for key in ignore_pads:
                pnet, lis, pm = self.pads[key]
                if li in lis:
                    sm = sm & ~pm
            out |= dilate(sm, VIA_D / 2 + getattr(board, 'VIA_SMD_GAP', 0.17))   # Fusion checks via-to-SMD clearance even within one net (0.12 + grid slack)
        if self.vias:                                  # hole-to-hole spacing, any net
            vm = np.zeros((NX, NY), bool)
            for (_n, vx, vy) in self.vias:
                vm |= circle_mask(vx, vy, 0.01)
            out |= dilate(vm, VIA_DRILL + 0.27)
        own_pth = np.zeros((NX, NY), bool)
        for (pn, pad), (pnet, lis, m) in self.pads.items():
            if pnet == net and len(lis) == 3:
                own_pth |= m
        out |= dilate(own_pth, VIA_D / 2 + 0.1)
        for li, m, allowed in self.keepouts:
            if li == 'via' and net not in allowed:
                out |= dilate(m, VIA_D / 2)
        return out

    def pour_region(self, net, li, isolate=0.2, min_w=0.15):
        """Cells a pour of `net` would fill on layer index li (0..2 routing, 3 = layer 2)."""
        n = self.nid[net]
        foreign = (self.occ[li] != 0) & (self.occ[li] != n)
        region = ~dilate(foreign, isolate + RES) & ~self.static[li]
        return dilate(~dilate(~region, min_w / 2), min_w / 2)

    def islands(self, net, pour_layers, pads):
        """Group the pads of `net` by electrical connection (traces, vias, PTH, pours). Returns list of pad lists."""
        n = self.nid[net]
        lidx = {1: 0, 15: 1, 16: 2, 2: 3}
        cop = []
        for L in (1, 15, 16, 2):
            li = lidx[L]
            m = self.occ[li] == n
            if L in pour_layers:
                m = m | self.pour_region(net, li)
            cop.append(m)
        vias = np.zeros((NX, NY), bool)
        for (vn, x, y) in self.vias:
            if vn == net:
                vias |= circle_mask(x, y, VIA_D / 2)
        for (pn, pad), (pnet, lis, m) in self.pads.items():
            if pnet == net and len(lis) == 3:
                vias |= m
        # label components across layers by iterative growth from each unlabelled pad
        groups = []
        seen = set()
        for p in pads:
            if p in seen:
                continue
            pnet, lis, m = self.pads[p]
            cur = [np.zeros((NX, NY), bool) for _ in range(4)]
            for li in lis:
                cur[li] = m & cop[li] if li < 3 else cur[li]
            while True:
                grown = [dilate(c, RES * 1.5) & cop[k] for k, c in enumerate(cur)]
                link = np.zeros((NX, NY), bool)
                for g_ in grown:
                    link |= g_ & vias
                grown = [g_ | (link & cop[k]) for k, g_ in enumerate(grown)]
                if all((g_ == c).all() for g_, c in zip(grown, cur)):
                    break
                cur = grown
            grp = []
            for q in pads:
                qn, qlis, qm = self.pads[q]
                if any((cur[li] & qm).any() for li in qlis):
                    grp.append(q)
                    seen.add(q)
            if p not in grp:
                grp.append(p)
                seen.add(p)
            groups.append(grp)
        return groups

    def pour_connected(self, net, li, isolate=0.2, min_w=0.15):
        """Is all copper of `net` on routing layer li joined through a pour of that net? Returns (ok, n_parts)."""
        n = self.nid[net]
        foreign = (self.occ[li] != 0) & (self.occ[li] != n)
        region = ~dilate(foreign, isolate + RES) & ~dilate(self.static[li], 0.0)
        # remove necks thinner than the polygon wire width
        region = dilate(~dilate(~region, min_w / 2), min_w / 2)
        own = self.occ[li] == n
        allowed = region | own
        left = own.copy()
        parts = 0
        while left.any():
            parts += 1
            i, j = np.argwhere(left)[0]
            cur = np.zeros((NX, NY), bool)
            cur[i, j] = True
            while True:
                nxt = dilate(cur, RES * 1.5) & allowed
                if (nxt == cur).all():
                    break
                cur = nxt
            left &= ~cur
        return parts == 1, parts

    # ------------------------------------------------------------ search
    def astar(self, net, sources, targets, width, cost_map, neck=None, via_target=False, max_cost=None):
        """sources/targets: bool arrays (3, NX, NY); cost_map: float array (3, NX, NY) of per-cell step costs.
        Returns a list of (li, i, j) (plus ('via', i, j) at the end for via_target) or None."""
        blk = self.blocked(net, width)
        if neck is not None:
            blk = np.where(neck, blk & self.blocked(net, NECK_W), blk)
        vblk = self.via_blocked(net)
        if via_target:
            tgt = None
            tl = None
        else:
            tgt = targets & ~blk
            if not tgt.any():
                return None
            ti, tj = np.nonzero(tgt.any(axis=0))
            tl = (ti.min(), tj.min(), ti.max(), tj.max())
        start = sources & ~blk
        si = np.argwhere(start)
        if len(si) == 0:
            return None
        NN = NX * NY
        B = blk.ravel().tolist()
        V = vblk.ravel().tolist()
        C = cost_map.ravel().tolist()
        T = tgt.ravel().tolist() if tgt is not None else None
        def h(i, j):
            if tl is None:
                return 0.0
            dx = max(tl[0] - i, 0, i - tl[2])
            dy = max(tl[1] - j, 0, j - tl[3])
            return (max(dx, dy) + 0.414 * min(dx, dy)) * 0.999
        g = {}
        prev = {}
        pq = []
        for li, i, j in si:
            k = int(li) * NN + int(i) * NY + int(j)
            g[k] = 0.0
            heapq.heappush(pq, (h(int(i), int(j)), 0.0, k))
        moves = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
        expanded = 0
        while pq:
            f, cost, k = heapq.heappop(pq)
            if cost > g.get(k, 1e18):
                continue
            li, rem = divmod(k, NN)
            i, j = divmod(rem, NY)
            if via_target:
                if cost > 0 and not V[rem]:
                    return self._path(prev, k) + [('via', i, j)]
            elif T[k]:
                return self._path(prev, k)
            expanded += 1
            if expanded > 2000000 or (max_cost is not None and cost > max_cost):
                return None
            base = li * NN
            for di, dj, c in moves:
                a, b = i + di, j + dj
                if 0 <= a < NX and 0 <= b < NY:
                    kk = base + a * NY + b
                    if B[kk]:
                        continue
                    if di and dj and (B[base + (i + di) * NY + j] or B[base + i * NY + j + dj]):
                        continue
                    nc = cost + c * C[kk]
                    if nc < g.get(kk, 1e18):
                        g[kk] = nc
                        prev[kk] = k
                        heapq.heappush(pq, (nc + h(a, b), nc, kk))
            if not V[rem]:
                for lj in range(3):
                    if lj != li:
                        kk = lj * NN + rem
                        if not B[kk]:
                            nc = cost + VIA_COST
                            if nc < g.get(kk, 1e18):
                                g[kk] = nc
                                prev[kk] = k
                                heapq.heappush(pq, (nc + h(i, j), nc, kk))
        return None

    @staticmethod
    def _path(prev, k):
        out = [k]
        while k in prev:
            k = prev[k]
            out.append(k)
        NN = NX * NY
        res = []
        for k in out[::-1]:
            li, rem = divmod(k, NN)
            i, j = divmod(rem, NY)
            res.append((li, i, j))
        return res

    # ------------------------------------------------------------ commit
    def commit(self, net, path, width, neck=None):
        """Draw the path; returns a (3, NX, NY) mask of the copper it added."""
        n = self.nid[net]
        n0 = len(self.wires)                  # wires of this path start here (anchor() must not join a path to itself)
        drawn = np.zeros((3, NX, NY), bool)
        pts = [p for p in path if p[0] != 'via']
        tail_via = path[-1] if path and path[-1][0] == 'via' else None
        # split into runs per layer
        runs = []
        cur = [pts[0]]
        for p in pts[1:]:
            if p[0] != cur[-1][0]:
                runs.append(cur)
                if (p[1], p[2]) == (cur[-1][1], cur[-1][2]):
                    drawn |= self.add_via(net, p[1], p[2])
                cur = [p]
            else:
                cur.append(p)
        runs.append(cur)
        for run in runs:
            li = run[0][0]
            # merge collinear steps
            corners = [run[0]]
            for k in range(1, len(run) - 1):
                d1 = (run[k][1] - run[k - 1][1], run[k][2] - run[k - 1][2])
                d2 = (run[k + 1][1] - run[k][1], run[k + 1][2] - run[k][2])
                nk = neck is not None and (neck[li, run[k][1], run[k][2]] != neck[li, run[k + 1][1], run[k + 1][2]]
                                           or neck[li, run[k][1], run[k][2]] != neck[li, run[k - 1][1], run[k - 1][2]])
                if d1 != d2 or nk:
                    corners.append(run[k])
            if len(run) > 1:
                corners.append(run[-1])
            for a_, b_ in zip(corners, corners[1:]):
                x1, y1 = CX[a_[1]], CY[a_[2]]
                x2, y2 = CX[b_[1]], CY[b_[2]]
                w = width
                if neck is not None and (neck[li, a_[1], a_[2]] or neck[li, b_[1], b_[2]]):
                    w = min(width, NECK_W)     # segments never straddle the neck boundary (split above)
                self.wires.append((net, LAYERS[li], x1, y1, x2, y2, w))
                m = seg_mask(x1, y1, x2, y2, w / 2)
                self.occ[li][m] = n
                drawn[li] |= m
            if len(run) == 1:
                i, j = run[0][1], run[0][2]
                m = circle_mask(CX[i], CY[j], width / 2)
                self.occ[li][m] = n
                drawn[li] |= m
        if tail_via:
            drawn |= self.add_via(net, tail_via[1], tail_via[2])
        w0 = min(width, NECK_W) if neck is not None else width
        first, last = pts[0], pts[-1]
        self.anchor(net, LAYERS[first[0]], CX[first[1]], CY[first[2]], w0, skip=range(n0, len(self.wires)))
        if not tail_via:
            self.anchor(net, LAYERS[last[0]], CX[last[1]], CY[last[2]], w0, skip=range(n0, len(self.wires)))
        return drawn

    def anchor(self, net, layer, x, y, w, skip=()):
        """Join a path end exactly to the same-net object it lands on (pad centre, via centre or wire)."""
        li = LI[layer]
        from drc import inside, pt_seg
        for pnet, lis, kind, g, c, key in self.padgeo:
            if pnet != net or li not in lis:
                continue
            hit = inside((x, y), g) if kind == 'poly' else math.hypot(x - c[0], y - c[1]) <= g[1]
            if hit:
                if math.hypot(x - c[0], y - c[1]) > 1e-4:
                    self.wires.append((net, layer, x, y, c[0], c[1], w))
                return 'pad'
        for (vn, vx, vy) in self.vias:
            if vn == net and math.hypot(x - vx, y - vy) <= VIA_D / 2:
                if math.hypot(x - vx, y - vy) > 1e-4:
                    self.wires.append((net, layer, x, y, vx, vy, w))
                return 'via'
        skip = set(skip)
        for k, (wn, wl, x1, y1, x2, y2, ww) in enumerate(self.wires):
            if wn != net or wl != layer or k in skip:
                continue
            if math.hypot(x - x1, y - y1) < 1e-4 or math.hypot(x - x2, y - y2) < 1e-4:
                return 'end'
        for k, (wn, wl, x1, y1, x2, y2, ww) in enumerate(self.wires):
            if wn != net or wl != layer or k in skip:
                continue
            if pt_seg((x, y), (x1, y1), (x2, y2)) <= ww / 2 + 1e-6:
                vx, vy = x2 - x1, y2 - y1
                L2 = vx * vx + vy * vy
                t = max(0.0, min(1.0, ((x - x1) * vx + (y - y1) * vy) / L2)) if L2 else 0.0
                fx, fy = x1 + t * vx, y1 + t * vy
                if 1e-4 < t < 1 - 1e-4:
                    self.wires[k] = (wn, wl, x1, y1, fx, fy, ww)
                    self.wires.append((wn, wl, fx, fy, x2, y2, ww))
                if math.hypot(x - fx, y - fy) > 1e-4:
                    self.wires.append((net, layer, x, y, fx, fy, w))
                return 'wire'
        return None

    def find_via(self, net, x, y, radius=1.5, ignore_pads=()):
        """Nearest cell to (x, y) where a via of `net` is allowed on every layer."""
        vb = self.via_blocked(net, ignore_pads)
        i0, j0 = to_cell(x, y)
        k = int(radius / RES)
        best = None
        for di in range(-k, k + 1):
            for dj in range(-k, k + 1):
                a_, b_ = i0 + di, j0 + dj
                if 0 <= a_ < NX and 0 <= b_ < NY and not vb[a_, b_]:
                    dd = di * di + dj * dj
                    if best is None or dd < best[0]:
                        best = (dd, a_, b_)
        return None if best is None else (best[1], best[2])

    def draw(self, net, layer, x1, y1, x2, y2, w):
        """Hand-placed wire (pre-route)."""
        li = LI[layer]
        self.wires.append((net, layer, x1, y1, x2, y2, w))
        self.occ[li][seg_mask(x1, y1, x2, y2, w / 2)] = self.nid[net]

    def add_via(self, net, i, j):
        x, y = CX[i], CY[j]
        self.vias.append((net, x, y))
        m = circle_mask(x, y, VIA_D / 2)
        for li in range(4):
            self.occ[li][m] = self.nid[net]
        return np.stack([m, m, m])

    def net_cells(self, net):
        n = self.nid[net]
        return np.stack([self.occ[li] == n for li in range(3)])

    def pad_cells(self, part, pad):
        net, lis, m = self.pads[(part, pad)]
        out = np.zeros((3, NX, NY), bool)
        for li in lis:
            if li < 3:
                out[li] = m
        return out
