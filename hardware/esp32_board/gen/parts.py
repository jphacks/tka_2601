"""Parts of the oyadori board: packages (from KiCad / Espressif footprints or datasheets),
symbols and devicesets with LCSC numbers for the JLCPCB BOM."""
import math
import os

from convert import from_kicad
from eagle import Deviceset, Library, Package, Symbol

FP = os.environ.get('KICAD_FP_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'footprints'))
LIB = Library('monban_oyadori')


def fp(name):
    return os.path.join(FP, name + '.kicad_mod')


def attrs(mpn, lcsc, mfr, desc=''):
    a = {'MPN': mpn, 'LCSC': lcsc, 'MANUFACTURER': mfr}
    if desc:
        a['DESCRIPTION'] = desc
    return a


P = 'pas'

# ---------------------------------------------------------------- ESP32-S3-MINI-1-N4R2
def esp32():
    pk = from_kicad(fp('ESP32-S3-MINI-1'), 'ESP32-S3-MINI-1', 'Espressif ESP32-S3-MINI-1 land pattern (Espressif KiCad library).',
                    custom={'61': (1.2, 1.2)})
    # antenna area: no copper, no vias on any layer (Espressif keep-out zone)
    for layer in (41, 42, 43):
        pk.rect(-7.7, 7.7, 7.7, 12.8, layer)
    pk.text('ANT', -1.5, 10.0, 51, 1.0)
    io = {4: 'IO0', 5: 'IO1', 6: 'IO2', 7: 'IO3', 8: 'IO4', 9: 'IO5', 10: 'IO6', 11: 'IO7', 12: 'IO8', 13: 'IO9', 14: 'IO10',
          15: 'IO11', 16: 'IO12', 17: 'IO13', 18: 'IO14', 19: 'IO15', 20: 'IO16', 21: 'IO17', 22: 'IO18', 23: 'IO19/USB_D-',
          24: 'IO20/USB_D+', 25: 'IO21', 26: 'IO26/PSRAM', 27: 'IO47', 28: 'IO33', 29: 'IO34', 30: 'IO48', 31: 'IO35', 32: 'IO36',
          33: 'IO37', 34: 'IO38', 35: 'IO39', 36: 'IO40', 37: 'IO41', 38: 'IO42', 39: 'TXD0/IO43', 40: 'RXD0/IO44', 41: 'IO45',
          44: 'IO46', 45: 'EN', 3: '3V3'}
    gnd = ['1', '2', '42', '43'] + [str(n) for n in range(46, 61)] + ['61'] + ['61@%d' % i for i in range(2, 10)] + ['62', '63', '64', '65']
    left = ['3V3', 'EN', 'IO0', 'IO1', 'IO2', 'IO3', 'IO4', 'IO5', 'IO6', 'IO7', 'IO8', 'IO9', 'IO10', 'IO11', 'IO12', 'IO13',
            'IO14', 'IO15', 'IO16', 'IO17', 'IO18', 'GND']
    right = ['IO19/USB_D-', 'IO20/USB_D+', 'IO21', 'IO26/PSRAM', 'IO33', 'IO34', 'IO35', 'IO36', 'IO37', 'IO38', 'IO39', 'IO40',
             'IO41', 'IO42', 'TXD0/IO43', 'RXD0/IO44', 'IO45', 'IO46', 'IO47', 'IO48']
    sym = Symbol('ESP32-S3-MINI-1', [(n, 'L', P) for n in left] + [(n, 'R', P) for n in right], width=25.4, title='ESP32-S3-MINI-1')
    con = {v: [str(k)] for k, v in io.items()}
    con['GND'] = gnd
    return LIB.add(Deviceset('ESP32-S3-MINI-1-N4R2', 'U', sym, pk, con,
                             attrs('ESP32-S3-MINI-1-N4R2', 'C3013941', 'Espressif', 'Wi-Fi module, 4 MB flash, 2 MB PSRAM'), value_on=False))


# ---------------------------------------------------------------- USB-C (all SMD, two NPTH pegs)
def usbc():
    pk = from_kicad(fp('USB_C_Receptacle_GCT_USB4110'), 'USB-C_GCT_USB4110', 'GCT USB4110 USB 2.0 Type-C receptacle, SMT top mount.')
    sym = Symbol('USB-C', [('VBUS', 'L', P), ('CC1', 'L', P), ('CC2', 'L', P), ('D+', 'L', P), ('D-', 'L', P),
                           ('GND', 'R', P), ('SHIELD', 'R', P), ('NC_SBU1', 'R', P), ('NC_SBU2', 'R', P)], title='USB-C')
    con = {'VBUS': ['A4', 'A9', 'B4', 'B9'], 'GND': ['A1', 'A12', 'B1', 'B12'], 'CC1': ['A5'], 'CC2': ['B5'],
           'D+': ['A6', 'B6'], 'D-': ['A7', 'B7'], 'NC_SBU1': ['A8'], 'NC_SBU2': ['B8'], 'SHIELD': ['SH', 'SH@2', 'SH@3', 'SH@4']}
    return LIB.add(Deviceset('USB4110-GF-A', 'J', sym, pk, con, attrs('USB4110-GF-A', 'C5143397', 'GCT'), value_on=False))


# ---------------------------------------------------------------- LDO AP2112K-3.3 (SOT-23-5)
def ldo():
    pk = from_kicad(fp('SOT-23-5'), 'SOT-23-5')
    sym = Symbol('LDO', [('VIN', 'L', P), ('EN', 'L', P), ('GND', 'L', P), ('VOUT', 'R', P), ('NC', 'R', P)], title='LDO')
    con = {'VIN': ['1'], 'GND': ['2'], 'EN': ['3'], 'NC': ['4'], 'VOUT': ['5']}
    return LIB.add(Deviceset('AP2112K-3.3', 'U', sym, pk, con, attrs('AP2112K-3.3TRG1', 'C51118', 'Diodes Inc.', '3.3 V 600 mA LDO')))


# ---------------------------------------------------------------- I2S amp MAX98357A (TQFN-16 3x3)
def amp():
    pk = from_kicad(fp('TQFN-16-1EP_3x3mm_P0.5mm_EP1.23x1.23mm'), 'TQFN-16_3X3_EP1.23')
    sym = Symbol('MAX98357A', [('DIN', 'L', P), ('BCLK', 'L', P), ('LRCLK', 'L', P), ('SD_MODE', 'L', P), ('GAIN_SLOT', 'L', P),
                               ('VDD', 'R', P), ('OUTP', 'R', P), ('OUTN', 'R', P), ('GND', 'R', P)], title='I2S AMP')
    con = {'DIN': ['1'], 'GAIN_SLOT': ['2'], 'GND': ['3', '11', '15', '17'], 'SD_MODE': ['4'], 'VDD': ['7', '8'],
           'OUTP': ['9'], 'OUTN': ['10'], 'LRCLK': ['14'], 'BCLK': ['16']}
    return LIB.add(Deviceset('MAX98357AETE+T', 'U', sym, pk, con, attrs('MAX98357AETE+T', 'C910544', 'Analog Devices / Maxim',
                                                                         'I2S class-D mono amplifier')))


# ---------------------------------------------------------------- PDM mic MSM261DCB002 (LGA-5 1.85 x 2.75, bottom port)
def mic():
    """Land pattern from the MEMSensing datasheet (V1.1, p.10), seen from the component side:
    pins 1 (VDD) and 2 (CLK) on the right, 5 (DATA) and 4 (L/R) on the left, GND ring around the
    sound port near the bottom. The port is a 0.5 mm unplated hole inside the ring; the ring is
    built from 12 overlapping pads (EAGLE has no ring pad)."""
    pk = Package('MSM261DCB002', 'MEMSensing MSM261DCB002 PDM MEMS microphone, bottom port. Land pattern per datasheet V1.1.')
    for name, x, y in (('1', 0.525, 1.075), ('2', 0.525, 0.425), ('4', -0.525, 0.425), ('5', -0.525, 1.075)):
        pk.smd(name, x, y, 0.55, 0.35)
    cy, r = -0.6, 0.525
    for i in range(12):
        t = 2 * math.pi * i / 12
        name = '3' if i == 0 else '3@%d' % (i + 1)
        pk.smd(name, r * math.cos(t), cy + r * math.sin(t), 0.2, 0.3, rot=math.degrees(t))
    pk.hole(0, cy, 0.5)                             # sound port: unplated, no copper, so solder cannot wick into it
    pk.box(-0.925, -1.375, 0.925, 1.375, 51, 0.08)
    pk.box(-1.2, -1.65, 1.2, 1.65, 51, 0.05)
    pk.wire(0.95, 1.45, 0.95, 0.9, 21, 0.1)        # pin-1 corner mark
    pk.wire(0.95, 1.45, 0.4, 1.45, 21, 0.1)
    pk.text('>NAME', -0.9, 1.75, 25, 0.5)
    pk.text('>VALUE', -0.9, -2.3, 27, 0.5)
    pk.bbox = (-1.2, -1.65, 1.2, 1.65)
    sym = Symbol('PDM_MIC', [('VDD', 'L', P), ('GND', 'L', P), ('L/R', 'L', P), ('CLK', 'R', P), ('DATA', 'R', P)], title='PDM MIC')
    con = {'VDD': ['1'], 'CLK': ['2'], 'L/R': ['4'], 'DATA': ['5'], 'GND': ['3'] + ['3@%d' % i for i in range(2, 13)]}
    return LIB.add(Deviceset('MSM261DCB002', 'MK', sym, pk, con, attrs('MSM261DCB002', 'C51928216', 'MEMSensing',
                                                                        'PDM MEMS microphone, bottom port')))


# ---------------------------------------------------------------- ESD SRV05-4 (SOT-23-6)
def esd():
    pk = from_kicad(fp('SOT-23-6'), 'SOT-23-6')
    sym = Symbol('SRV05-4', [('IO1', 'L', P), ('IO2', 'L', P), ('IO3', 'L', P), ('IO4', 'L', P), ('VCC', 'R', P), ('GND', 'R', P)], title='ESD')
    con = {'IO1': ['1'], 'GND': ['2'], 'IO2': ['3'], 'IO3': ['4'], 'VCC': ['5'], 'IO4': ['6']}
    return LIB.add(Deviceset('SRV05-4', 'D', sym, pk, con, attrs('SRV05-4', 'C7420376', 'hongjiacheng', '4-line ESD protection')))


# ---------------------------------------------------------------- switch, LED, passives
def switch():
    pk = from_kicad(fp('SW_SPST_B3U-1000P'), 'SW_B3U-1000P')
    sym = Symbol('SWITCH', [('1', 'L', P), ('2', 'R', P)], width=7.62)
    return LIB.add(Deviceset('B3U-1000P', 'SW', sym, pk, {'1': ['1'], '2': ['2']}, attrs('B3U-1000P', 'C231329', 'Omron', 'tactile switch 3 x 2.5 mm')))


def led():
    pk = from_kicad(fp('LED_0603_1608Metric'), 'LED_0603')
    sym = Symbol('LED', [('A', 'L', P), ('K', 'R', P)], width=7.62)
    return LIB.add(Deviceset('LED_RED_0603', 'LED', sym, pk, {'K': ['1'], 'A': ['2']}, attrs('KT-0603R', 'C2286', 'Hubei KENTO', 'red LED 0603')))


_two = {}


def two_pin(kind, size):
    key = (kind, size)
    if key not in _two:
        name = {'R': 'R_%s' % size, 'C': 'C_%s' % size}[kind]
        f = {'0402': ('R_0402_1005Metric' if kind == 'R' else 'C_0402_1005Metric'), '0603': 'C_0603_1608Metric', '0805': 'C_0805_2012Metric', '1206': 'C_1206_3216Metric'}[size]
        _two[key] = (from_kicad(fp(f), name), Symbol('%s2' % kind, [('1', 'L', P), ('2', 'R', P)], width=7.62))
    return _two[key]


PASSIVES = {
    # value: (kind, size, mpn, lcsc)
    '100nF': ('C', '0402', 'CL05B104KO5NNNC', 'C1525'),
    '1uF': ('C', '0402', 'CL05A105KA5NQNC', 'C52923'),
    '10uF': ('C', '0402', 'CL05A106MQ5NUNC', 'C15525'),
    '22uF/6.3V': ('C', '0603', 'CL10A226MQ8NRNC', 'C59461'),
    '22uF/25V': ('C', '0805', 'CL21A226MAQNNNE', 'C45783'),
    '5.1k': ('R', '0402', '0402WGF5101TCE', 'C25905'),
    '10k': ('R', '0402', '0402WGF1002TCE', 'C25744'),
    '1k': ('R', '0402', '0402WGF1001TCE', 'C11702'),
    '1M': ('R', '0402', '0402WGF1004TCE', 'C26083'),
    '10uF/25V': ('C', '0805', 'CL21A106KAYNNNE', 'C15850'),
    '100uF/6.3V': ('C', '1206', 'CL31A107MQHNNNE', 'C15008'),   # JLC basic; ~25 uF left at 5 V bias
}


def passive(value):
    kind, size, mpn, lcsc = PASSIVES[value]
    pk, sym = two_pin(kind, size)
    name = '%s_%s_%s' % (kind, size, value.replace('/', '_').replace('.', 'P'))
    if name in LIB.devicesets:
        return LIB.devicesets[name]
    return LIB.add(Deviceset(name, kind, sym, pk, {'1': ['1'], '2': ['2']}, attrs(mpn, lcsc, 'Samsung' if kind == 'C' else 'UNI-ROYAL')))


# ---------------------------------------------------------------- wire pads (not assembled)
def wire_pads(n, pitch=2.0, drill=0.7, dia=1.25, labels=None):
    name = 'WIREPAD_%dX%s' % (n, ('%.2f' % pitch).replace('.', 'P'))
    if name in LIB.devicesets:
        return LIB.devicesets[name]
    pk = Package(name, '%d plated holes for soldering wires, %.2f mm pitch.' % (n, pitch))
    for i in range(n):
        y = -(n - 1) * pitch / 2 + i * pitch
        pk.pad(str(i + 1), 0, y, drill, dia, 'square' if i == 0 else 'round')
    h = n * pitch / 2
    pk.box(-0.9, -h, 0.9, h, 39, 0.05)
    pk.text('>NAME', -0.8, h + 0.2, 25, 0.5)
    pk.bbox = (-0.9, -h, 0.9, h)
    sym = Symbol('WIRE%d' % n, [(str(i + 1), 'L', P) for i in range(n)], width=7.62)
    return LIB.add(Deviceset(name, 'J', sym, pk, {str(i + 1): [str(i + 1)] for i in range(n)}, {}, value_on=True))


def wire_pads_smd(n, pitch=1.3, w=1.8, h=1.0):
    """n SMD pads in a column for soldering wires (not assembled). Pad 1 at the top, marked by a dot."""
    name = 'WIREPAD_SMD_%dX%s_%sX%s' % (n, ('%.2f' % pitch).replace('.', 'P'), ('%.2f' % w).replace('.', 'P'), ('%.2f' % h).replace('.', 'P'))
    if name in LIB.devicesets:
        return LIB.devicesets[name]
    pk = Package(name, '%d SMD pads for soldering wires, %.2f mm pitch, no paste.' % (n, pitch))
    for i in range(n):
        y = (n - 1) * pitch / 2 - i * pitch
        pk.smd(str(i + 1), 0, y, w, h, roundness=30, cream=False)
    top = (n - 1) * pitch / 2 + h / 2
    pk.circle(-w / 2 - 0.35, (n - 1) * pitch / 2, 0.12, 21, 0.24)
    pk.box(-w / 2 - 0.1, -top - 0.1, w / 2 + 0.1, top + 0.1, 51, 0.05)
    pk.text('>NAME', -w / 2, top + 0.15, 25, 0.5)
    pk.bbox = (-w / 2 - 0.1, -top - 0.1, w / 2 + 0.1, top + 0.1)
    sym = Symbol('WIRE%d' % n, [(str(i + 1), 'L', P) for i in range(n)], width=7.62)
    return LIB.add(Deviceset(name, 'J', sym, pk, {str(i + 1): [str(i + 1)] for i in range(n)}, {}, value_on=True))


def wire_pads_pth(n, pitch=1.3, drill=0.5, dia=1.0, square1=True):
    """n plated holes in a column for soldering wires (not assembled). Pad 1 at the bottom (square when
    square1), so the last pad (the signal of a servo) faces the open board above it."""
    name = 'WIREPAD_PTH_%dX%s%s' % (n, ('%.2f' % pitch).replace('.', 'P'), '' if square1 else '_ROUND')
    if name in LIB.devicesets:
        return LIB.devicesets[name]
    pk = Package(name, '%d plated holes (%.1f mm drill) for soldering wires, %.2f mm pitch.' % (n, drill, pitch))
    for i in range(n):
        y = -(n - 1) * pitch / 2 + i * pitch
        pk.pad(str(i + 1), 0, y, drill, dia, 'square' if i == 0 and square1 else 'round')
    h = (n - 1) * pitch / 2 + dia / 2
    pk.box(-dia / 2 - 0.1, -h - 0.1, dia / 2 + 0.1, h + 0.1, 51, 0.05)
    pk.bbox = (-dia / 2 - 0.1, -h - 0.1, dia / 2 + 0.1, h + 0.1)
    sym = Symbol('WIRE%d' % n, [(str(i + 1), 'L', P) for i in range(n)], width=7.62)
    return LIB.add(Deviceset(name, 'J', sym, pk, {str(i + 1): [str(i + 1)] for i in range(n)}, {}, value_on=True))


# ================================================================ XIAO add-on board (bff.py)
XIAO_PITCH, XIAO_ROW_X, XIAO_PIN1_Y = 2.54, 7.62, 7.6465
XIAO_LEFT = ['D0', 'D1', 'D2', 'D3', 'D4', 'D5', 'D6']        # pins 1-7, top to bottom (XIAO component side up, USB-C up)
XIAO_RIGHT = ['5V', 'GND', '3V3', 'D10', 'D9', 'D8', 'D7']     # pins 14-8, top to bottom


def xiao_header(drill=1.0, dia=1.6):
    """2 x 7 plated holes where a Seeed XIAO stacks on top (Seeed XIAO ESP32S3 drawing v1.1: rows 15.24 mm
    apart, pin 1 at (-7.62, +7.6465) from the XIAO centre, seen from its component side with the USB-C up).
    Plain holes, no castellations (JLCPCB Economic assembly does not take them)."""
    name = 'XIAO_HEADER_2X7'
    if name in LIB.devicesets:
        return LIB.devicesets[name]
    pk = Package(name, 'Seeed XIAO 2x7 header holes (%.2f mm drill) for a board stacked under the XIAO.' % drill)
    for col, (x, names) in enumerate(((-XIAO_ROW_X, XIAO_LEFT), (XIAO_ROW_X, XIAO_RIGHT))):
        for k, n in enumerate(names):
            pk.pad(n, x, XIAO_PIN1_Y - k * XIAO_PITCH, drill, dia, 'round')
    pk.bbox = (-XIAO_ROW_X - dia / 2, XIAO_PIN1_Y - 6 * XIAO_PITCH - dia / 2, XIAO_ROW_X + dia / 2, XIAO_PIN1_Y + dia / 2)
    sym = Symbol('XIAO', [(n, 'L', P) for n in XIAO_LEFT] + [(n, 'R', P) for n in XIAO_RIGHT], width=20.32, title='XIAO ESP32S3')
    return LIB.add(Deviceset(name, 'X', sym, pk, {n: [n] for n in XIAO_LEFT + XIAO_RIGHT}, {}, value_on=True))


def mic_top():
    """LinkMems LMD3526T261-OAC03, top-port PDM MEMS microphone, 3.50 x 2.65 mm LGA-6.
    Land pattern from the datasheet (section 8.1): pads 0.62 / 0.50 / 0.62 x 1.03 mm, rows 1.18 mm apart.
    Pin numbers from the bottom view (7.2) mirrored to the top view: 3 2 1 along the port end, 4 5 6 below.
    The sound port is in the lid (0.88 mm from the top edge), so the board needs no hole."""
    pk = Package('LMD3526T', 'LinkMems LMD3526T261 top-port PDM microphone, 3.50 x 2.65 mm. Land pattern per datasheet.')
    xo, yr = 0.885, 1.105
    for name, x, y, w in (('1', xo, yr, 0.62), ('2', 0, yr, 0.50), ('3', -xo, yr, 0.62),
                          ('4', -xo, -yr, 0.62), ('5', 0, -yr, 0.50), ('6', xo, -yr, 0.62)):
        pk.smd(name, x, y, w, 1.03)
    pk.box(-1.325, -1.75, 1.325, 1.75, 51, 0.08)
    pk.circle(0, 0.87, 0.25, 51, 0.05)                 # sound port in the lid (documentation)
    pk.wire(1.45, 1.85, 1.45, 1.35, 21, 0.1)            # pin-1 corner mark
    pk.wire(1.45, 1.85, 0.95, 1.85, 21, 0.1)
    pk.text('>NAME', -1.3, 2.0, 25, 0.5)
    pk.text('>VALUE', -1.3, -2.5, 27, 0.5)
    pk.bbox = (-1.45, -1.85, 1.45, 1.85)
    sym = Symbol('PDM_MIC', [('VDD', 'L', P), ('GND', 'L', P), ('L/R', 'L', P), ('CLK', 'R', P), ('DATA', 'R', P)], title='PDM MIC')
    con = {'VDD': ['1'], 'CLK': ['2'], 'DATA': ['3'], 'GND': ['4', '6'], 'L/R': ['5']}
    return LIB.add(Deviceset('LMD3526T261-OAC03', 'MK', sym, pk, con, attrs('LMD3526T261-OAC03', 'C7587899', 'LinkMems',
                                                                             'PDM MEMS microphone, top port')))


def schottky():
    pk = from_kicad(fp('D_SOD-123'), 'SOD-123')
    sym = Symbol('DIODE', [('A', 'L', P), ('K', 'R', P)], width=7.62)
    return LIB.add(Deviceset('B5819W', 'D', sym, pk, {'K': ['1'], 'A': ['2']}, attrs('B5819W SL', 'C8598', 'Changjiang',
                                                                                      'Schottky 40 V 1 A')))


def bulk_cap():
    pk = from_kicad(fp('CP_EIA-7343-20_Kemet-V'), 'CP_7343')
    sym = Symbol('CPOL', [('+', 'L', P), ('-', 'R', P)], width=7.62)
    return LIB.add(Deviceset('MPD101M1CD19040R', 'C', sym, pk, {'+': ['1'], '-': ['2']},
                             attrs('MPD101M1CD19040R', 'C2997485', 'Ymin', '100 uF 16 V polymer, 1.9 mm high')))


# ================================================================ wing board (wing.py): ESP32-S3-WROOM-1-N8R8
def wroom():
    """Espressif ESP32-S3-WROOM-1 (18 x 25.5 x 3.1 mm), KiCad RF_Module land pattern (pads 1-40 at 1.27 mm,
    EPAD 41 = 3.9 mm square with 12 thermal vias of 0.2 mm). Origin = centre of the module outline,
    antenna towards +y (y 6.75 .. 12.75). Pin functions from the datasheet v1.8, table 3-1.
    N8R8: GPIO35-37 carry the octal PSRAM and must stay unconnected."""
    pk = from_kicad(fp('ESP32-S3-WROOM-1'), 'ESP32-S3-WROOM-1', 'Espressif ESP32-S3-WROOM-1 land pattern (KiCad RF_Module).')
    pk.text("ANT", -1.5, 9.5, 51, 1.0)
    pk.bbox = (-9.0, -12.75, 9.0, 12.75)          # module outline (the KiCad courtyard includes the 15 mm antenna clearance)
    fn = {2: '3V3', 3: 'EN', 4: 'IO4', 5: 'IO5', 6: 'IO6', 7: 'IO7', 8: 'IO15', 9: 'IO16', 10: 'IO17', 11: 'IO18', 12: 'IO8',
          13: 'IO19/USB_D-', 14: 'IO20/USB_D+', 15: 'IO3', 16: 'IO46', 17: 'IO9', 18: 'IO10', 19: 'IO11', 20: 'IO12', 21: 'IO13',
          22: 'IO14', 23: 'IO21', 24: 'IO47', 25: 'IO48', 26: 'IO45', 27: 'IO0', 28: 'IO35/PSRAM', 29: 'IO36/PSRAM',
          30: 'IO37/PSRAM', 31: 'IO38', 32: 'IO39', 33: 'IO40', 34: 'IO41', 35: 'IO42', 36: 'RXD0/IO44', 37: 'TXD0/IO43', 38: 'IO2', 39: 'IO1'}
    gnd = ['1', '40', '41'] + ['41@%d' % i for i in range(2, 14)]
    left = ['3V3', 'EN', 'IO0', 'IO1', 'IO2', 'IO3', 'IO4', 'IO5', 'IO6', 'IO7', 'IO8', 'IO9', 'IO10', 'IO11', 'IO12', 'IO13',
            'IO14', 'IO15', 'IO16', 'IO17', 'IO18', 'GND']
    right = ['IO19/USB_D-', 'IO20/USB_D+', 'IO21', 'IO35/PSRAM', 'IO36/PSRAM', 'IO37/PSRAM', 'IO38', 'IO39', 'IO40', 'IO41', 'IO42',
             'TXD0/IO43', 'RXD0/IO44', 'IO45', 'IO46', 'IO47', 'IO48']
    sym = Symbol('ESP32-S3-WROOM-1', [(n, 'L', P) for n in left] + [(n, 'R', P) for n in right], width=25.4, title='ESP32-S3-WROOM-1')
    con = {v: [str(k)] for k, v in fn.items()}
    con['GND'] = gnd
    return LIB.add(Deviceset('ESP32-S3-WROOM-1-N8R8', 'U', sym, pk, con,
                             attrs('ESP32-S3-WROOM-1-N8R8', 'C2913201', 'Espressif', 'Wi-Fi module, 8 MB flash, 8 MB octal PSRAM'), value_on=False))


def poke2():
    """Kyocera AVX 9296-200, 2-pole horizontal SMT push-in (poke-home) wire terminal, 20-26 AWG solid or
    stranded, strip 4.0 mm, 3.0 mm pitch. Drawing 00-9296-00X-202-XX6S Rev9: body 6.00 (across) x 7.00
    (along the wire) x 2.5 high, wire holes dia 1.7 centred 1.2 above the body base. Land pattern: per pole two pads
    1.60 x 2.30 at 1.55 and 4.95 from the entry face. Package origin = body centre; the wire enters at -y."""
    name = 'AVX_9296_2P'
    if name in LIB.devicesets:
        return LIB.devicesets[name]
    pk = Package('AVX9296-200_2P', 'Kyocera AVX 9296-200 2-pole push-in wire terminal (horizontal SMT). Wire enters at -y.')
    for k, x in (('1', -1.5), ('2', 1.5)):
        pk.smd(k, x, -3.5 + 1.55, 1.6, 2.3)
        pk.smd(k + '@2', x, -3.5 + 4.95, 1.6, 2.3)
    pk.box(-3.0, -3.5, 3.0, 3.5, 51, 0.08)
    pk.wire(-3.1, -3.6, 3.1, -3.6, 21, 0.12)        # entry face
    pk.text('>NAME', -3.0, 3.7, 25, 0.5)
    pk.bbox = (-3.0, -3.5, 3.0, 3.5)
    sym = Symbol('TERM2', [('1', 'L', P), ('2', 'L', P)], width=7.62)
    return LIB.add(Deviceset(name, 'J', sym, pk, {'1': ['1', '1@2'], '2': ['2', '2@2']},
                             attrs('009296002202906', 'C5350089', 'Kyocera AVX', 'push-in wire terminal 2P, 20-26 AWG'), value_on=True))
