"""Generate the EAGLE schematic + board for Fusion, and a placement preview.

usage: KICAD_FP_DIR=<folder with .kicad_mod files> python3 build.py <out_dir>
"""
import os
import sys

from boardsel import board
import geom
import render

OUT = sys.argv[1] if len(sys.argv) > 1 else '../eagle'


def overlaps(d):
    """Courtyard overlaps between parts on the same side (PTH pads count on both sides)."""
    boxes = []
    for p in d.parts.values():
        if p.name in getattr(board, 'OVERLAP_SKIP', ()):
            continue
        sides = (p.brd[3],)
        if any(g[0] == 'pad' for g in p.ds.package.geo):
            sides = ('top', 'bottom')
        boxes.append((p.name, sides, geom.courtyard(p)))
    out = []
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            if not set(a[1]) & set(b[1]):
                continue
            (ax0, ay0, ax1, ay1), (bx0, by0, bx1, by1) = a[2], b[2]
            if ax0 < bx1 and bx0 < ax1 and ay0 < by1 and by0 < ay1:
                out.append((a[0], b[0], round(min(ax1, bx1) - max(ax0, bx0), 2), round(min(ay1, by1) - max(ay0, by0), 2)))
    return out


def outside(d):
    """Parts whose courtyard leaves the board outline or enters the antenna keep-out.
    board.EDGE_PARTS may overhang the edge (the USB-C front, the module's antenna end)."""
    import drc
    out = []
    ax0, ay0, ax1, ay1 = board.ANTENNA or (0, 99, 0, 99)
    for p in d.parts.values():
        if p.name in board.EDGE_PARTS:
            continue
        x0, y0, x1, y1 = geom.courtyard(p)
        if not all(drc.inside(c, board.OUTLINE) for c in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))):
            out.append((p.name, 'board edge', (round(x0, 2), round(y0, 2), round(x1, 2), round(y1, 2))))
        if x0 < ax1 and ax0 < x1 and y1 > ay0:
            out.append((p.name, 'antenna keep-out', round(y1, 2)))
    return out


if __name__ == '__main__':
    d = board.build()
    probs = [p for p in d.check() if not any(p == 'unconnected %s.%s' % a for a in board.ALLOWED_OPEN)]
    probs = [p for p in probs if not (p.startswith('unconnected U1.') or p.startswith('unconnected J1.NC'))]
    print('netlist problems:', probs or 'none')
    print('overlaps:', overlaps(d) or 'none')
    print('outside:', outside(d) or 'none')
    os.makedirs(OUT, exist_ok=True)
    render.render(d, board.OUTLINE, os.path.join(OUT, 'placement_preview.png'),
                  keepouts=board.DRAW_KEEPOUTS, title='placement preview (generator), mm grid not shown')
    print('nets:', len(d.nets), 'parts:', len(d.parts))


# ---------------------------------------------------------------- EAGLE output
DRC = {
    # JLCPCB 4-layer, 1.0 mm, outer 1 oz / inner 0.5 oz (JLC04101H-3313 class). Values kept above JLC minimums.
    'layerSetup': '(1+2*15+16)',
    'mtCopper': ' '.join(['0.035mm', '0.0175mm'] + ['0.0175mm'] * 12 + ['0.0175mm', '0.035mm']),
    'mtIsolate': ' '.join(['0.21mm', '0.5mm'] + ['0.2mm'] * 12 + ['0.21mm']),
    'mdWireWire': '0.12mm', 'mdWirePad': '0.12mm', 'mdWireVia': '0.12mm', 'mdPadPad': '0.12mm', 'mdPadVia': '0.12mm',
    'mdViaVia': '0.15mm', 'mdSmdPad': '0.12mm', 'mdSmdVia': '0.12mm', 'mdSmdSmd': '0.1mm', 'mdViaViaSameLayer': '0.15mm',
    'mnLayersViaInSmd': '2', 'mdCopperDimension': '0.15mm', 'mdDrill': '0.25mm', 'mdSmdStop': '0mm',
    'msWidth': '0.12mm', 'msDrill': '0.3mm', 'msMicroVia': '9.99mm', 'msBlindViaRatio': '0.5',
    'rvPadTop': '0.25', 'rvPadInner': '0.25', 'rvPadBottom': '0.25', 'rvViaOuter': '0.25', 'rvViaInner': '0.25',
    'rvMicroViaOuter': '0.25', 'rvMicroViaInner': '0.25',
    'rlMinPadTop': '0.15mm', 'rlMaxPadTop': '0.5mm', 'rlMinPadInner': '0.15mm', 'rlMaxPadInner': '0.5mm',
    'rlMinPadBottom': '0.15mm', 'rlMaxPadBottom': '0.5mm', 'rlMinViaOuter': '0.1mm', 'rlMaxViaOuter': '0.5mm',
    'rlMinViaInner': '0.1mm', 'rlMaxViaInner': '0.5mm', 'rlMinMicroViaOuter': '0.1mm', 'rlMaxMicroViaOuter': '0.5mm',
    'rlMinMicroViaInner': '0.1mm', 'rlMaxMicroViaInner': '0.5mm',
    'psTop': '-1', 'psBottom': '-1', 'psFirst': '-1', 'psElongationLong': '100', 'psElongationOffset': '100',
    'mvStopFrame': '1', 'mvCreamFrame': '0', 'mlMinStopFrame': '0.05mm', 'mlMaxStopFrame': '0.05mm',
    'mlMinCreamFrame': '0mm', 'mlMaxCreamFrame': '0mm', 'mlViaStopLimit': '0.35mm',   # vias up to 0.35 mm drill are tented
    'srRoundness': '0', 'srMinRoundness': '0mm', 'srMaxRoundness': '0mm',
    'slThermalIsolate': '0.2mm', 'slThermalsForVias': '0', 'dpMaxLengthDifference': '10mm', 'dpGapFactor': '2.5',
    'checkGrid': '0', 'checkAngle': '0', 'checkFont': '1', 'checkRestrict': '1', 'useDiameter': '13', 'maxErrors': '200',
}


def designrules_xml():
    return ('<designrules name="JLCPCB 4-layer (MONBAN)">\n<description language="en">JLCPCB 4-layer, 0.12/0.12 mm, via 0.3/0.5 mm</description>\n'
            + '\n'.join('<param name="%s" value="%s"/>' % kv for kv in DRC.items()) + '\n</designrules>')


def autorouter_xml(grid='0.05mm'):
    pref = {1: '-', 2: '0', 15: '|', 16: '-'}
    p = ['<param name="RoutingGrid" value="%s"/>' % grid, '<param name="AutoGrid" value="0"/>', '<param name="Efforts" value="2"/>',
         '<param name="TopRouterVariant" value="1"/>', '<param name="tpViaShape" value="round"/>']
    p += ['<param name="PrefDir.%d" value="%s"/>' % (i, pref.get(i, '0')) for i in range(1, 17)]
    p += ['<param name="%s" value="%s"/>' % kv for kv in (
        ('cfVia', 4), ('cfNonPref', 5), ('cfChangeDir', 2), ('cfOrthStep', 2), ('cfDiagStep', 3), ('cfExtdStep', 0),
        ('cfBonusStep', 1), ('cfMalusStep', 1), ('cfPadImpact', 4), ('cfSmdImpact', 4), ('cfBusImpact', 0), ('cfHugging', 3),
        ('cfAvoid', 4), ('cfPolygon', 10))]
    p += ['<param name="cfBase.%d" value="%d"/>' % (i, 0 if i in (1, 16) else 1) for i in range(1, 17)]
    p += ['<param name="%s" value="%s"/>' % kv for kv in (('mnVias', 20), ('mnSegments', 9999), ('mnExtdSteps', 9999),
                                                           ('mnRipupLevel', 10), ('mnRipupSteps', 100), ('mnRipupTotal', 100))]
    return ('<autorouter>\n<pass name="Default">\n' + '\n'.join(p) + '\n</pass>\n'
            '<pass name="Follow-me" refer="Default" active="yes">\n</pass>\n'
            '<pass name="Busses" refer="Default" active="yes">\n<param name="cfNonPref" value="4"/>\n<param name="cfBusImpact" value="4"/>\n'
            '<param name="cfHugging" value="0"/>\n<param name="mnVias" value="0"/>\n</pass>\n'
            '<pass name="Route" refer="Default" active="yes">\n</pass>\n'
            '<pass name="Optimize1" refer="Default" active="yes">\n<param name="cfVia" value="99"/>\n<param name="cfExtdStep" value="10"/>\n'
            '<param name="cfHugging" value="1"/>\n<param name="mnExtdSteps" value="1"/>\n<param name="mnRipupLevel" value="0"/>\n</pass>\n'
            '<pass name="Optimize2" refer="Optimize1" active="yes">\n<param name="cfNonPref" value="0"/>\n<param name="cfChangeDir" value="6"/>\n'
            '<param name="cfExtdStep" value="0"/>\n<param name="cfBonusStep" value="2"/>\n<param name="cfMalusStep" value="2"/>\n'
            '<param name="cfPadImpact" value="2"/>\n<param name="cfSmdImpact" value="2"/>\n<param name="cfHugging" value="0"/>\n</pass>\n'
            '</autorouter>')


def write_eagle(d, out, signals_extra=None, plain_extra=''):
    sch = d.sch_xml()
    brd = d.brd_xml(board.OUTLINE, plain_extra=plain_extra, designrules=designrules_xml(), autorouter=autorouter_xml(),
                    signals_extra=signals_extra)
    open(os.path.join(out, board.FILE_STEM + '.sch'), 'w', encoding='utf-8').write(sch)
    open(os.path.join(out, board.FILE_STEM + '.brd'), 'w', encoding='utf-8').write(brd)
    return sch, brd


if __name__ == '__main__':
    import copper
    vias = copper.stitching(d) if board.NAME == 'oyadori' else []
    print('GND stitching vias:', len(vias))
    render.render(d, board.OUTLINE, os.path.join(OUT, 'placement_preview.png'), keepouts=board.DRAW_KEEPOUTS,
                  vias=[(x, y, copper.VIA_DIA) for x, y in vias], title='placement + GND vias (generator)')
    write_eagle(d, OUT, signals_extra=copper.signals_extra(d, vias))
    print('wrote', OUT)
