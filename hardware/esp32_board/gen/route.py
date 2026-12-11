"""Route the oyadori board and write the routed EAGLE files.

usage: KICAD_FP_DIR=... python3 route.py <out_dir>
"""
import json
import math
import os
import sys
import time

import numpy as np

from boardsel import board
import geom
import build
import copper
import render
import router as R
from eagle import a, f

ORDER = board.ROUTE_ORDER
PLANE_NETS = {'GND': 2, '+5V': 15}      # nets carried by a pour on an inner layer; their pads get a stub + via
PREWIRED = board.PREWIRED                # plane-net pads that prewire() already ties to a via or another pad
R.WIDTH.update(getattr(board, 'WIDTH', {}))


def cost_map():
    c = np.ones((3, R.NX, R.NY), np.float64)
    if board.NAME == 'oyadori':
        ux, uy = board.U1_XY
        under = (np.abs(R.GX - ux) < 6.5) & (R.GY > uy - 6.5) & (R.GY < uy + 6.5)
        c[0][under] = 2.0 if os.environ.get('OPEN_MODULE') == '1' else 4.0
    c[1] *= 2.0                  # keep layer 15 mostly free for the +5V pour
    return c


def keepouts(B):
    globals()['keepouts_' + board.NAME](B)


def prewire(B, d, log):
    """Hand-placed copper for the selected board (prewire_oyadori, prewire_bff)."""
    globals()['prewire_' + board.NAME](B, d, log)


def keepouts_oyadori(B):
    ux, uy = board.U1_XY
    under_mod = (np.abs(R.GX - ux) < 5.15) & (np.abs(R.GY - uy) < 5.15)
    if os.environ.get('OPEN_MODULE') != '1':
        B.keepouts.append((0, under_mod, {'GND', 'USB_DP', 'USB_DN'}))  # top layer deep under the module: GND pour (USB may cross straight to J1)
    usb_keepouts(B, -7.325, {'USB_DP', 'USB_DN'})


def pads_of(d, net):
    out = []
    for part, pin in d.nets[net]:
        for pad in d.parts[part].ds.connects[pin]:
            out.append((part, pad))
    return out


def centroid(mask):
    idx = np.argwhere(mask)
    return idx[:, 1].mean(), idx[:, 2].mean()


def route_net(B, d, net, cmap, log):
    pads = pads_of(d, net)
    width = R.WIDTH.get(net, R.SIGNAL_W)
    neck = None
    if width > R.NECK_W:
        own = np.zeros((3, R.NX, R.NY), bool)
        for p in pads:
            own |= B.pad_cells(*p)
        neck = np.stack([R.dilate(own[k], 0.7) for k in range(3)])
    # merge pads that already touch (same part, several pads of one pin) into groups
    groups = []
    for p in pads:
        m = B.pad_cells(*p)
        for gidx, (gp, gm) in enumerate(groups):
            if any((R.dilate(gm[k], 0.06) & m[k]).any() for k in range(3)):
                groups[gidx] = (gp + [p], gm | m)
                break
        else:
            groups.append(([p], m))
    tree = groups[0][1].copy()
    rest = groups[1:]
    ok = True
    while rest:
        tc = centroid(tree)
        rest.sort(key=lambda g: math.hypot(centroid(g[1])[0] - tc[0], centroid(g[1])[1] - tc[1]))
        gp, gm = rest.pop(0)
        path = B.astar(net, gm, tree, width, cmap, neck=neck)
        if path is None:
            log.append('FAILED %s: %s' % (net, gp))
            ok = False
            continue
        tree |= B.commit(net, path, width, neck=neck) | gm
    return ok


def plane_stubs(B, d, net, cmap, log, skip_parts=()):
    """Every SMD pad of `net` gets a short stub to its own via into the inner pour."""
    n_ok, missing = 0, []
    width = R.WIDTH.get(net, 0.3)
    own = np.zeros((3, R.NX, R.NY), bool)
    for p in pads_of(d, net):
        own |= B.pad_cells(*p)
    neck = np.stack([R.dilate(own[k], 0.7) for k in range(3)])
    done = set()
    for part, pad in pads_of(d, net):
        if part in skip_parts or (part, pad) in PREWIRED:
            continue
        pnet, lis, m = B.pads[(part, pad)]
        if len(lis) == 3 or (part, pad) in done:
            continue
        src = B.pad_cells(part, pad)
        path = B.astar(net, src, None, width, cmap, neck=neck, via_target=True, max_cost=70)
        if path is None:
            missing.append('%s.%s' % (part, pad))      # joined later by repair()
            continue
        B.commit(net, path, width, neck=neck)
        n_ok += 1
    log.append('%s stubs %d, without own via (pour only): %s' % (net, n_ok, ', '.join(missing) or 'none'))
    return missing


def repair(B, d, net, pours, cmap, log, rounds=60):
    """Join islands of a pour net with traces until all its pads are connected."""
    width = R.WIDTH.get(net, R.SIGNAL_W)
    own = np.zeros((3, R.NX, R.NY), bool)
    for p in pads_of(d, net):
        own |= B.pad_cells(*p)
    neck = np.stack([R.dilate(own[k], 0.7) for k in range(3)])
    stuck = set()
    for _ in range(rounds):
        isl = B.islands(net, pours, pads_of(d, net))
        if len(isl) <= 1:
            return True
        isl.sort(key=len, reverse=True)
        cand = [g for g in isl[1:] if tuple(g) not in stuck]
        if not cand:
            break
        main, small = isl[0], cand[-1]
        src = np.zeros((3, R.NX, R.NY), bool)
        for p in small:
            src |= B.pad_cells(*p)
        # any copper of the net outside this island is a valid target (other islands get merged later)
        dst = B.net_cells(net) & ~src
        for g in isl:
            if g is not small:
                for p in g:
                    dst |= B.pad_cells(*p)
        path = B.astar(net, src, dst, width, cmap, neck=neck, max_cost=900)
        if path is None:
            path = B.astar(net, src, dst, R.NECK_W, cmap, max_cost=900)
            if path is None:
                log.append('%s: could not join %s' % (net, small))
                stuck.add(tuple(small))
                continue
            B.commit(net, path, R.NECK_W)
        else:
            B.commit(net, path, width, neck=neck)
    return len(B.islands(net, pours, pads_of(d, net))) <= 1


def module_gnd_vias(B, log):
    ux, uy = board.U1_XY
    vb = B.via_blocked('GND')
    placed = 0
    for dx, dy in ((-4.2, 3.6), (4.2, 3.6), (-4.2, -3.9), (4.2, -3.9), (0, 3.9), (0, -4.3), (-4.3, 0), (4.3, 0)):
        i, j = R.to_cell(ux + dx, uy + dy)
        best = None
        for di in range(-12, 13):
            for dj in range(-12, 13):
                a_, b_ = i + di, j + dj
                if not vb[a_, b_]:
                    dd = di * di + dj * dj
                    if best is None or dd < best[0]:
                        best = (dd, a_, b_)
        if best:
            B.add_via('GND', best[1], best[2])
            vb = B.via_blocked('GND')
            placed += 1
    log.append('GND vias under the module: %d' % placed)


def signals_xml(B, d):
    out = {}
    for net in d.nets:
        items = []
        for (n, layer, x1, y1, x2, y2, w) in B.wires:
            if n == net and (abs(x1 - x2) > 1e-6 or abs(y1 - y2) > 1e-6):
                items.append('<wire %s/>' % a(x1=f(x1), y1=f(y1), x2=f(x2), y2=f(y2), width=f(w), layer=layer))
        for (n, x, y) in B.vias:
            if n == net:
                items.append('<via %s/>' % a(x=f(x), y=f(y), extent='1-16', drill=f(R.VIA_DRILL), diameter=f(R.VIA_D)))
        out[net] = '\n'.join(items)
    pts = copper.pour_outline()
    out['GND'] += '\n' + '\n'.join(copper.polygon(layer, 1 if layer == 2 else 2, pts) for layer in (1, 2, 16))
    out['+5V'] += '\n' + copper.polygon(15, 1, pts)
    return out


def via_with_stub(B, net, layer, x, y, toward, width, radius=1.2):
    """Free via near `toward` and a wire from (x, y) to it."""
    ij = B.find_via(net, toward[0], toward[1], radius=radius)
    if ij is None:
        raise RuntimeError('no via spot for %s near %s' % (net, toward))
    vx, vy = R.CX[ij[0]], R.CY[ij[1]]
    B.draw(net, layer, x, y, vx, vy, width)
    B.add_via(net, *ij)


def prewire_amp_gnd(B, d):
    """MAX98357A (U3, bottom side): exposed pad tied to the GND pins, and one GND via just outside."""
    u3 = d.parts['U3']
    ep = geom.pad_center(u3, '17')
    for pin in ('3', '11', '15'):
        x, y = geom.pad_center(u3, pin)
        B.draw('GND', 16, ep[0], ep[1], x, y, 0.2)          # exposed pad to the GND pins
    for pin in ('11', '3', '15'):                            # first GND pin with a free via spot just outside
        x, y = geom.pad_center(u3, pin)
        dx, dy = x - ep[0], y - ep[1]
        L = math.hypot(dx, dy)
        try:
            via_with_stub(B, 'GND', 16, x, y, (x + 0.95 * dx / L, y + 0.95 * dy / L), 0.2, radius=0.45)
            break
        except RuntimeError:
            continue


def prewire_usb_vbus(B, d):
    """USB4110 (J1, bottom side): a +5V via behind each VBUS pad pair (A9/B4 and A4/B9 share a position)."""
    j1 = d.parts['J1']
    for pad in ('A9', 'A4'):
        x, y = geom.pad_center(j1, pad)
        via_with_stub(B, '+5V', 16, x, y, (x + (0.15 if x > 0 else -0.15), y + 1.345), 0.4, radius=0.4)


def usb_keepouts(B, usb_y, allowed_tails):
    """No bottom traces under the USB-C body, only short stubs behind its tails, no vias under the plug cavity.
    usb_y: the body centre (the receptacle's footprint origin)."""
    usb_x = np.abs(R.GX) < 4.7
    B.keepouts.append((2, usb_x & (R.GY < usb_y + 2.025), set()))
    B.keepouts.append((2, usb_x & (R.GY >= usb_y + 2.025) & (R.GY < usb_y + 2.975), allowed_tails))
    B.keepouts.append(('via', usb_x & (R.GY < usb_y + 1.325), set()))


def keepouts_wing(B):
    x0, y0, x1, y1 = board.MODULE_INNER
    under = (R.GX > x0) & (R.GX < x1) & (R.GY > y0) & (R.GY < y1)
    B.keepouts.append((2, under, {'GND'}))        # module side, under the module body: GND only
    usb_keepouts(B, board.USB_Y, {'CC1', 'CC2', 'USB_DP', 'USB_DN'})


def prewire_wing(B, d, log):
    prewire_amp_gnd(B, d)
    prewire_usb_vbus(B, d)
    pc = geom.pad_center
    # amplifier VDD (U3 7, 8) to the +5V end of C7, which has its own via
    p7, p8, c7 = pc(d.parts['U3'], '7'), pc(d.parts['U3'], '8'), pc(d.parts['C7'], '1')
    B.draw('+5V', 16, p7[0], p7[1], p8[0], p8[1], 0.25)
    B.draw('+5V', 16, p8[0], p8[1], c7[0], c7[1], 0.25)
    # mic: VDD and GND straight to its capacitor (right of the mic)
    for mp, cp, net in (('1', '1', '+3V3'), ('6', '2', 'GND')):
        a, b = pc(d.parts['MK1'], mp), pc(d.parts['C8'], cp)
        B.draw(net, 16, a[0], a[1], b[0], b[1], 0.2)


def keepouts_bff(B):
    usb_keepouts(B, board.USB_Y, {'CC1', 'CC2'})


def prewire_bff(B, d, log):
    """Hand-placed copper for the XIAO add-on board."""
    prewire_amp_gnd(B, d)
    prewire_usb_vbus(B, d)


def prewire_oyadori(B, d, log):
    """Hand-placed copper where the grid router gets boxed in."""
    prewire_amp_gnd(B, d)
    prewire_usb_vbus(B, d)
    # LDO input: VIN to its capacitor, and one via from there into the +5V layer
    vin, c1 = geom.pad_center(d.parts['U2'], '1'), geom.pad_center(d.parts['C1'], '1')
    B.draw('+5V', 16, vin[0], vin[1], c1[0], c1[1], 0.3)
    via_with_stub(B, '+5V', 16, c1[0], c1[1], (c1[0] - 0.9, c1[1]), 0.3, radius=0.8)
    c10 = d.parts['C10']
    x, y = geom.pad_center(c10, '1')
    ox, _ = geom.pad_center(c10, '2')
    via_with_stub(B, '+5V', 16, x, y, (x, y - 0.9), 0.4, radius=1.0)
    # explicit GND joins that a pour may not make: the mic's ring segments and the module's top pad row
    mk = d.parts['MK1']
    lay = 1 if mk.brd[3] == 'top' else 16
    ring = ['3'] + ['3@%d' % i for i in range(2, 13)]
    pts = [geom.pad_center(mk, n) for n in ring]
    for k in range(len(pts)):
        a_, b_ = pts[k], pts[(k + 1) % len(pts)]
        B.draw('GND', lay, a_[0], a_[1], b_[0], b_[1], 0.2)
    for pad, ring_pad in (('4', '3@5'),):                      # L/R to the ring (GND = left channel)
        p1, p2 = geom.pad_center(mk, pad), geom.pad_center(mk, ring_pad)
        B.draw('GND', lay, p1[0], p1[1], p2[0], p2[1], 0.2)
    # mic VDD straight down to its decoupling capacitor
    v, c8 = geom.pad_center(mk, '1'), geom.pad_center(d.parts['C8'], '1')
    B.draw('+3V3', lay, v[0], v[1], c8[0], c8[1], 0.2)
    u1 = d.parts['U1']
    row = ['62'] + [str(n) for n in range(60, 45, -1)] + ['65']
    pts = [geom.pad_center(u1, n) for n in row]
    for a_, b_ in zip(pts, pts[1:]):
        B.draw('GND', 1, a_[0], a_[1], b_[0], b_[1], 0.2)
    for a_, b_ in (('62', '1'), ('1', '2')):
        p1, p2 = geom.pad_center(u1, a_), geom.pad_center(u1, b_)
        B.draw('GND', 1, p1[0], p1[1], p2[0], p2[1], 0.2)
    # no vias between the module's centre pads: the 0.45 mm gaps leave a via only 0.07 mm from the pads
    # the module's bottom corner GND pads get their own via (traces hugging the corner cut them off the top pour);
    # the left one also ties the servo-2 GND hole, which sits in the narrow strip beside the module
    for pad, (vx, vy), extra in (('63', (-7.8, -8.8), ('J3', '1')), ('64', (7.0, -9.6), None)):
        p = geom.pad_center(u1, pad)
        i, j = R.to_cell(vx, vy)
        B.add_via('GND', i, j)
        B.draw('GND', 1, p[0], p[1], R.CX[i], R.CY[j], 0.25)
        if extra:
            q = geom.pad_center(d.parts[extra[0]], extra[1])
            B.draw('GND', 1, q[0], q[1], R.CX[i], R.CY[j], 0.25)
    # module GND pins 42/43 (right column) to a via just inside the ring
    p42, p43 = geom.pad_center(u1, '42'), geom.pad_center(u1, '43')
    B.draw('GND', 1, p42[0], p42[1], p43[0], p43[1], 0.2)
    c7 = geom.pad_center(u1, '61@7')                         # top-right centre pad (GND)
    B.draw('GND', 1, p43[0], p43[1], c7[0], c7[1], 0.3)
    centre = [geom.pad_center(u1, n) for n in ['61'] + ['61@%d' % i for i in range(2, 10)]]
    for a_ in centre:
        for b_ in centre:
            if a_ < b_ and abs(math.hypot(a_[0] - b_[0], a_[1] - b_[1]) - 1.65) < 0.01:
                B.draw('GND', 1, a_[0], a_[1], b_[0], b_[1], 0.3)
    module_gnd_vias(B, log)


def run_once(d, order):
    B = R.Board(d)
    keepouts(B)
    cmap = cost_map()
    log, failed = [], []
    prewire(B, d, log)
    fan_first = os.environ.get('FANOUT_FIRST', '0') == '1'
    if fan_first:
        plane_stubs(B, d, '+5V', cmap, log)           # fan-out of the plane nets first
        plane_stubs(B, d, 'GND', cmap, log, skip_parts=board.STUB_SKIP)
    for net in order:
        if not route_net(B, d, net, cmap, log):
            failed.append(net)
    if not fan_first:
        plane_stubs(B, d, '+5V', cmap, log)
        plane_stubs(B, d, 'GND', cmap, log, skip_parts=board.STUB_SKIP)
    return B, cmap, log, failed


def build_conns(B, d):
    import negotiate as NG
    conns = []
    order = [n for n in ORDER if n in d.nets] + [n for n in d.nets if n not in ORDER and n not in PLANE_NETS]
    for net in order:
        pads = pads_of(d, net)
        width = R.WIDTH.get(net, R.SIGNAL_W)
        neck = None
        if width > R.NECK_W:
            own = np.zeros((3, R.NX, R.NY), bool)
            for p in pads:
                own |= B.pad_cells(*p)
            neck = np.stack([R.dilate(own[k], 0.7) for k in range(3)])
        groups = []
        for p in pads:
            m = B.pad_cells(*p)
            for gi, (gp, gm) in enumerate(groups):
                if any((R.dilate(gm[k], 0.06) & m[k]).any() for k in range(3)):
                    groups[gi] = (gp + [p], gm | m)
                    break
            else:
                groups.append(([p], m))
        if len(groups) > 1:
            conns.append(NG.Conn(net, groups, width, neck))
    skip = PREWIRED
    for net in ('+5V', 'GND'):
        width = R.WIDTH.get(net, 0.3)
        own = np.zeros((3, R.NX, R.NY), bool)
        for p in pads_of(d, net):
            own |= B.pad_cells(*p)
        neck = np.stack([R.dilate(own[k], 0.7) for k in range(3)])
        seen = []
        for p in pads_of(d, net):
            part, pad = p
            pnet, lis, m = B.pads[p]
            if part == 'U1' or p in skip or len(lis) == 3:
                continue
            if any((m & s).any() for s in seen):          # stacked pads (USB-C A1/B12 ...)
                continue
            seen.append(m)
            conns.append(NG.Conn(net, [([p], B.pad_cells(*p))], width, neck, plane=True))
    return conns


def negotiated(d, log):
    import negotiate as NG
    B = R.Board(d)
    keepouts(B)
    cmap = cost_map()
    prewire(B, d, log)
    ng = NG.Negotiator(B, cmap)
    ng.set_conns(build_conns(B, d))
    log.append('connections to negotiate: %d' % len(ng.conns))
    ok = ng.run(iterations=int(os.environ.get('NG_ITER', '30')), log=lambda m: print(m, flush=True))
    over = ng.overuse()
    failed = sorted({c.net for c in ng.conns if not c.paths} | {c.net for c in over})
    ng.commit()
    return B, cmap, failed


if __name__ == '__main__' and os.environ.get('NEGOTIATE', '1') == '1':
    OUT = sys.argv[1] if len(sys.argv) > 1 else '../eagle'
    d = board.build()
    t0 = time.time()
    log = []
    B, cmap, failed = negotiated(d, log)
    for net, pours in (('+5V', (15,)), ('GND', (1, 2, 16))):
        log.append('%s repair: %s' % (net, 'ok' if repair(B, d, net, pours, cmap, log) else 'INCOMPLETE'))
    for net, pours in (('+5V', (15,)), ('GND', (1, 2, 16))):
        islands = B.islands(net, pours, [p for p in pads_of(d, net)])
        log.append('%s connectivity: %s' % (net, 'all pads joined' if len(islands) == 1 else 'SPLIT %s' % islands))
    for net in d.nets:
        if net not in PLANE_NETS:
            islands = B.islands(net, (), [p for p in pads_of(d, net)])
            if len(islands) != 1:
                log.append('%s SPLIT: %s' % (net, islands))
    import drc
    errs = drc.check(d, B.wires, B.vias, clear=0.12, edge=0.3, hole=0.15)
    dang = drc.dangling(d, B.wires, B.vias)
    log.append('self-DRC: %d clearance/edge problems, %d dangling wire ends' % (len(errs), len(dang)))
    for e in errs[:40]:
        log.append('  DRC %s | %s | %s' % e)
    for e in dang[:20]:
        log.append('  DANGLING %s L%d (%.3f, %.3f)' % (e[0], e[1], e[2][0], e[2][1]))
    print('\n'.join(log))
    print('not converged:', failed or 'none')
    print('wires', len(B.wires), 'vias', len(B.vias), 'time %.0fs' % (time.time() - t0))
    tracks = [((x1, y1), (x2, y2), w, layer) for (n, layer, x1, y1, x2, y2, w) in B.wires]
    render.render(d, board.OUTLINE, os.path.join(OUT, 'routed_preview.png'), keepouts=board.DRAW_KEEPOUTS,
                  tracks=tracks, vias=[(x, y, R.VIA_D) for (n, x, y) in B.vias], title='routed (negotiated): red top, purple inner 15, blue bottom')
    build.write_eagle(d, OUT, signals_extra=signals_xml(B, d))
    json.dump({'wires': B.wires, 'vias': B.vias, 'log': log, 'failed': failed}, open(os.path.join(OUT, 'route_result.json'), 'w'))
    print('wrote', OUT)
    sys.exit(0)


if __name__ == '__main__':
    OUT = sys.argv[1] if len(sys.argv) > 1 else '../eagle'
    d = board.build()
    t0 = time.time()
    order = [n for n in ORDER if n in d.nets] + [n for n in d.nets if n not in ORDER and n not in PLANE_NETS]
    import random
    rng = random.Random(int(os.environ.get('SEED', '0')))
    best, score = None, {}
    for attempt in range(int(os.environ.get('PASSES', '6'))):
        B, cmap, log, failed = run_once(d, order)
        if not failed:                                     # signals done: the pours must join too
            for net, pours in (('+5V', (15,)), ('GND', (1, 2, 16))):
                ok = repair(B, d, net, pours, cmap, log)
                log.append('%s repair: %s' % (net, 'ok' if ok else 'INCOMPLETE'))
                if not ok:
                    failed.append(net)
                    isl = B.islands(net, pours, pads_of(d, net))
                    print('  %s islands: %s' % (net, sorted(isl, key=len)[:-1]), flush=True)
        print('pass %d: failed %s' % (attempt + 1, failed or 'none'), flush=True)
        rank = (sum(n not in PLANE_NETS for n in failed), len(failed))    # all signals routed beats a pour gap
        if best is None or rank < best[4]:
            best = (B, cmap, log, failed, rank)
        if not failed:
            break
        # nets that failed in any pass keep moving up (oscillating 'failed first' orders never settle)
        for n in failed:
            score[n] = score.get(n, 0) + 1
        jitter = {n: rng.random() if os.environ.get('SEED') else 0 for n in order}
        order = sorted(order, key=lambda n: (-score.get(n, 0) - 0.9 * jitter[n], order.index(n)))
    B, cmap, log, failed, _rank = best
    for net, pours in (('+5V', (15,)), ('GND', (1, 2, 16))):
        islands = B.islands(net, pours, [p for p in pads_of(d, net)])
        log.append('%s connectivity (pours on %s): %s' % (net, pours, 'all pads joined' if len(islands) == 1 else 'SPLIT into %d: %s' % (len(islands), islands)))
    for net in d.nets:
        if net in PLANE_NETS:
            continue
        islands = B.islands(net, (), [p for p in pads_of(d, net)])
        if len(islands) != 1:
            log.append('%s SPLIT: %s' % (net, islands))
    import drc
    errs = drc.check(d, B.wires, B.vias, clear=0.12, edge=0.3, hole=0.15)
    dang = drc.dangling(d, B.wires, B.vias)
    log.append('self-DRC: %d clearance/edge problems, %d dangling wire ends' % (len(errs), len(dang)))
    for e in errs[:40]:
        log.append('  DRC %s | %s | %s' % e)
    for e in dang[:40]:
        log.append('  DANGLING %s L%d (%.3f, %.3f)' % (e[0], e[1], e[2][0], e[2][1]))
    print('\n'.join(log))
    print('unrouted nets:', failed or 'none')
    print('wires', len(B.wires), 'vias', len(B.vias), 'time %.0fs' % (time.time() - t0))
    tracks = [((x1, y1), (x2, y2), w, layer) for (n, layer, x1, y1, x2, y2, w) in B.wires]
    render.render(d, board.OUTLINE, os.path.join(OUT, 'routed_preview.png'), keepouts=board.DRAW_KEEPOUTS,
                  tracks=tracks, vias=[(x, y, R.VIA_D) for (n, x, y) in B.vias], title='routed (generator): red top, purple inner 15, blue bottom')
    build.write_eagle(d, OUT, signals_extra=signals_xml(B, d))
    json.dump({'wires': B.wires, 'vias': B.vias, 'log': log, 'failed': failed}, open(os.path.join(OUT, 'route_result.json'), 'w'))
    print('wrote', OUT)
