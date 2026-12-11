"""Minimal RS-274X / Excellon renderer, to look at the files that go to JLCPCB.

usage: python3 gerbview.py <gerber dir> <drill file> <out.png>
Draws each copper layer, the mask, silkscreen and drills in panels (top view, mm).
Supports: FS/MO, AD (C, R, O, P, macros drawn by their bounding circle), D01/D02/D03,
G01/G02/G03 (multi-quadrant), G36/G37 regions, LPD/LPC.
"""
import math
import os
import re
import sys

from PIL import Image, ImageDraw

S = 30


class Gerber:
    def __init__(self, text):
        self.ap = {}
        self.ops = []          # ('line', pts, ap) ('flash', x, y, ap) ('region', pts, dark)
        self.unit = 1.0
        self.fmt = (3, 4)
        self.parse(text)

    def num(self, s):
        if s is None:
            return None
        neg = s.startswith('-')
        s = s.lstrip('+-')
        v = int(s) / (10 ** self.fmt[1]) if '.' not in s else float(s)
        return (-v if neg else v) * self.unit

    def parse(self, text):
        x = y = 0.0
        cur = None
        mode = 'G01'
        region = None
        dark = True
        for blk in re.findall(r'%[^%]*%|[^*%]+\*', text, re.S):
            blk = blk.strip()
            if blk.startswith('%'):
                body = blk.strip('%')
                if body.startswith('FS'):
                    m = re.search(r'X(\d)(\d)', body)
                    self.fmt = (int(m.group(1)), int(m.group(2)))
                elif body.startswith('MOIN'):
                    self.unit = 25.4
                elif body.startswith('MOMM'):
                    self.unit = 1.0
                elif body.startswith('AD'):
                    m = re.match(r'ADD(\d+)([A-Za-z0-9_]+),?([^*]*)', body)
                    if m:
                        n, kind, args = int(m.group(1)), m.group(2), m.group(3)
                        vals = [float(v) * self.unit for v in args.split('X') if v.strip()] if args else []
                        self.ap[n] = (kind, vals)
                elif body.startswith('LPC'):
                    dark = False
                elif body.startswith('LPD'):
                    dark = True
                continue
            b = blk.rstrip('*')
            if b.startswith('G04') or not b:
                continue
            for g in re.findall(r'G0?(\d+)', b):
                g = int(g)
                if g in (1, 2, 3):
                    mode = 'G0%d' % g
                elif g == 36:
                    region = []
                elif g == 37:
                    if region and len(region) > 2:
                        self.ops.append(('region', region, dark))
                    region = None
            m = re.match(r'(?:G\d+)?D(\d+)$', b)
            if m and int(m.group(1)) >= 10:
                cur = int(m.group(1))
                continue
            mx = re.search(r'X([+-]?\d+)', b)
            my = re.search(r'Y([+-]?\d+)', b)
            mi = re.search(r'I([+-]?\d+)', b)
            mj = re.search(r'J([+-]?\d+)', b)
            md = re.search(r'D0?([123])$', b)
            nx = self.num(mx.group(1)) if mx else x
            ny = self.num(my.group(1)) if my else y
            if not md:
                x, y = nx, ny
                continue
            d = int(md.group(1))
            if d == 1:
                pts = [(x, y), (nx, ny)]
                if mode in ('G02', 'G03'):
                    i_ = self.num(mi.group(1)) if mi else 0.0
                    j_ = self.num(mj.group(1)) if mj else 0.0
                    cx, cy = x + i_, y + j_
                    r = math.hypot(x - cx, y - cy)
                    a0 = math.atan2(y - cy, x - cx)
                    a1 = math.atan2(ny - cy, nx - cx)
                    if mode == 'G03':
                        while a1 <= a0:
                            a1 += 2 * math.pi
                    else:
                        while a1 >= a0:
                            a1 -= 2 * math.pi
                    n = max(4, int(abs(a1 - a0) * r * 10))
                    pts = [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
                if region is not None:
                    if not region:
                        region.append((x, y))
                    region.extend(pts[1:])
                else:
                    self.ops.append(('line', pts, cur, dark))
            elif d == 2:
                if region is not None and region:
                    if len(region) > 2:
                        self.ops.append(('region', region, dark))
                    region = []
            elif d == 3:
                self.ops.append(('flash', nx, ny, cur, dark))
            x, y = nx, ny


def draw_gerber(g, d, P, col):
    clear = (255, 255, 255)
    for op in g.ops:
        if op[0] == 'region':
            d.polygon([P(*p) for p in op[1]], fill=col if op[2] else clear)
        elif op[0] == 'line':
            kind, vals = g.ap.get(op[2], ('C', [0.1]))
            w = max(1, int((vals[0] if vals else 0.1) * S))
            fill = col if op[3] else clear
            d.line([P(*p) for p in op[1]], fill=fill, width=w)
            r = w / 2
            for p in (op[1][0], op[1][-1]):
                q = P(*p)
                d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=fill)
        elif op[0] == 'flash':
            kind, vals = g.ap.get(op[3], ('C', [0.1]))
            q = P(op[1], op[2])
            fill = col if op[4] else clear
            if kind == 'C' or not vals:
                r = (vals[0] if vals else 0.1) / 2 * S
                d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=fill)
            elif kind in ('R', 'O') and len(vals) >= 2:
                hw, hh = vals[0] / 2 * S, vals[1] / 2 * S
                if kind == 'R':
                    d.rectangle([q[0] - hw, q[1] - hh, q[0] + hw, q[1] + hh], fill=fill)
                else:
                    d.rounded_rectangle([q[0] - hw, q[1] - hh, q[0] + hw, q[1] + hh], radius=min(hw, hh), fill=fill)
            elif kind == 'P':
                r = vals[0] / 2 * S
                n = int(vals[1]) if len(vals) > 1 else 8
                rot = math.radians(vals[2]) if len(vals) > 2 else 0
                d.polygon([(q[0] + r * math.cos(rot + 2 * math.pi * k / n), q[1] - r * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)], fill=fill)
            else:
                r = (max(vals) if vals else 0.2) / 2 * S
                d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=fill)


def drills(path):
    out = []
    tools = {}
    unit = 1.0
    t = None
    zeros = 'LZ'
    for line in open(path, errors='ignore'):
        line = line.strip()
        if line.startswith('INCH'):
            unit = 25.4
        m = re.match(r'T(\d+)C([\d.]+)', line)
        if m:
            tools[int(m.group(1))] = float(m.group(2)) * unit
            continue
        m = re.match(r'T(\d+)$', line)
        if m:
            t = int(m.group(1))
            continue
        m = re.match(r'X([+-]?[\d.]+)Y([+-]?[\d.]+)', line)
        if m and t:
            xs, ys = m.group(1), m.group(2)
            x = float(xs) if '.' in xs else int(xs) / 1000.0
            y = float(ys) if '.' in ys else int(ys) / 1000.0
            out.append((x * unit if '.' in xs else x * (unit if unit != 1.0 else 1.0), y * unit if '.' in ys else y, tools.get(t, 0.3)))
    return out


def main(gdir, drill, out):
    names = ['copper_top_l1.gbr', 'copper_inner_l2.gbr', 'copper_inner_l3.gbr', 'copper_bottom_l4.gbr',
             'soldermask_top.gbr', 'soldermask_bottom.gbr', 'silkscreen_top.gbr', 'silkscreen_bottom.gbr', 'solderpaste_top.gbr', 'solderpaste_bottom.gbr']
    prof = Gerber(open(os.path.join(gdir, 'profile.gbr')).read())
    xs = [p[0] for op in prof.ops if op[0] == 'line' for p in op[1]]
    ys = [p[1] for op in prof.ops if op[0] == 'line' for p in op[1]]
    x0, x1, y0, y1 = min(xs) - 1, max(xs) + 1, min(ys) - 1, max(ys) + 1
    W, H = int((x1 - x0) * S), int((y1 - y0) * S) + 24
    cols = 5
    im = Image.new('RGB', (W * cols, H * 2), 'white')
    holes = drills(drill) if drill else []
    for k, nm in enumerate(names):
        ox, oy = (k % cols) * W, (k // cols) * H
        sub = Image.new('RGB', (W, H), 'white')
        d = ImageDraw.Draw(sub)
        P = lambda x, y: ((x - x0) * S, 24 + (y1 - y) * S)
        p = os.path.join(gdir, nm)
        if os.path.exists(p):
            draw_gerber(Gerber(open(p).read()), d, P, (180, 60, 40) if 'copper' in nm else (40, 90, 180) if 'mask' in nm else (60, 60, 60))
        draw_gerber(prof, d, P, (0, 160, 0))
        for (hx, hy, hd) in holes:
            q = P(hx, hy)
            r = hd / 2 * S
            d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], outline=(0, 0, 0))
        d.text((4, 4), nm.replace('.gbr', ''), fill=(0, 0, 0))
        im.paste(sub, (ox, oy))
    im.save(out)


if __name__ == '__main__':
    main(*sys.argv[1:4])
