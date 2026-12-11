"""MONBAN oyadori board v1: netlist, schematic layout and board placement.

Board: 22 x 22 mm, 4 layers (Top / GND / power+signals / Bottom), 1.0 mm.
Board coordinates: origin at the board centre, +y up (antenna end), mm.
Top side: ESP32-S3-MINI-1 with its antenna at the top edge.
Bottom side: USB-C at the bottom edge, amp, LDO.
Servo and speaker wires go into plated holes on the side strips beside the module.
"""
import parts as PT
from eagle import Design

# GPIO map. Shared with the off-the-shelf build (XIAO ESP32S3) where XIAO exposes the pin,
# so the same firmware runs on both (see ../modules_route.md).
PINMAP = {
    'I2S_DOUT': 'IO1',      # amp DIN        (XIAO D0, fixed by the Adafruit amp BFF)
    'I2S_WS': 'IO2',        # amp LRCLK      (XIAO D1, BFF)
    'I2S_BCLK': 'IO3',      # amp BCLK       (XIAO D2, BFF)
    'MIC_DATA': 'IO4',      # PDM data       (XIAO D3 = I2S mic data on the module build)
    'MIC_CLK': 'IO5',       # PDM clock      (custom board only)
    'AMP_SD': 'IO6',        # amp mode: float = (L+R)/2 like the BFF, low = off, high = left only
    'SERVO1': 'IO7',        # XIAO D8
    'SERVO2': 'IO8',        # XIAO D9
    'SERVO3': 'IO9',        # XIAO D10
    'LED': 'IO21',          # status LED, low = on (same as the XIAO user LED)
}

NAME = 'oyadori'
FILE_STEM = 'oyadori_v1'
BOARD_T = 1.0
OUTLINE = [(-10, -11), (10, -11), (11, -10), (11, 4.5), (10.5, 5.0), (8.2, 5.0), (8.2, 11), (-8.2, 11),
           (-8.2, 5.0), (-10.5, 5.0), (-11, 4.5), (-11, -10)]
ANTENNA = (-7.7, 5.9, 7.7, 11.0)          # keep-out on every copper layer
DRAW_KEEPOUTS = [ANTENNA + ('antenna',)]  # shaded in the previews
U1_XY = (0.0, -1.8)                        # module origin = centre of its pad field
POUR_TOP = 5.75                            # pours stop below the antenna keep-out (y = 5.9)

T, B = 'top', 'bottom'


def build():
    esp, usb, ldo, amp, mic, sw, led = PT.esp32(), PT.usbc(), PT.ldo(), PT.amp(), PT.mic(), PT.switch(), PT.led()
    C = PT.passive
    w3, w2 = PT.wire_pads_pth(3), PT.wire_pads_pth(2, square1=False)      # speaker: no polarity to mark
    d = Design(PT.LIB)

    # ---- schematic blocks (x, y in mm on one sheet) and board placement (x, y, rot, side)
    # power in (bottom side, USB-C at the bottom edge)
    d.part('J1', usb, 'USB4110', (25, 150), (0.0, -7.325, 0, B),
           VBUS='+5V', GND='GND', SHIELD='GND', CC1='CC1', CC2='CC2', **{'D+': 'USB_DP', 'D-': 'USB_DN'})
    d.part('R1', C('5.1k'), '5.1k', (72, 170), (1.25, -2.05, 90, B), **{'1': 'CC1', '2': 'GND'})
    d.part('R2', C('5.1k'), '5.1k', (72, 158), (-1.75, -2.05, 90, B), **{'1': 'CC2', '2': 'GND'})
    d.part('C9', C('22uF/25V'), '22uF', (72, 146), (-5.6, -0.5, 0, B), **{'1': '+5V', '2': 'GND'})
    d.part('C10', C('22uF/25V'), '22uF', (72, 134), (8.6, -4.9, 180, B), **{'1': '+5V', '2': 'GND'})
    # 3.3 V LDO (bottom side, above the USB-C)
    d.part('U2', ldo, 'AP2112K-3.3', (118, 165), (-4.3, 3.3, 180, B), VIN='+5V', EN='+5V', GND='GND', VOUT='+3V3')
    d.part('C1', C('1uF'), '1uF', (118, 142), (-6.9, 3.3, 90, B), **{'1': '+5V', '2': 'GND'})
    d.part('C4', C('1uF'), '1uF', (118, 128), (-1.7, 3.3, 90, B), **{'1': '+3V3', '2': 'GND'})
    # MCU (top side)
    pins = {'3V3': '+3V3', 'GND': 'GND', 'EN': 'EN', 'IO0': 'BOOT', 'IO19/USB_D-': 'USB_DN', 'IO20/USB_D+': 'USB_DP'}
    for net, io in PINMAP.items():
        pins[io] = net
    d.part('U1', esp, 'ESP32-S3-MINI-1-N4R2', (70, 62), (U1_XY[0], U1_XY[1], 0, T))
    for pin, net in pins.items():
        d.connect('U1', pin, net)
    d.part('C2', C('22uF/6.3V'), '22uF', (25, 100), (-9.45, 2.6, 0, T), **{'1': '+3V3', '2': 'GND'})
    d.part('C3', C('100nF'), '100nF', (25, 88), (-9.6, 3.9, 0, T), **{'1': '+3V3', '2': 'GND'})
    d.part('SW1', sw, 'BOOT', (25, 76), (-9.35, -0.55, 90, T), **{'1': 'BOOT', '2': 'GND'})
    d.part('R3', C('10k'), '10k', (118, 100), (9.5, 4.3, 0, T), **{'1': '+3V3', '2': 'EN'})
    d.part('C5', C('1uF'), '1uF', (118, 88), (9.5, 3.3, 0, T), **{'1': 'EN', '2': 'GND'})
    d.part('R4', C('1k'), '1k', (118, 72), (9.5, 1.2, 0, T), **{'1': '+3V3', '2': 'LED_A'})
    d.part('LED1', led, 'RED', (118, 58), (9.45, -0.2, 180, T), A='LED_A', K='LED')
    # audio: amp on the bottom side between the LDO and the mic, speaker holes on the lower right strip
    d.part('U3', amp, 'MAX98357A', (185, 155), (4.6, 1.8, 0, B), DIN='I2S_DOUT', BCLK='I2S_BCLK', LRCLK='I2S_WS',
           SD_MODE='AMP_SD', VDD='+5V', GND='GND', OUTP='SPK_POS', OUTN='SPK_NEG')
    d.part('R8', C('1M'), '1M', (238, 177), (7.4, 0.5, 0, B), **{'1': '+3V3', '2': 'AMP_SD'})
    d.part('C6', C('10uF'), '10uF', (238, 162), (3.0, -0.95, 270, B), **{'1': '+5V', '2': 'GND'})
    d.part('C7', C('100nF'), '100nF', (238, 147), (4.1, -0.95, 270, B), **{'1': '+5V', '2': 'GND'})
    d.part('J5', w2, 'SPEAKER', (238, 128), (8.6, -8.2, 0, T), **{'1': 'SPK_POS', '2': 'SPK_NEG'})
    d.part('MK1', mic, 'MSM261DCB002', (180, 98), (9.4, -2.6, 180, T), VDD='+3V3', GND='GND', CLK='MIC_CLK', DATA='MIC_DATA', **{'L/R': 'GND'})
    d.part('C8', C('100nF'), '100nF', (232, 98), (9.4, -5.3, 0, T), **{'1': '+3V3', '2': 'GND'})
    # servos: plated wire holes on the lower half of the side strips, signal at the top (1 GND, 2 +5V, 3 signal);
    # 0.6 mm between the columns leaves a channel for one trace
    for i, (px, py) in enumerate(((-10.2, -8.2), (-8.6, -8.2), (10.2, -8.2))):
        n = i + 1
        d.part('J%d' % (n + 1), w3, 'SERVO%d' % n, (175 + 32 * i, 50), (px, py, 0, T), **{'1': 'GND', '2': '+5V', '3': 'SERVO%d' % n})

    d.notes += [('MONBAN oyadori board v1 - ESP32-S3-MINI-1-N4R2, MAX98357A, MSM261DCB002 (PDM), USB-C 5 V', 5, 200, 3.0),
                ('GPIO: ' + ', '.join('%s=%s' % (v, k) for k, v in PINMAP.items()), 5, 193, 2.0),
                ('Servo holes (J2-J4): 1 GND (square, bottom), 2 +5V, 3 signal (top). Speaker 8 ohm 1 W on J5. Wires are soldered, not assembled.', 5, 188, 2.0)]
    d.frames += [(5, 115, 140, 185, 'USB-C 5 V in, 3.3 V LDO'), (5, 20, 140, 112, 'ESP32-S3-MINI-1, reset / boot'),
                 (150, 115, 260, 185, 'I2S amplifier and speaker'), (150, 85, 260, 112, 'PDM microphone'),
                 (150, 15, 260, 82, 'Servo outputs')]
    return d


ALLOWED_OPEN = {('U2', 'NC'), ('U3', 'GAIN_SLOT')}

# routing: signal order, and the plane-net pads that route.prewire_oyadori() already ties to a via or another pad
ROUTE_ORDER = ['USB_DN', 'USB_DP', 'CC1', 'CC2', 'I2S_BCLK', 'I2S_WS', 'I2S_DOUT', 'MIC_CLK', 'MIC_DATA', 'AMP_SD',
               'SPK_POS', 'SPK_NEG', 'SERVO1', 'SERVO2', 'SERVO3', 'LED', 'LED_A', 'EN', 'BOOT', '+3V3']
PREWIRED = ({('U3', '3'), ('U3', '11'), ('U3', '15'), ('U3', '17'), ('U2', '1'), ('C1', '1'),
             ('J1', 'A4'), ('J1', 'A9'), ('J1', 'B4'), ('J1', 'B9'), ('C10', '1')}
            | {('MK1', n) for n in ['3@%d' % i for i in range(2, 13)] + ['4']})
STUB_SKIP = ('U1',)
EDGE_PARTS = ('U1', 'J1')                  # may overhang the outline (antenna end, USB-C front)                        # the module's GND pads join the top pour, not their own vias
