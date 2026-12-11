"""Small EAGLE 9 XML writer for one library, one schematic sheet and one 4-layer board.

Fusion Electronics stores designs in this format, so the files open in Fusion
(Electron.importSchAndBrd) as a linked schematic + PCB.
Units are millimetres everywhere.
"""
from xml.sax.saxutils import escape, quoteattr

LAYERS = [
    (1, 'Top', 4, 1), (2, 'Route2', 1, 3), (15, 'Route15', 4, 6), (16, 'Bottom', 1, 1),
    (17, 'Pads', 2, 1), (18, 'Vias', 14, 1), (19, 'Unrouted', 6, 1), (20, 'Dimension', 24, 1),
    (21, 'tPlace', 7, 1), (22, 'bPlace', 7, 1), (23, 'tOrigins', 15, 1), (24, 'bOrigins', 15, 1),
    (25, 'tNames', 7, 1), (26, 'bNames', 7, 1), (27, 'tValues', 7, 1), (28, 'bValues', 7, 1),
    (29, 'tStop', 2, 3), (30, 'bStop', 5, 6), (31, 'tCream', 7, 4), (32, 'bCream', 7, 5),
    (33, 'tFinish', 6, 3), (34, 'bFinish', 6, 6), (35, 'tGlue', 7, 4), (36, 'bGlue', 7, 5),
    (37, 'tTest', 7, 1), (38, 'bTest', 7, 1), (39, 'tKeepout', 4, 11), (40, 'bKeepout', 1, 11),
    (41, 'tRestrict', 4, 10), (42, 'bRestrict', 1, 10), (43, 'vRestrict', 2, 10), (44, 'Drills', 7, 1),
    (45, 'Holes', 7, 1), (46, 'Milling', 3, 1), (47, 'Measures', 7, 1), (48, 'Document', 7, 1),
    (49, 'Reference', 7, 1), (51, 'tDocu', 7, 1), (52, 'bDocu', 7, 1),
    (91, 'Nets', 2, 1), (92, 'Busses', 1, 1), (93, 'Pins', 2, 1), (94, 'Symbols', 4, 1),
    (95, 'Names', 7, 1), (96, 'Values', 7, 1), (97, 'Info', 7, 1), (98, 'Guide', 6, 1),
]
ROUTE_LAYERS = (1, 2, 15, 16)


def f(v):
    s = ('%.4f' % v).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def a(**kw):
    return ' '.join('%s=%s' % (k.rstrip('_').replace('__', '-'), quoteattr(str(v))) for k, v in kw.items() if v is not None)


def layers_xml(board):
    out = ['<layers>']
    for n, name, col, fill in LAYERS:
        vis = 'yes'
        if board and n >= 91:
            vis = 'no'
        if not board and n < 91 and n not in (94, 95, 96):
            vis = 'no'
        act = 'no' if (board and n >= 91) else 'yes'
        out.append('<layer %s/>' % a(number=n, name=name, color=col, fill=fill, visible=vis, active=act))
    out.append('</layers>')
    return '\n'.join(out)


def header(board):
    return ('<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE eagle SYSTEM "eagle.dtd">\n<eagle version="9.6.2">\n<drawing>\n'
            '<settings>\n<setting alwaysvectorfont="no"/>\n<setting verticaltext="up"/>\n</settings>\n'
            '<grid distance="%s" unitdist="mm" unit="mm" style="lines" multiple="1" display="no" altdistance="0.05" altunitdist="mm" altunit="mm"/>\n'
            % ('0.05' if board else '2.54') + layers_xml(board) + '\n')


FOOTER = '</drawing>\n</eagle>\n'


def rot_attr(deg, mirror=False):
    deg = int(round(deg)) % 360
    if deg == 0 and not mirror:
        return None
    return ('M' if mirror else '') + 'R%d' % deg


# ---------------------------------------------------------------- library pieces
class Package:
    def __init__(self, name, description=''):
        self.name, self.description = name, description
        self.items = []          # xml strings
        self.pads = []           # names (for connects)
        self.geo = []            # the same objects as tuples, for previews and routing

    def smd(self, name, x, y, w, h, rot=0, roundness=0, cream=True, stop=True, layer=1):
        self.pads.append(name)
        self.geo.append(('smd', name, x, y, w, h, rot))
        self.items.append('<smd %s/>' % a(name=name, x=f(x), y=f(y), dx=f(w), dy=f(h), layer=layer,
                                           roundness=int(roundness) if roundness else None,
                                           rot=rot_attr(rot),
                                           cream=None if cream else 'no', stop=None if stop else 'no'))

    def pad(self, name, x, y, drill, diameter, shape='round', rot=0):
        self.pads.append(name)
        self.geo.append(('pad', name, x, y, drill, diameter, shape, rot))
        self.items.append('<pad %s/>' % a(name=name, x=f(x), y=f(y), drill=f(drill), diameter=f(diameter), shape=shape, rot=rot_attr(rot)))

    def hole(self, x, y, drill):
        self.geo.append(('hole', x, y, drill))
        self.items.append('<hole %s/>' % a(x=f(x), y=f(y), drill=f(drill)))

    def wire(self, x1, y1, x2, y2, layer, width=0.12, curve=None):
        self.geo.append(('wire', x1, y1, x2, y2, layer, width))
        self.items.append('<wire %s/>' % a(x1=f(x1), y1=f(y1), x2=f(x2), y2=f(y2), width=f(width), layer=layer, curve=curve))

    def rect(self, x1, y1, x2, y2, layer):
        self.geo.append(('rect', min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2), layer))
        self.items.append('<rectangle %s/>' % a(x1=f(min(x1, x2)), y1=f(min(y1, y2)), x2=f(max(x1, x2)), y2=f(max(y1, y2)), layer=layer))

    def box(self, x1, y1, x2, y2, layer, width=0.12):
        for p in ((x1, y1, x2, y1), (x2, y1, x2, y2), (x2, y2, x1, y2), (x1, y2, x1, y1)):
            self.wire(*p, layer=layer, width=width)

    def circle(self, x, y, r, layer, width=0.12):
        self.items.append('<circle %s/>' % a(x=f(x), y=f(y), radius=f(r), width=f(width), layer=layer))

    def text(self, s, x, y, layer, size=0.6, align=None):
        self.items.append('<text %s>%s</text>' % (a(x=f(x), y=f(y), size=f(size), layer=layer, align=align), escape(s)))

    def poly(self, pts, layer, width=0.0):
        v = ''.join('<vertex %s/>' % a(x=f(x), y=f(y)) for x, y in pts)
        self.items.append('<polygon %s>%s</polygon>' % (a(width=f(width), layer=layer), v))

    def xml(self):
        d = '<description>%s</description>' % escape(self.description) if self.description else ''
        return '<package %s>\n%s%s\n</package>' % (a(name=self.name), d, '\n'.join(self.items))


class Symbol:
    """Rectangular symbol. pins: list of (name, side 'L'|'R'|'T'|'B', direction)."""

    def __init__(self, name, pins, width=None, title=None):
        self.name = name
        self.pin_pos = {}
        left = [p for p in pins if p[1] == 'L']
        right = [p for p in pins if p[1] == 'R']
        top = [p for p in pins if p[1] == 'T']
        bot = [p for p in pins if p[1] == 'B']
        rows = max(len(left), len(right), 1)
        longest = max([len(p[0]) for p in pins] + [2])
        w = width or max(10.16, 2.54 * round((longest * 1.6 + 3) / 2.54) * 2)
        if top or bot:
            w = max(w, 2.54 * (max(len(top), len(bot)) + 1))
        w = 2.54 * round(w / 2.54)
        h = 2.54 * (rows + 1)
        self.w, self.h = w, h
        items = []
        x0, x1, y1 = -w / 2, w / 2, h / 2
        y0 = -h / 2
        for p in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
            items.append('<wire %s/>' % a(x1=f(p[0]), y1=f(p[1]), x2=f(p[2]), y2=f(p[3]), width='0.254', layer=94))
        items.append('<text %s>&gt;NAME</text>' % a(x=f(x0), y=f(y1 + 1.27 + (5.08 if top else 0)), size='1.778', layer=95))
        items.append('<text %s>&gt;VALUE</text>' % a(x=f(x0), y=f(y0 - 3.0 - (5.08 if bot else 0)), size='1.778', layer=96))
        if title:
            items.append('<text %s>%s</text>' % (a(x='0', y='0', size='1.27', layer=97, align='center'), escape(title)))
        for i, (nm, side, dr) in enumerate(left):
            y = y1 - 2.54 * (i + 1)
            px = x0 - 5.08
            items.append('<pin %s/>' % a(name=nm, x=f(px), y=f(y), length='middle', direction=dr))
            self.pin_pos[nm] = (px, y, 'L')
        for i, (nm, side, dr) in enumerate(right):
            y = y1 - 2.54 * (i + 1)
            px = x1 + 5.08
            items.append('<pin %s/>' % a(name=nm, x=f(px), y=f(y), length='middle', direction=dr, rot='R180'))
            self.pin_pos[nm] = (px, y, 'R')
        for i, (nm, side, dr) in enumerate(top):
            x = x0 + 2.54 * (i + 1)
            py = y1 + 5.08
            items.append('<pin %s/>' % a(name=nm, x=f(x), y=f(py), length='middle', direction=dr, rot='R270'))
            self.pin_pos[nm] = (x, py, 'T')
        for i, (nm, side, dr) in enumerate(bot):
            x = x0 + 2.54 * (i + 1)
            py = y0 - 5.08
            items.append('<pin %s/>' % a(name=nm, x=f(x), y=f(py), length='middle', direction=dr, rot='R90'))
            self.pin_pos[nm] = (x, py, 'B')
        self.items = items

    def xml(self):
        return '<symbol %s>\n%s\n</symbol>' % (a(name=self.name), '\n'.join(self.items))


class Deviceset:
    def __init__(self, name, prefix, symbol, package, connects, attrs=None, description='', value_on=True):
        """connects: {pin_name: [pad names]}"""
        self.name, self.prefix, self.symbol, self.package = name, prefix, symbol, package
        self.connects, self.attrs, self.description, self.value_on = connects, attrs or {}, description, value_on
        missing = set(symbol.pin_pos) - set(connects)
        if missing:
            raise ValueError('%s: pins without pads %s' % (name, sorted(missing)))
        used = [p for v in connects.values() for p in v]
        bad = set(used) - set(package.pads)
        if bad:
            raise ValueError('%s: unknown pads %s' % (name, sorted(bad)))

    def xml(self):
        con = '\n'.join('<connect %s/>' % a(gate='G$1', pin=pin, pad=' '.join(pads), route='any' if len(pads) > 1 else None)
                        for pin, pads in self.connects.items())
        at = ''.join('<attribute %s/>' % a(name=k, value=v) for k, v in self.attrs.items())
        d = '<description>%s</description>' % escape(self.description) if self.description else ''
        return ('<deviceset %s>\n%s<gates>\n<gate name="G$1" %s x="0" y="0"/>\n</gates>\n<devices>\n<device name="" %s>\n'
                '<connects>\n%s\n</connects>\n<technologies>\n<technology name="">%s</technology>\n</technologies>\n</device>\n</devices>\n</deviceset>'
                % (a(name=self.name, prefix=self.prefix, uservalue='yes' if self.value_on else None), d, a(symbol=self.symbol.name),
                   a(package=self.package.name), con, at))


class Library:
    def __init__(self, name):
        self.name = name
        self.packages, self.symbols, self.devicesets = {}, {}, {}

    def add(self, ds):
        self.packages[ds.package.name] = ds.package
        self.symbols[ds.symbol.name] = ds.symbol
        self.devicesets[ds.name] = ds
        return ds

    def xml(self, board=False):
        p = '<packages>\n%s\n</packages>' % '\n'.join(x.xml() for x in self.packages.values())
        if board:
            return '<library %s>\n%s\n</library>' % (a(name=self.name), p)
        s = '<symbols>\n%s\n</symbols>' % '\n'.join(x.xml() for x in self.symbols.values())
        d = '<devicesets>\n%s\n</devicesets>' % '\n'.join(x.xml() for x in self.devicesets.values())
        return '<library %s>\n%s\n%s\n%s\n</library>' % (a(name=self.name), p, s, d)


# ---------------------------------------------------------------- design
class Part:
    def __init__(self, name, ds, value, sch_xy, brd=None):
        """brd: (x, y, rot_deg, 'top'|'bottom')"""
        self.name, self.ds, self.value, self.sch_xy, self.brd = name, ds, value, sch_xy, brd
        self.pins = {}            # pin -> net


class Design:
    def __init__(self, lib):
        self.lib = lib
        self.parts = {}
        self.nets = {}            # net -> [(part, pin)]
        self.notes = []           # (text, x, y, size)
        self.frames = []          # (x1, y1, x2, y2, title)

    def part(self, name, ds, value, sch_xy, brd=None, **pins):
        p = Part(name, ds, value, sch_xy, brd)
        self.parts[name] = p
        for pin, net in pins.items():
            self.connect(name, pin, net)
        return p

    def connect(self, part, pin, net):
        p = self.parts[part]
        if pin not in p.ds.symbol.pin_pos:
            raise ValueError('%s has no pin %s' % (part, pin))
        if net is None:
            return
        p.pins[pin] = net
        self.nets.setdefault(net, []).append((part, pin))

    def check(self):
        problems = []
        for p in self.parts.values():
            for pin in p.ds.symbol.pin_pos:
                if pin not in p.pins and not pin.startswith('NC'):
                    problems.append('unconnected %s.%s' % (p.name, pin))
        for n, refs in self.nets.items():
            if len(refs) < 2:
                problems.append('single-pin net %s (%s)' % (n, refs))
        return problems

    # ------------------------------------------------------------ schematic
    def sch_xml(self):
        out = [header(False), '<schematic xreflabel="%F%N/%S.%C%R" xrefpart="/%S.%C%R">', '<libraries>', self.lib.xml(), '</libraries>',
               '<attributes>\n</attributes>', '<variantdefs>\n</variantdefs>', '<classes>\n<class number="0" name="default" width="0" drill="0">\n</class>\n'
               '<class number="1" name="power" width="0" drill="0">\n</class>\n</classes>', '<parts>']
        for p in self.parts.values():
            out.append('<part %s/>' % a(name=p.name, library=self.lib.name, deviceset=p.ds.name, device='', value=p.value))
        out.append('</parts>')
        out.append('<sheets>\n<sheet>\n<plain>')
        for t, x, y, size in self.notes:
            out.append('<text %s>%s</text>' % (a(x=f(x), y=f(y), size=f(size), layer=97), escape(t)))
        for p in self.parts.values():          # part name and value as plain text (Fusion's image export omits >NAME)
            sym = p.ds.symbol
            label = p.name + ('  ' + p.value if p.value and p.value != p.name else '')
            out.append('<text %s>%s</text>' % (a(x=f(p.sch_xy[0] - sym.w / 2), y=f(p.sch_xy[1] + sym.h / 2 + 0.8), size='1.778', layer=97), escape(label)))
        for x1, y1, x2, y2, title in self.frames:
            for q in ((x1, y1, x2, y1), (x2, y1, x2, y2), (x2, y2, x1, y2), (x1, y2, x1, y1)):
                out.append('<wire %s/>' % a(x1=f(q[0]), y1=f(q[1]), x2=f(q[2]), y2=f(q[3]), width='0.1524', layer=98, style='shortdash'))
            out.append('<text %s>%s</text>' % (a(x=f(x1 + 1.27), y=f(y2 - 3.81), size='2.54', layer=97), escape(title)))
        out.append('</plain>\n<instances>')
        for p in self.parts.values():
            out.append('<instance %s/>' % a(part=p.name, gate='G$1', x=f(p.sch_xy[0]), y=f(p.sch_xy[1])))
        out.append('</instances>\n<busses>\n</busses>\n<nets>')
        for net, refs in self.nets.items():
            cls = '1' if net in POWER_NETS else '0'
            out.append('<net %s>' % a(name=net, class_=cls))
            for part, pin in refs:
                p = self.parts[part]
                px, py, side = p.ds.symbol.pin_pos[pin]
                x, y = p.sch_xy[0] + px, p.sch_xy[1] + py
                dx, dy = {'L': (-2.54, 0), 'R': (2.54, 0), 'T': (0, 2.54), 'B': (0, -2.54)}[side]
                lx, ly = x + dx, y + dy
                lrot = {'L': 'R180', 'R': None, 'T': 'R90', 'B': 'R270'}[side]
                out.append('<segment>\n<pinref %s/>\n<wire %s/>\n<label %s/>\n</segment>' % (
                    a(part=part, gate='G$1', pin=pin),
                    a(x1=f(x), y1=f(y), x2=f(lx), y2=f(ly), width='0.1524', layer=91),
                    a(x=f(lx), y=f(ly), size='1.27', layer=95, rot=lrot)))
            out.append('</net>')
        out.append('</nets>\n</sheet>\n</sheets>\n</schematic>')
        out.append(FOOTER)
        return '\n'.join(out)

    # ------------------------------------------------------------ board
    def brd_xml(self, outline, plain_extra='', designrules='', autorouter='', signals_extra=None):
        """outline: vertices of the board contour (closed), or a list of such contours (panel frame + cut-outs)."""
        out = [header(True), '<board>', '<plain>']
        contours = [outline] if isinstance(outline[0][0], (int, float)) else outline
        for c in contours:
            n = len(c)
            for i in range(n):
                x1, y1 = c[i]
                x2, y2 = c[(i + 1) % n]
                out.append('<wire %s/>' % a(x1=f(x1), y1=f(y1), x2=f(x2), y2=f(y2), width='0', layer=20))
        out.append(plain_extra)
        out.append('</plain>')
        out.append('<libraries>\n%s\n</libraries>' % self.lib.xml(board=True))
        out.append('<attributes>\n</attributes>\n<variantdefs>\n</variantdefs>\n<classes>\n<class number="0" name="default" width="0" drill="0">\n</class>\n'
                   '<class number="1" name="power" width="0" drill="0">\n</class>\n</classes>')
        out.append(designrules)
        out.append(autorouter)
        out.append('<elements>')
        for p in self.parts.values():
            x, y, r, side = p.brd
            attrs = ''.join('<attribute %s/>' % a(name=k, value=v, x=f(x), y=f(y), size='0.6', layer=27 if side == 'top' else 28, display='off')
                            for k, v in p.ds.attrs.items())
            out.append('<element %s>%s</element>' % (a(name=p.name, library=self.lib.name, package=p.ds.package.name, value=p.value,
                                                        x=f(x), y=f(y), rot=rot_attr(r, side == 'bottom') if (r or side == 'bottom') else None), attrs))
        out.append('</elements>\n<signals>')
        extra = signals_extra or {}
        for net, refs in self.nets.items():
            cls = '1' if net in POWER_NETS else '0'
            out.append('<signal %s>' % a(name=net, class_=cls))
            for part, pin in refs:
                for pad in self.parts[part].ds.connects[pin]:
                    out.append('<contactref %s/>' % a(element=part, pad=pad, route='any' if len(self.parts[part].ds.connects[pin]) > 1 else None))
            out.append(extra.get(net, ''))
            out.append('</signal>')
        out.append('</signals>\n</board>')
        out.append(FOOTER)
        return '\n'.join(out)


POWER_NETS = {'GND', 'VBUS', '+5V', '+3V3', 'VBUS_IN'}
