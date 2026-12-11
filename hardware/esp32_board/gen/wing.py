"""MONBAN wing board v1 (ESP32-S3-WROOM-1-N8R8 on the board itself): netlist, schematic layout and placement.

Replaces the XIAO ESP32S3 + add-on board v1. Every part is assembled by JLCPCB (Standard PCBA, one side);
nothing is soldered by hand. Wires go into push-in terminals (Kyocera AVX 9296-200, strip and push).
The board sits in the right wing of the mount (hardware/battery_pusher, Fusion v37), parts facing the front.

Coordinates
- Wing (u, v): u = x - XR (across the wing, + outwards), v = y - y0 (along the wing, 0 = the bottom face).
  The cavity is u 2.4..33, v 1.2..72, z -10.8..-1.2; the lid opening u 3.6..31.8, v 2.4..70.8 (corners r7.8).
- Board (x, y): EAGLE top view = the bare side, seen from the lid. x = U0 - u, y = v - V0.
  All parts are on the 'bottom' layer, which faces the front of the wing.
- put(u, v, rot): rot is the rotation as seen from the front (parts side), counter-clockwise.

Layout (seen from the front)
- bottom: USB-C (J1) with its mouth 0.2 mm inside the wing's bottom face (it overhangs the board edge
  by 1.05 mm and sits in an opening of the bottom wall), CC resistors, ESD, LDO, microphone, BOOT button.
- middle: the module, antenna towards +u; the board ends where the antenna starts (Espressif: antenna
  beyond the board edge), so the antenna hangs free in the cavity.
- top: push-in terminals for two servo extension cables (J2, J4: GND, +5V; J3: SERVO1, SERVO2) on both sides
  of the groove where the cables drop from the root channel; the amp and the speaker terminal under the speaker box.
"""
import math

import parts as PT
from eagle import Design

NAME = 'wing'
FILE_STEM = 'monban_wing_v1'
BOARD_T = 1.0
U0, V0 = 17.7, 23.0          # board origin in wing coordinates (u of the USB-C centre)


def bxy(u, v):
    return (round(U0 - u, 4), round(v - V0, 4))


def put(u, v, rot=0):
    x, y = bxy(u, v)
    return (x, y, rot % 360, 'bottom')


# GPIO map: identical to the XIAO build (firmware/xiao/board_pins.h), so the firmware needs no pin change
PINMAP = {
    'I2S_DOUT': 'IO1', 'I2S_WS': 'IO2', 'I2S_BCLK': 'IO3', 'MIC_DATA': 'IO4', 'MIC_CLK': 'IO5', 'AMP_SD': 'IO6',
    'SERVO1': 'IO7', 'SERVO2': 'IO8',
}                              # SERVO3 (IO9, calibration only) is not brought out: two 3-wire servo cables

# ---- outline (wing u, v), counter-clockwise seen from the FRONT; converted to board x, y (and reversed,
# because x is mirrored) below. Corners fit the cavity's r9 plan corners and pass the lid opening (r7.8)
# while the board is 2.4 mm higher (it is put in, then slid down so the USB-C enters the bottom wall).
U_L, U_R = 4.0, 25.5          # inner edge (lid opening 3.6 + 0.4) .. antenna start
V_B, V_M, V_T = 1.25, 2.5, 45.5   # USB tab bottom, main bottom edge, top edge (speaker box from v 48.35)
TAB_L, TAB_R = 11.2, 24.2     # the bottom tab under the USB-C (its shell pads reach u 11.5 .. 23.9)
R_IN, R_OUT = 5.0, 1.5        # bottom corners: inner (fits the cavity r9 corner and the lid opening r7.8), outer


def _arc(cx, cy, r, a0, a1, n=8):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
            for k in range(n + 1)]


def outline_uv():
    """Front view (u right, v up), counter-clockwise."""
    p = []
    p += _arc(TAB_L + 0.5, V_B + 0.5, 0.5, 180, 270, 3)                           # tab bottom-left
    p += _arc(TAB_R - 0.5, V_B + 0.5, 0.5, 270, 360, 3)                           # tab bottom-right
    p += [(TAB_R, V_M)]
    p += _arc(U_R - R_OUT, V_M + R_OUT, R_OUT, 270, 360, 4)[1:]                   # outer bottom corner
    p += _arc(U_R - 1.0, V_T - 1.0, 1.0, 0, 90, 3)
    p += _arc(U_L + 1.0, V_T - 1.0, 1.0, 90, 180, 3)
    p += _arc(U_L + R_IN, V_M + R_IN, R_IN, 180, 270, 6)                          # inner bottom corner
    p += [(TAB_L, V_M)]
    return p


def outline_board():
    pts = [bxy(u, v) for u, v in outline_uv()]
    pts.reverse()                                     # mirrored x: reverse to stay counter-clockwise
    out = []
    for q in pts:
        if not out or math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > 1e-3:
            out.append(q)
    return out


OUTLINE = outline_board()
ANTENNA = None                 # the antenna hangs beyond the board edge
DRAW_KEEPOUTS = []
POUR_TOP = 99.0
GRID = (-8.4, -22.4, 14.4, 23.2)          # router area (board x0, y0, x1, y1)

T, B = 'top', 'bottom'
MODULE_UV = (18.75, 22.5)     # module centre; antenna tip at u 31.5 (lid opening 31.8)


def build():
    esp, usb, ldo, amp, mic, sw, esd = PT.wroom(), PT.usbc(), PT.ldo(), PT.amp(), PT.mic_top(), PT.switch(), PT.esd()
    poke = PT.poke2()
    C = PT.passive
    d = Design(PT.LIB)

    # ---- power in: USB-C at the bottom face. VBUS = +5V (servos, amp, LDO). Data to the module (flashing, logs)
    d.part('J1', usb, 'USB4110', (25, 150), put(17.7, 0.2 + 3.675, 0),
           VBUS='+5V', GND='GND', SHIELD='GND', CC1='CC1', CC2='CC2', **{'D+': 'USB_DP', 'D-': 'USB_DN'})
    d.part('R1', C('5.1k'), '5.1k', (72, 170), put(16.45, 9.3, 90), **{'1': 'CC1', '2': 'GND'})
    d.part('R2', C('5.1k'), '5.1k', (72, 158), put(19.45, 9.3, 90), **{'1': 'CC2', '2': 'GND'})
    d.part('D2', esd, 'SRV05-4', (72, 140), put(13.9, 11.3, 0), IO1='USB_DP', IO4='USB_DN',
           VCC='+5V', GND='GND')
    d.part('C9', C('22uF/25V'), '22uF', (110, 150), put(11.0, 9.8, 90), **{'1': '+5V', '2': 'GND'})
    # 3.3 V LDO
    d.part('U2', ldo, 'AP2112K-3.3', (118, 165), put(22.3, 10.6, 0), VIN='+5V', EN='+5V', GND='GND', VOUT='+3V3')
    d.part('C1', C('1uF'), '1uF', (118, 142), put(24.7, 10.0, 90), **{'1': '+5V', '2': 'GND'})
    d.part('C4', C('1uF'), '1uF', (118, 128), put(24.7, 12.0, 90), **{'1': '+3V3', '2': 'GND'})
    # microphone (top port to the front), bottom-left, far from the speaker
    d.part('MK1', mic, 'LMD3526T261', (180, 98), put(8.5, 6.5, 0), VDD='+3V3', GND='GND', CLK='MIC_CLK', DATA='MIC_DATA', **{'L/R': 'GND'})
    d.part('C8', C('100nF'), '100nF', (232, 98), put(10.9, 6.6, 270), **{'1': '+3V3', '2': 'GND'})
    d.part('SW1', sw, 'BOOT', (25, 76), put(8.0, 11.6, 0), **{'1': 'BOOT', '2': 'GND'})

    # ---- module
    pins = {'3V3': '+3V3', 'GND': 'GND', 'EN': 'EN', 'IO0': 'BOOT', 'IO19/USB_D-': 'USB_DN', 'IO20/USB_D+': 'USB_DP'}
    for net, io in PINMAP.items():
        pins[io] = net
    d.part('U1', esp, 'ESP32-S3-WROOM-1-N8R8', (70, 62), put(MODULE_UV[0], MODULE_UV[1], 270))
    for pin, net in pins.items():
        d.connect('U1', pin, net)
    d.part('C2', C('22uF/6.3V'), '22uF', (25, 100), put(24.7, 33.7, 90), **{'1': '+3V3', '2': 'GND'})
    d.part('C3', C('100nF'), '100nF', (25, 88), put(23.6, 33.1, 90), **{'1': '+3V3', '2': 'GND'})
    d.part('R3', C('10k'), '10k', (118, 100), put(23.7, 36.2, 90), **{'1': '+3V3', '2': 'EN'})
    d.part('C5', C('1uF'), '1uF', (118, 88), put(21.47, 33.2, 90), **{'1': 'EN', '2': 'GND'})

    # ---- audio: amp under the speaker box, speaker terminal at the top edge (wires enter from +v)
    d.part('U3', amp, 'MAX98357A', (185, 155), put(22.7, 42.6, 0), DIN='I2S_DOUT', BCLK='I2S_BCLK', LRCLK='I2S_WS',
           SD_MODE='AMP_SD', VDD='+5V', GND='GND', OUTP='SPK_POS', OUTN='SPK_NEG')
    d.part('R8', C('1M'), '1M', (238, 177), put(20.0, 42.6, 90), **{'1': '+3V3', '2': 'AMP_SD'})
    d.part('C6', C('10uF/25V'), '10uF', (238, 162), put(22.6, 39.2, 0), **{'1': '+5V', '2': 'GND'})
    d.part('C7', C('100nF'), '100nF', (238, 147), put(24.75, 39.2, 270), **{'1': '+5V', '2': 'GND'})
    d.part('J5', poke, 'SPEAKER', (238, 128), put(16.8, 41.9, 180), **{'1': 'SPK_POS', '2': 'SPK_NEG'})

    # ---- pusher wires: two servo extension cables (JR, AWG26, 3 wires each), cut and stripped, pushed in.
    # J2/J3 at the inner edge (entries face +u), J4 across the groove u 11.3 .. 13.8 (entry faces -u).
    # Cable 1: J2 GND/+5V + J3 SERVO1; cable 2: J4 GND/+5V + J3 SERVO2.
    d.part('J2', poke, 'PWR', (175, 50), put(7.8, 35.6, 90), **{'1': 'GND', '2': '+5V'})
    d.part('J3', poke, 'SERVO', (207, 50), put(7.8, 42.0, 90), **{'1': 'SERVO1', '2': 'SERVO2'})
    d.part('J4', poke, 'PWR2', (239, 50), put(17.3, 35.15, 270), **{'1': 'GND', '2': '+5V'})
    d.part('C10', C('100uF/6.3V'), '100uF', (110, 130), put(22.0, 36.2, 90), **{'1': '+5V', '2': 'GND'})

    d.notes += [('MONBAN wing board v1 - ESP32-S3-WROOM-1-N8R8, MAX98357A, LMD3526T261 (PDM, top port), USB-C 5 V + USB data', 5, 200, 3.0),
                ('GPIO: ' + ', '.join('%s=%s' % (v, k) for k, v in PINMAP.items()) + ' (same as the XIAO build)', 5, 193, 2.0),
                ('Push-in terminals (AVX 9296-200, AWG26): J2/J4 1 GND 2 +5V, J3 1 SERVO1 2 SERVO2, J5 speaker. SERVO3 not brought out.', 5, 188, 2.0)]
    d.frames += [(5, 115, 140, 185, 'USB-C 5 V in, ESD, 3.3 V LDO'), (5, 20, 140, 112, 'ESP32-S3-WROOM-1, reset / boot'),
                 (150, 115, 260, 185, 'I2S amplifier and speaker'), (150, 85, 260, 112, 'PDM microphone'),
                 (150, 15, 260, 82, 'Pusher terminals')]
    return d


ALLOWED_OPEN = {('U2', 'NC'), ('U3', 'GAIN_SLOT'), ('J1', 'NC_SBU1'), ('J1', 'NC_SBU2'), ('D2', 'IO2'), ('D2', 'IO3')}

ROUTE_ORDER = ['USB_DN', 'USB_DP', 'CC1', 'CC2', 'SPK_POS', 'SPK_NEG', 'I2S_BCLK', 'I2S_WS', 'I2S_DOUT', 'MIC_CLK', 'MIC_DATA', 'AMP_SD', 'SERVO1', 'SERVO2', 'SERVO3', 'EN', 'BOOT', '+3V3']
PREWIRED = {('U3', '7'), ('U3', '8'), ('U3', '3'), ('U3', '11'), ('U3', '15'), ('U3', '17'), ('J1', 'A4'), ('J1', 'A9'), ('J1', 'B4'), ('J1', 'B9')}
STUB_SKIP = ('U1',)
VIA_SMD_GAP = 0.19
WIDTH = {'SPK_POS': 0.3, 'SPK_NEG': 0.3}
EDGE_PARTS = ('U1', 'J1', 'J5')     # module antenna, USB mouth, speaker terminal entry at the top edge
USB_Y = round(0.2 + 3.675 - V0, 4)           # USB4110 body centre (board y)
MODULE_INNER = (round(U0 - 23.2, 3), round(14.6 - V0, 3), round(U0 - 7.6, 3), round(30.4 - V0, 3))   # inside the pad ring (board x0, y0, x1, y1)
