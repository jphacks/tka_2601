"""Read a KiCad footprint (.kicad_mod) and turn it into an EAGLE package.

KiCad uses y pointing down, EAGLE y pointing up, so every y is negated.
Pads that share a number in KiCad (for example the 9 ground pads of the
ESP32-S3-MINI-1) get unique EAGLE names: '61', '61@2', '61@3', ...
The device connect then lists all of them for one pin.
"""
import re


def sexp(text):
    tokens = re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+', text)
    stack = [[]]
    for t in tokens:
        if t == '(':
            stack.append([])
        elif t == ')':
            node = stack.pop()
            stack[-1].append(node)
        else:
            stack[-1].append(t[1:-1] if t.startswith('"') else t)
    return stack[0][0]


def find(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


def one(node, key):
    r = find(node, key)
    return r[0] if r else None


def num(v):
    return float(v)


def load(path):
    return sexp(open(path, encoding='utf-8').read())


def pads(fp):
    """Return a list of dicts: name, kind ('smd'|'pth'|'npth'), x, y, rot, w, h, shape, drill, layers."""
    out = []
    seen = {}
    for p in find(fp, 'pad'):
        number, kind, shape = p[1], p[2], p[3]
        at = one(p, 'at')
        size = one(p, 'size')
        layers = one(p, 'layers')[1:]
        x, y = num(at[1]), -num(at[2])
        rot = -num(at[3]) if len(at) > 3 else 0.0
        w, h = num(size[1]), num(size[2])
        drill = None
        d = one(p, 'drill')
        if d is not None:
            vals = [v for v in d[1:] if not isinstance(v, list)]
            if vals and vals[0] == 'oval':
                drill = ('oval', num(vals[1]), num(vals[2]) if len(vals) > 2 else num(vals[1]))
            elif vals:
                drill = ('round', num(vals[0]))
        rr = one(p, 'roundrect_rratio')
        if number == '' and kind == 'np_thru_hole':
            number = 'NPTH'
        n = seen.get(number, 0) + 1
        seen[number] = n
        name = number if n == 1 else '%s@%d' % (number, n)
        out.append(dict(name=name, number=number, kind={'smd': 'smd', 'thru_hole': 'pth', 'np_thru_hole': 'npth'}[kind],
                        x=x, y=y, rot=rot, w=w, h=h, shape=shape, drill=drill, layers=layers,
                        rratio=num(rr[1]) if rr else (0.25 if shape == 'roundrect' else 0.0)))
    return out


def lines(fp, layer_names):
    """fp_line / fp_rect / fp_circle on the given KiCad layers as EAGLE-style segments."""
    out = []
    for key in ('fp_line', 'fp_rect'):
        for l in find(fp, key):
            lay = one(l, 'layer')[1]
            if lay not in layer_names:
                continue
            s, e = one(l, 'start'), one(l, 'end')
            st = one(l, 'stroke')
            w = num(one(st, 'width')[1]) if st and one(st, 'width') else (num(one(l, 'width')[1]) if one(l, 'width') else 0.12)
            x1, y1, x2, y2 = num(s[1]), -num(s[2]), num(e[1]), -num(e[2])
            if key == 'fp_line':
                out.append((lay, x1, y1, x2, y2, w))
            else:
                for a, b, c, d in ((x1, y1, x2, y1), (x2, y1, x2, y2), (x2, y2, x1, y2), (x1, y2, x1, y1)):
                    out.append((lay, a, b, c, d, w))
    for c in find(fp, 'fp_circle'):
        lay = one(c, 'layer')[1]
        if lay not in layer_names:
            continue
        ce, en = one(c, 'center'), one(c, 'end')
        cx, cy = num(ce[1]), -num(ce[2])
        r = ((num(en[1]) - num(ce[1])) ** 2 + (num(en[2]) - num(ce[2])) ** 2) ** 0.5
        out.append((lay, 'circle', cx, cy, r, 0.12))
    return out


def bbox(fp, layer_names=('F.CrtYd', 'B.CrtYd')):
    xs, ys = [], []
    for l in lines(fp, layer_names):
        if l[1] == 'circle':
            continue
        xs += [l[1], l[3]]
        ys += [l[2], l[4]]
    if not xs:
        for p in pads(fp):
            xs += [p['x'] - p['w'] / 2, p['x'] + p['w'] / 2]
            ys += [p['y'] - p['h'] / 2, p['y'] + p['h'] / 2]
    return min(xs), min(ys), max(xs), max(ys)
