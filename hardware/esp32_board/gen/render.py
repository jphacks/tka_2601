"""Quick PNG preview of placement (top and bottom side), to check fit before Fusion."""
from PIL import Image, ImageDraw, ImageFont

import geom

S = 32          # px per mm
M = 40          # margin px


def font(size):
    for p in ('/System/Library/Fonts/Supplemental/Arial.ttf', '/System/Library/Fonts/Helvetica.ttc'):
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            pass
    return ImageFont.load_default()


def render(design, outline, path, keepouts=(), tracks=(), vias=(), title=''):
    xs = [p[0] for p in outline]
    ys = [p[1] for p in outline]
    x0, x1, y0, y1 = min(xs) - 1, max(xs) + 1, min(ys) - 1, max(ys) + 1
    w = int((x1 - x0) * S) + 2 * M
    h = int((y1 - y0) * S) + 2 * M + 30
    im = Image.new('RGB', (w * 2 + 20, h), 'white')
    f = font(14)
    for k, side in enumerate(('top', 'bottom')):
        ox = k * (w + 20)

        def P(x, y, ox=ox, side=side):
            if side == 'bottom':          # view from below: mirror x
                x = x0 + x1 - x
            return ox + M + (x - x0) * S, M + 30 + (y1 - y) * S
        d = ImageDraw.Draw(im, 'RGBA')
        d.text((ox + M, 8), '%s side (%s)' % (side, 'seen from below' if side == 'bottom' else 'seen from above'), fill=(31, 42, 68), font=font(18))
        d.polygon([P(*p) for p in outline], fill=(236, 242, 236), outline=(0, 0, 0))
        for kx0, ky0, kx1, ky1, label in keepouts:
            d.rectangle([min(P(kx0, ky0)[0], P(kx1, ky1)[0]), P(kx0, ky1)[1], max(P(kx0, ky0)[0], P(kx1, ky1)[0]), P(kx0, ky0)[1]],
                        fill=(255, 220, 120, 90), outline=(200, 150, 0))
            d.text(P(kx0 + 0.3, ky1 - 0.3), label, fill=(150, 100, 0), font=f)
        for (ax, ay), (bx, by), width, layer in tracks:
            if (layer == 1 and side == 'top') or (layer == 16 and side == 'bottom') or layer in (2, 15):
                col = {1: (200, 40, 40, 200), 16: (40, 80, 220, 200), 2: (120, 120, 120, 90), 15: (160, 60, 160, 120)}[layer]
                d.line([P(ax, ay), P(bx, by)], fill=col, width=max(1, int(width * S)))
        for vx, vy, vd in vias:
            cx, cy = P(vx, vy)
            r = vd / 2 * S
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(60, 160, 60))
        for part in design.parts.values():
            mine = part.brd[3] == side
            for kind, name, g, s in geom.placed(part):
                if kind == 'smd' and s == side:
                    d.polygon([P(*p) for p in g], fill=(220, 60, 60, 210) if side == 'top' else (60, 90, 230, 210))
                elif kind == 'pad':
                    cx, cy = P(g[0], g[1])
                    r = g[3] / 2 * S
                    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(200, 160, 40))
                    rr = g[2] / 2 * S
                    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill='white')
                elif kind == 'hole':
                    cx, cy = P(g[0], g[1])
                    r = g[2] / 2 * S
                    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill='black')
                elif kind == 'wire' and mine and name in (21, 51):
                    d.line([P(*g[0]), P(*g[1])], fill=(90, 90, 90, 160), width=1)
            if mine:
                a, b, c, e = geom.courtyard(part)
                pa, pb = P(a, b), P(c, e)
                d.rectangle([min(pa[0], pb[0]), min(pa[1], pb[1]), max(pa[0], pb[0]), max(pa[1], pb[1])], outline=(31, 42, 68, 160))
                tx, ty = P(part.brd[0], part.brd[1])
                d.text((tx - 8, ty - 7), part.name, fill=(0, 0, 0), font=f)
    if title:
        ImageDraw.Draw(im).text((M, h - 22), title, fill=(90, 90, 90), font=f)
    im.save(path)
