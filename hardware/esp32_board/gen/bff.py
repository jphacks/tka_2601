"""MONBAN XIAO add-on board v1 ("BFF"): netlist, schematic layout and board placement.

Carries a Seeed XIAO ESP32S3 soldered flat on its inner face (no header spacer), like the Adafruit I2S Amplifier BFF.
The XIAO's bare test pads then touch this board: the inner face carries no exposed copper except the 2 x 7 header pads.
Board: 17.78 x 21.135 mm (the XIAO outline, R1.905 corners), 4 layers (Top / GND / +5V and signals / Bottom), 1.0 mm.
Coordinates: origin at the board centre, seen from the XIAO side (the XIAO's own top view): +y towards the
XIAO's USB-C. All parts sit on the bottom side, which faces away from the XIAO (JLCPCB Economic assembly,
one side). Our USB-C (power only) is centred on the -y edge.
Select with BOARD=bff for route.py / build.py.
"""
import math

import parts as PT
from eagle import Design

NAME = 'bff'
FILE_STEM = 'xiao_bff_v1'
W, H, R = 17.78, 21.135, 1.905
ANTENNA = None
DRAW_KEEPOUTS = []
POUR_TOP = 99.0

# GPIO map: the same as the oyadori board and the XIAO + Adafruit BFF build (../modules_route.md)
PINMAP = {'D0': 'I2S_DOUT', 'D1': 'I2S_WS', 'D2': 'I2S_BCLK', 'D3': 'MIC_DATA', 'D4': 'MIC_CLK', 'D5': 'AMP_SD',
          'D8': 'SERVO1', 'D9': 'SERVO2', 'D10': 'SERVO3'}

T, B = 'top', 'bottom'


def _outline(n=6):
    """Counter-clockwise rounded rectangle, n segments per corner."""
    pts = []
    for cx, cy, a0 in ((W / 2 - R, -H / 2 + R, -90), (W / 2 - R, H / 2 - R, 0), (-W / 2 + R, H / 2 - R, 90), (-W / 2 + R, -H / 2 + R, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((round(cx + R * math.cos(a), 4), round(cy + R * math.sin(a), 4)))
    return pts


OUTLINE = _outline()
USB_Y = -H / 2 + 3.675            # USB4110 body centre: its front face on the board edge


def build():
    usb, amp, mic, d1, hdr = PT.usbc(), PT.amp(), PT.mic_top(), PT.schottky(), PT.xiao_header()
    C = PT.passive
    # wire pads: SMD on the outer face only. The XIAO sits flat on the board, so nothing may stand proud of the inner face
    w3, w2 = PT.wire_pads_smd(3, 1.2, w=1.2, h=0.9), PT.wire_pads_smd(2, 1.2, w=1.2, h=0.9)
    d = Design(PT.LIB)

    # XIAO header (plated holes; the user solders the pin headers)
    xiao_pins = {'5V': 'XIAO_5V', 'GND': 'GND', '3V3': '+3V3'}
    xiao_pins.update(PINMAP)
    d.part('X1', hdr, 'XIAO ESP32S3', (40, 70), (0, 0, 0, T), **xiao_pins)
    # power: USB-C 5 V for the servos and the amp; a Schottky feeds the XIAO's 5V pin
    d.part('J1', usb, 'USB4110', (25, 150), (0, USB_Y, 0, B), VBUS='+5V', GND='GND', SHIELD='GND', CC1='CC1', CC2='CC2')
    d.part('R1', C('5.1k'), '5.1k', (72, 170), (1.25, USB_Y + 5.275, 90, B), **{'1': 'CC1', '2': 'GND'})
    d.part('R2', C('5.1k'), '5.1k', (72, 158), (-1.75, USB_Y + 5.275, 90, B), **{'1': 'CC2', '2': 'GND'})
    d.part('D1', d1, 'B5819W', (110, 165), (3.4, 5.0, 90, B), A='+5V', K='XIAO_5V')
    # local bulk for the servos (a 100 uF part does not fit between the header pins; see README)
    d.part('C9', C('22uF/25V'), '22uF', (110, 145), (5.6, 3.6, 90, B), **{'1': '+5V', '2': 'GND'})
    # amp (bottom side, by the XIAO's D0-D2)
    d.part('U3', amp, 'MAX98357A', (185, 155), (-4.4, 5.4, 0, B), DIN='I2S_DOUT', BCLK='I2S_BCLK', LRCLK='I2S_WS',
           SD_MODE='AMP_SD', VDD='+5V', GND='GND', OUTP='SPK_POS', OUTN='SPK_NEG')
    d.part('R8', C('1M'), '1M', (238, 177), (1.2, 6.6, 90, B), **{'1': '+5V', '2': 'AMP_SD'})
    d.part('C6', C('10uF/25V'), '10uF', (238, 162), (-0.6, 2.9, 0, B), **{'1': '+5V', '2': 'GND'})
    d.part('C7', C('100nF'), '100nF', (238, 147), (-1.7, 5.6, 90, B), **{'1': '+5V', '2': 'GND'})
    # microphone (top port, faces away from the XIAO)
    d.part('MK1', mic, 'LMD3526T261', (180, 98), (-4.4, 0.0, 0, B), VDD='+3V3', GND='GND', CLK='MIC_CLK', DATA='MIC_DATA', **{'L/R': 'GND'})
    d.part('C8', C('100nF'), '100nF', (232, 98), (-1.9, 0.5, 90, B), **{'1': '+3V3', '2': 'GND'})
    # wire pads: one row along the top edge, 1.2 mm pitch, so every pad has a way out downwards
    # (servo pads 1 GND with a dot, 2 +5V, 3 signal; speaker + -). x from -6.0 to +6.0.
    d.part('J5', w2, 'SPEAKER', (238, 128), (-5.4, 9.6, 90, B), **{'1': 'SPK_POS', '2': 'SPK_NEG'})
    for i, px in enumerate((1.2, 4.8, -2.4)):
        n = i + 1
        d.part('J%d' % (n + 1), w3, 'SERVO%d' % n, (175 + 32 * i, 50), (px, 9.6, 90, B), **{'1': 'GND', '2': '+5V', '3': 'SERVO%d' % n})
    d.notes += [('MONBAN XIAO add-on board v1 - stacks under a Seeed XIAO ESP32S3. MAX98357A, LMD3526T261 (PDM, top port), USB-C 5 V', 5, 200, 3.0),
                ('GPIO: ' + ', '.join('%s=%s' % (k, v) for k, v in PINMAP.items()), 5, 193, 2.0),
                ('USB-C is power only: +5V feeds the servos and the amp, and the XIAO 5V pin through D1. Program the XIAO over its own USB-C.', 5, 188, 2.0),
                ('Servo pads (J2-J4, outer face): 1 GND (dot), 2 +5V, 3 signal. Speaker 8 ohm 1 W on J5. Wires are soldered, not assembled.', 5, 183, 2.0)]
    d.frames += [(5, 115, 140, 180, 'USB-C 5 V in, XIAO power'), (5, 20, 140, 112, 'XIAO ESP32S3 header'),
                 (150, 115, 260, 180, 'I2S amplifier and speaker'), (150, 85, 260, 112, 'PDM microphone'),
                 (150, 15, 260, 82, 'Servo outputs')]
    return d


ALLOWED_OPEN = {('U3', 'GAIN_SLOT'), ('J1', 'D+'), ('J1', 'D-'), ('J1', 'NC_SBU1'), ('J1', 'NC_SBU2'), ('X1', 'D6'), ('X1', 'D7')}

# routing: signal order, plane-net pads already tied by route.prewire_bff(), parts whose GND pads need no stub
ROUTE_ORDER = ['CC1', 'CC2', 'I2S_BCLK', 'I2S_WS', 'I2S_DOUT', 'MIC_CLK', 'MIC_DATA', 'AMP_SD', 'SPK_POS', 'SPK_NEG',
               'SERVO1', 'SERVO2', 'SERVO3', 'XIAO_5V', '+3V3']
PREWIRED = {('U3', '3'), ('U3', '11'), ('U3', '15'), ('U3', '17'), ('J1', 'A4'), ('J1', 'A9'), ('J1', 'B4'), ('J1', 'B9')}
STUB_SKIP = ()
VIA_SMD_GAP = 0.19                # via to any SMD pad, incl. its own net (0.12 rule + slack for rotated 0402s)
WIDTH = {'XIAO_5V': 0.4, 'SPK_POS': 0.3, 'SPK_NEG': 0.3}   # XIAO supply up to 0.5 A, speaker 1 W
EDGE_PARTS = ('J1',)
OVERLAP_SKIP = ('X1',)            # header holes: its box spans the board; the copper checks cover its pads
