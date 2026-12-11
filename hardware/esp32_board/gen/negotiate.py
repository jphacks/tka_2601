"""Negotiated-congestion routing (PathFinder) on the router grid.

Fixed copper (pads, hand pre-routes) is a hard obstacle. Every routed connection (signal trees and the
pad-to-plane stubs of GND / +5V) may overlap the clearance zones of other connections at a price that
rises each iteration (present congestion) and stays (history), until nothing overlaps.
"""
import heapq
import math

import numpy as np

import router as R

MOVES = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]


class Conn:
    """One routing job: a net tree over pad groups, or a stub from one pad to a via into a plane."""

    def __init__(self, net, groups, width, neck, plane=False):
        self.net, self.groups, self.width, self.neck, self.plane = net, groups, width, neck, plane
        self.paths = []          # list of paths (each a list of (li, i, j) plus optional ('via', i, j))
        self.foot = None         # (3, N, N) bool copper footprint
        self.vias = []           # (i, j)
        self.zone = {}           # r -> (3, N, N) dilated footprint for each zone radius in use


class Negotiator:
    def __init__(self, B, cmap):
        self.B = B
        self.cmap = cmap
        self.conns = []
        self.radii = sorted({round(w / 2 + R.CLEAR + R.SLOP, 4) for w in (R.SIGNAL_W, R.NECK_W, 0.3, 0.4)} |
                            {round(R.VIA_D / 2 + R.CLEAR + R.SLOP, 4)})
        self.S = {r: np.zeros((3, R.NX, R.NY), np.int16) for r in self.radii}
        self.hist = np.zeros((3, R.NX, R.NY), np.float32)
        self._blk, self._vblk = {}, {}
        self.hw = 1.6              # weighted A*: greedier, much faster, slightly longer paths
        self.max_expand = 900000

    def own_fixed(self, net):
        if not hasattr(self, '_own'):
            self._own = {}
        if net not in self._own:
            n = self.B.nid[net]
            self._own[net] = np.stack([self.B.occ[k] == n for k in range(3)])
        return self._own[net]

    def fixed_blocked(self, c):
        key = (c.net, c.width, c.neck is not None)
        if key not in self._blk:
            blk = self.B.blocked(c.net, c.width)
            if c.neck is not None:
                blk = np.where(c.neck, blk & self.B.blocked(c.net, R.NECK_W), blk)
            self._blk[key] = blk
        if c.net not in self._vblk:
            self._vblk[c.net] = self.B.via_blocked(c.net)
        return self._blk[key], self._vblk[c.net]

    # ------------------------------------------------------------ bookkeeping
    def centre(self, c):
        m = np.zeros((3, R.NX, R.NY), bool)
        for path in c.paths:
            for p in path:
                if p[0] == 'via':
                    m[:, p[1], p[2]] = True
                else:
                    m[p[0], p[1], p[2]] = True
        return m

    def footprint(self, c):
        f = np.zeros((3, R.NX, R.NY), bool)
        vias = []
        for path in c.paths:
            pts = [p for p in path if p[0] != 'via']
            for (a, b) in zip(pts, pts[1:]):
                if a[0] == b[0]:
                    w = c.width
                    if c.neck is not None and (c.neck[a[0], a[1], a[2]] or c.neck[b[0], b[1], b[2]]):
                        w = min(c.width, R.NECK_W)
                    f[a[0]] |= R.seg_mask(R.CX[a[1]], R.CY[a[2]], R.CX[b[1]], R.CY[b[2]], w / 2)
                elif (a[1], a[2]) == (b[1], b[2]):
                    vias.append((a[1], a[2]))
            if len(pts) == 1:
                f[pts[0][0]] |= R.circle_mask(R.CX[pts[0][1]], R.CY[pts[0][2]], c.width / 2)
            if path[-1][0] == 'via':
                vias.append((path[-1][1], path[-1][2]))
        for (i, j) in vias:
            m = R.circle_mask(R.CX[i], R.CY[j], R.VIA_D / 2)
            f |= m[None, :, :]
        return f, vias

    def add(self, c, sign):
        multi = self.multi.get(c.net)
        for r in self.radii:
            if sign > 0:
                c.zone[r] = np.stack([R.dilate(c.foot[k], r) for k in range(3)])
            self.S[r] += sign * c.zone[r].astype(np.int16)
            if multi is not None:
                multi[r] += sign * c.zone[r].astype(np.int16)

    def others(self, c, r):
        """Zone count of every other net at radius r (copper of the same net never conflicts)."""
        multi = self.multi.get(c.net)
        if multi is not None:
            return (self.S[r] - multi[r]).astype(np.float32)
        s = self.S[r].astype(np.float32)
        if c.zone.get(r) is not None:
            s -= c.zone[r]
        return s

    def set_conns(self, conns):
        self.conns = conns
        count = {}
        for c in conns:
            count[c.net] = count.get(c.net, 0) + 1
        self.multi = {n: {r: np.zeros((3, R.NX, R.NY), np.int16) for r in self.radii} for n, k in count.items() if k > 1}

    # ------------------------------------------------------------ search
    def astar(self, c, src, tgt, pf, via_target=False, max_cost=None):
        width = c.width
        blk, vblk = self.fixed_blocked(c)
        r_w = round(width / 2 + R.CLEAR + R.SLOP, 4)
        r_n = round(R.NECK_W / 2 + R.CLEAR + R.SLOP, 4)
        r_v = round(R.VIA_D / 2 + R.CLEAR + R.SLOP, 4)
        occ = self.others(c, r_w)
        if c.neck is not None:
            occ = np.where(c.neck, self.others(c, r_n), occ)
        occ = np.where(self.own_fixed(c.net), 0.0, occ)      # inside own pads / pre-routes: never a conflict
        step = self.cmap * (1.0 + self.hist) + pf * occ
        vocc = self.others(c, r_v).sum(axis=0)
        vpen = R.VIA_COST * (1.0 + self.hist.mean(axis=0)) + pf * vocc * 3.0
        NN = R.NX * R.NY
        Bl = blk.ravel().tolist()
        V = vblk.ravel().tolist()
        Cst = step.ravel().tolist()
        Vp = vpen.ravel().tolist()
        if via_target:
            T = None
            tl = None
        else:
            tg = tgt & ~blk
            if not tg.any():
                return None
            T = tg.ravel().tolist()
            ti, tj = np.nonzero(tg.any(axis=0))
            tl = (ti.min(), tj.min(), ti.max(), tj.max())

        def h(i, j):
            if tl is None:
                return 0.0
            dx = max(tl[0] - i, 0, i - tl[2])
            dy = max(tl[1] - j, 0, j - tl[3])
            return (max(dx, dy) + 0.414 * min(dx, dy)) * self.hw
        start = src & ~blk
        si = np.argwhere(start)
        if len(si) == 0:
            return None
        g, prev, pq = {}, {}, []
        GOAL = -1
        for li, i, j in si:
            k = int(li) * NN + int(i) * R.NY + int(j)
            g[k] = 0.0
            heapq.heappush(pq, (h(int(i), int(j)), 0.0, k))
        expanded = 0
        while pq:
            f, cost, k = heapq.heappop(pq)
            if k == GOAL:
                return self._path(prev, prev[GOAL]) + [('via',) + divmod(prev[GOAL] % NN, R.NY)]
            if cost > g.get(k, 1e18):
                continue
            li, rem = divmod(k, NN)
            i, j = divmod(rem, R.NY)
            if not via_target and T[k]:
                return self._path(prev, k)
            expanded += 1
            if expanded > self.max_expand or (max_cost is not None and cost > max_cost):
                return None
            base = li * NN
            for di, dj, cc in MOVES:
                a, b = i + di, j + dj
                if 0 <= a < R.NX and 0 <= b < R.NY:
                    kk = base + a * R.NY + b
                    if Bl[kk]:
                        continue
                    if di and dj and (Bl[base + (i + di) * R.NY + j] or Bl[base + i * R.NY + j + dj]):
                        continue
                    nc = cost + cc * Cst[kk]
                    if nc < g.get(kk, 1e18):
                        g[kk] = nc
                        prev[kk] = k
                        heapq.heappush(pq, (nc + h(a, b), nc, kk))
            if not V[rem]:
                if via_target and cost > 0:
                    nc = cost + Vp[rem]
                    if nc < g.get(GOAL, 1e18):
                        g[GOAL] = nc
                        prev[GOAL] = k
                        heapq.heappush(pq, (nc, nc, GOAL))
                for lj in range(3):
                    if lj != li:
                        kk = lj * NN + rem
                        if not Bl[kk]:
                            nc = cost + Vp[rem]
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
        NN = R.NX * R.NY
        res = []
        for k in out[::-1]:
            li, rem = divmod(k, NN)
            i, j = divmod(rem, R.NY)
            res.append((li, i, j))
        return res

    def route_conn(self, c, pf):
        c.paths = []
        if c.plane:
            path = self.astar(c, c.groups[0][1], None, pf, via_target=True, max_cost=120)
            if path is None:
                return False
            c.paths.append(path)
            return True
        tree = c.groups[0][1].copy()
        rest = list(c.groups[1:])
        while rest:
            tidx = np.argwhere(tree)
            tc = tidx[:, 1].mean(), tidx[:, 2].mean()
            rest.sort(key=lambda gm: math.hypot(np.argwhere(gm[1])[:, 1].mean() - tc[0], np.argwhere(gm[1])[:, 2].mean() - tc[1]))
            gp, gm = rest.pop(0)
            path = self.astar(c, gm, tree, pf)
            if path is None:
                return False
            c.paths.append(path)
            tmp = Conn(c.net, [], c.width, c.neck)
            tmp.paths = [path]
            fp, _ = self.footprint(tmp)
            tree |= fp | gm
        return True

    # ------------------------------------------------------------ main loop
    def run(self, iterations=40, log=print):
        pf = 0.4
        for it in range(iterations):
            fails = []
            for c in self.conns:
                if c.foot is not None:
                    self.add(c, -1)
                ok = self.route_conn(c, pf)
                if not ok:
                    fails.append(c.net)
                    c.foot = np.zeros((3, R.NX, R.NY), bool)
                    c.zone = {}
                    for r in self.radii:
                        c.zone[r] = np.zeros((3, R.NX, R.NY), bool)
                    continue
                c.foot, c.vias = self.footprint(c)
                self.add(c, +1)
            over = self.overuse()
            log('iteration %2d: overlapping connections %d, failed %s | %s' % (it + 1, len(over), sorted(set(fails)) or 'none',
                                                                              ' '.join(sorted(c.net for c in over))))
            if not over and not fails:
                return True
            for c in over:
                r = round(c.width / 2 + R.CLEAR + R.SLOP, 4)
                s = self.others(c, r)
                self.hist += 0.4 * (R.dilate_stack(self.centre(c) & ~self.own_fixed(c.net), 0.1) & (s > 0))
            pf = min(pf * 1.4, 40.0)
        return False

    def overuse(self):
        out = []
        rv = round(R.VIA_D / 2 + R.CLEAR + R.SLOP, 4)
        for c in self.conns:
            if c.foot is None or not c.foot.any():
                continue
            r = round(min(c.width, R.NECK_W if c.neck is not None else c.width) / 2 + R.CLEAR + R.SLOP, 4)
            cen = self.centre(c) & ~self.own_fixed(c.net)
            s = self.others(c, r)
            bad = (s[cen] > 0).any()
            if not bad and c.vias:
                sv = self.others(c, rv)
                for (i, j) in c.vias:
                    if (sv[:, i, j] > 0).any():
                        bad = True
                        break
            if bad:
                out.append(c)
        return out

    def commit(self):
        """Write the final paths into the board (wires, vias, anchors)."""
        for c in self.conns:
            for path in c.paths:
                self.B.commit(c.net, path, c.width, neck=c.neck)
