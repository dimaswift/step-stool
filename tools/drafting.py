"""A small drafting kit: an A2 sheet that collects lines, dimensions, notes and tables and writes SVG.

Sheet coordinates are paper millimetres with y down. A View maps model millimetres (u right, v up) to paper.
"""
import math
from html import escape

FONT = "'IBM Plex Mono', Menlo, 'DejaVu Sans Mono', Consolas, monospace"
CH = 0.6            # glyph advance of a monospace face, as a fraction of the font size
TXT = 3.0           # dimension text size, paper mm


def fmt(v, dec=1):
    r = round(float(v), dec)
    return str(int(round(r))) if abs(r - round(r)) < 1e-9 else f'{r:.{dec}f}'


def deg(v, dec=1):
    return f'{v:.{dec}f}°'


def rrect(cx, cy, w, h, r, n=14):
    """Outline of a rounded rectangle, counter-clockwise from the right side."""
    pts = []
    for qx, qy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + qx * (w / 2 - r) + r * math.cos(a), cy + qy * (h / 2 - r) + r * math.sin(a)))
    return pts


class Sheet:
    W, H = 594.0, 420.0
    STYLES = {
        'frame': 'stroke-width="0.7"',
        'vis': 'stroke-width="0.5" stroke-linecap="round" stroke-linejoin="round"',
        'med': 'stroke-width="0.35" stroke-linecap="round" stroke-linejoin="round"',
        'hid': 'stroke-width="0.25" stroke-dasharray="2.2 1.1"',
        'cen': 'stroke-width="0.18" stroke-dasharray="7 1.3 0.9 1.3"',
        'thin': 'stroke-width="0.18" stroke-linecap="round"',
        'hatch': 'stroke-width="0.13"',
    }

    def __init__(self):
        self.layers = {k: [] for k in self.STYLES}
        self.fills, self.texts, self.raw = [], [], []

    # ---- primitives -------------------------------------------------------------------------
    def line(self, a, b, cls='vis'):
        self.layers[cls].append(f'<path d="M{a[0]:.2f} {a[1]:.2f}L{b[0]:.2f} {b[1]:.2f}"/>')

    def poly(self, pts, cls='vis', close=False):
        d = 'M' + 'L'.join(f'{x:.2f} {y:.2f}' for x, y in pts) + ('Z' if close else '')
        self.layers[cls].append(f'<path d="{d}"/>')

    def circle(self, c, r, cls='vis'):
        self.layers[cls].append(f'<circle cx="{c[0]:.2f}" cy="{c[1]:.2f}" r="{r:.2f}"/>')

    def rect(self, x, y, w, h, cls='thin'):
        self.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], cls, True)

    def text(self, p, s, size=TXT, anchor='middle', rot=0, bold=False):
        t = f' transform="rotate({rot:.1f} {p[0]:.2f} {p[1]:.2f})"' if rot else ''
        b = ' font-weight="600"' if bold else ''
        self.texts.append(f'<text x="{p[0]:.2f}" y="{p[1]:.2f}" font-size="{size}" text-anchor="{anchor}"{t}{b}>{escape(str(s))}</text>')

    def arrow(self, tip, ang, L=2.6, w=0.45):
        """Filled arrowhead with its point at `tip`, pointing along `ang` (radians, y down)."""
        bx, by = tip[0] - L * math.cos(ang), tip[1] - L * math.sin(ang)
        nx, ny = -math.sin(ang) * w, math.cos(ang) * w
        self.fills.append(f'<path d="M{tip[0]:.2f} {tip[1]:.2f}L{bx + nx:.2f} {by + ny:.2f}L{bx - nx:.2f} {by - ny:.2f}Z"/>')

    def dot(self, c, r=0.55):
        self.fills.append(f'<circle cx="{c[0]:.2f}" cy="{c[1]:.2f}" r="{r}"/>')

    # ---- dimensions -------------------------------------------------------------------------
    def dim_h(self, p1, p2, y, text, size=TXT, side=1, gap=1.0, over=1.5, ext=True):
        """Horizontal dimension between the x of p1 and p2, drawn at height y."""
        if ext:
            for p in (p1, p2):
                s = 1 if y > p[1] else -1
                if abs(y - p[1]) > gap:
                    self.line((p[0], p[1] + s * gap), (p[0], y + s * over), 'thin')
        xa, xb = min(p1[0], p2[0]), max(p1[0], p2[0])
        w = len(text) * CH * size
        if xb - xa >= w + 6.5:
            self.line((xa, y), (xb, y), 'thin')
            self.arrow((xa, y), math.pi); self.arrow((xb, y), 0)
            self.text(((xa + xb) / 2, y - 0.9), text, size)
        else:                                   # too narrow: arrows outside, text beside
            self.arrow((xa, y), 0); self.arrow((xb, y), math.pi)
            if side > 0:
                self.line((xa - 5, y), (xb + 6 + w, y), 'thin')
                self.text((xb + 5.5, y - 0.9), text, size, 'start')
            else:
                self.line((xa - 6 - w, y), (xb + 5, y), 'thin')
                self.text((xa - 5.5, y - 0.9), text, size, 'end')

    def dim_v(self, p1, p2, x, text, size=TXT, side=None, gap=1.0, over=1.5, ext=True):
        """Vertical dimension between the y of p1 and p2, drawn at x."""
        if ext:
            for p in (p1, p2):
                s = 1 if x > p[0] else -1
                if abs(x - p[0]) > gap:
                    self.line((p[0] + s * gap, p[1]), (x + s * over, p[1]), 'thin')
        ya, yb = min(p1[1], p2[1]), max(p1[1], p2[1])
        w = len(text) * CH * size
        if side is None:
            side = 1 if x > (p1[0] + p2[0]) / 2 else -1
        if yb - ya >= w + 6.5:
            self.line((x, ya), (x, yb), 'thin')
            self.arrow((x, ya), -math.pi / 2); self.arrow((x, yb), math.pi / 2)
            self.text((x - 0.9, (ya + yb) / 2), text, size, rot=-90)
        else:
            self.line((x, ya - 5), (x, yb + 5), 'thin')
            self.arrow((x, ya), math.pi / 2); self.arrow((x, yb), -math.pi / 2)
            if side > 0:
                self.text((x + 1.6, (ya + yb) / 2 + size * 0.36), text, size, 'start')
            else:
                self.text((x - 1.6, (ya + yb) / 2 + size * 0.36), text, size, 'end')

    def pt(self, c, r, a):
        """Point at radius r and angle a (degrees, counter-clockwise as seen on paper)."""
        return (c[0] + r * math.cos(math.radians(a)), c[1] - r * math.sin(math.radians(a)))

    def arc(self, c, r, a0, a1, cls='thin', n=None):
        n = n or max(6, int(abs(a1 - a0) / 3))
        self.poly([self.pt(c, r, a0 + (a1 - a0) * i / n) for i in range(n + 1)], cls)

    def dim_ang(self, c, a0, a1, r, text, size=TXT, tr=None, ta=None, anchor='middle'):
        """Angle dimension: an arc of radius r about c from a0 to a1 (degrees, CCW on paper)."""
        a0, a1 = min(a0, a1), max(a0, a1)
        span = math.radians(a1 - a0) * r

        def along(a, sign):                      # paper direction of travel along the arc at angle a
            t = math.radians(a)
            return math.atan2(-sign * math.cos(t), -sign * math.sin(t))
        if span >= 8:
            self.arc(c, r, a0, a1)
            self.arrow(self.pt(c, r, a0), along(a0, -1))
            self.arrow(self.pt(c, r, a1), along(a1, 1))
        else:
            e = math.degrees(5.0 / r)
            self.arc(c, r, a0 - e, a1 + e)
            self.arrow(self.pt(c, r, a0), along(a0, 1))
            self.arrow(self.pt(c, r, a1), along(a1, -1))
        p = self.pt(c, tr if tr is not None else r + 3.4, ta if ta is not None else (a0 + a1) / 2)
        self.text((p[0], p[1] + size * 0.36), text, size, anchor)

    def leader(self, tip, knee, text, size=TXT, side=None, shelf=2.5, arrow=True):
        side = side if side is not None else (1 if knee[0] >= tip[0] else -1)
        self.line(tip, knee, 'thin')
        self.line(knee, (knee[0] + side * shelf, knee[1]), 'thin')
        if arrow:
            self.arrow(tip, math.atan2(tip[1] - knee[1], tip[0] - knee[0]))
        else:
            self.dot(tip)
        lines = text.split('\n')
        for i, ln in enumerate(lines):
            self.text((knee[0] + side * (shelf + 1), knee[1] + size * 0.36 + i * size * 1.25), ln, size,
                      'start' if side > 0 else 'end')

    def balloon(self, target, centre, n, r=4.2):
        d = math.hypot(centre[0] - target[0], centre[1] - target[1])
        e = (centre[0] - (centre[0] - target[0]) * r / d, centre[1] - (centre[1] - target[1]) * r / d)
        self.line(target, e, 'thin'); self.dot(target, 0.7)
        self.circle(centre, r, 'med')
        self.text((centre[0], centre[1] + 1.35), str(n), 3.8, bold=True)

    def hatch(self, polys, spacing=2.2, ang=45):
        """Hatch the area inside the closed polygons (even-odd) with thin lines."""
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        rot = [[(x * ca + y * sa, -x * sa + y * ca) for x, y in p] for p in polys]
        ys = [y for p in rot for _, y in p]
        y = math.floor(min(ys) / spacing) * spacing + spacing / 2
        while y < max(ys):
            xs = []
            for p in rot:
                for (x1, y1), (x2, y2) in zip(p, p[1:] + p[:1]):
                    if (y1 <= y < y2) or (y2 <= y < y1):
                        xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for xa, xb in zip(xs[0::2], xs[1::2]):
                self.line((xa * ca - y * sa, xa * sa + y * ca), (xb * ca - y * sa, xb * sa + y * ca), 'hatch')
            y += spacing

    # ---- tables, notes, frame -----------------------------------------------------------------
    def table(self, x, y, widths, rows, row_h=6.0, size=2.6, aligns=None, title=None, head=True):
        if title:
            self.text((x, y - 2), title, 3.2, 'start', bold=True)
        W = sum(widths)
        self.rect(x, y, W, row_h * len(rows), 'med')
        for i in range(1, len(rows)):
            self.line((x, y + i * row_h), (x + W, y + i * row_h), 'med' if (head and i == 1) else 'thin')
        cx = x
        for w in widths[:-1]:
            cx += w
            self.line((cx, y), (cx, y + row_h * len(rows)), 'thin')
        for i, row in enumerate(rows):
            cx = x
            for j, cell in enumerate(row):
                al = (aligns[j] if aligns else 'l') if not (head and i == 0) else 'c'
                ty = y + i * row_h + row_h / 2 + size * 0.36
                if al == 'c': self.text((cx + widths[j] / 2, ty), cell, size, bold=(head and i == 0))
                elif al == 'r': self.text((cx + widths[j] - 1.5, ty), cell, size, 'end')
                else: self.text((cx + 1.5, ty), cell, size, 'start')
                cx += widths[j]
        return y + row_h * len(rows)

    def notes(self, x, y, title, lines, size=2.6, lead=4.3):
        self.text((x, y), title, 3.2, 'start', bold=True)
        for i, ln in enumerate(lines):
            self.text((x, y + 6 + i * lead), ln, size, 'start')
        return y + 6 + len(lines) * lead

    def view_title(self, p, title, sub=None):
        self.text(p, title, 3.6, bold=True)
        w = len(title) * CH * 3.6
        self.line((p[0] - w / 2, p[1] + 1.4), (p[0] + w / 2, p[1] + 1.4), 'med')
        if sub:
            self.text((p[0], p[1] + 6), sub, 2.8)

    def frame(self, title, part, number, sheet_no, total, scale, date, extra=None):
        self.rect(20, 10, 564, 400, 'frame')
        for a, b in (((297, 5), (297, 14)), ((297, 406), (297, 415)), ((15, 210), (24, 210)), ((580, 210), (589, 210))):
            self.line(a, b, 'med')
        self.text((30, 22), extra or '', 4.2, 'start', bold=True)
        x0, y0, w, h = 404, 362, 180, 48
        self.rect(x0, y0, w, h, 'frame')
        for yy in (y0 + 12, y0 + 24, y0 + 36):
            self.line((x0 + 62, yy), (x0 + w, yy), 'thin')
        self.line((x0 + 62, y0), (x0 + 62, y0 + h), 'med')
        for xx, ya, yb in ((x0 + 122, y0 + 24, y0 + h), (x0 + 152, y0 + 24, y0 + h), (x0 + 122, y0 + 12, y0 + 24)):
            self.line((xx, ya), (xx, yb), 'thin')

        def cell(x, y, label, value, vs=3.6, bold=False):
            self.text((x + 1.5, y + 3.2), label, 1.9, 'start')
            self.text((x + 1.5, y + 9.6), value, vs, 'start', bold=bold)
        cell(x0 + 62, y0, 'TITLE', title, 5.2, True)
        cell(x0 + 62, y0 + 12, 'PART', part, 3.4)
        cell(x0 + 122, y0 + 12, 'MATERIAL', 'European oak, oiled', 2.7)
        cell(x0 + 62, y0 + 24, 'DRAWING NO.', number, 3.6, True)
        cell(x0 + 122, y0 + 24, 'SCALE', scale)
        cell(x0 + 152, y0 + 24, 'SHEET', f'{sheet_no} OF {total}')
        cell(x0 + 62, y0 + 36, 'DATE', date, 3.2)
        cell(x0 + 122, y0 + 36, 'REV', 'B', 3.4)
        cell(x0 + 152, y0 + 36, 'SIZE', 'A2', 3.4)
        self.text((x0 + 2, y0 + 4), 'UNLESS OTHERWISE STATED', 2.0, 'start', bold=True)
        for i, ln in enumerate(['Dimensions in millimetres', 'Linear            ±0.5', 'Angles            ±0.5°',
                                'Turned diameters  ±0.2', 'Unspecified arrises R1', 'Do not scale drawing']):
            self.text((x0 + 2, y0 + 8.5 + i * 3.6), ln, 2.2, 'start')
        # first-angle projection symbol
        sx, sy = x0 + 40, y0 + 40
        self.poly([(sx - 7, sy - 2.2), (sx + 1, sy - 4), (sx + 1, sy + 4), (sx - 7, sy + 2.2)], 'med', True)
        self.circle((sx + 9, sy), 4, 'med'); self.circle((sx + 9, sy), 2.2, 'med')
        self.line((sx - 9, sy), (sx + 3, sy), 'cen'); self.line((sx + 4, sy), (sx + 14, sy), 'cen')
        self.line((sx + 9, sy - 5), (sx + 9, sy + 5), 'cen')
        self.text((x0 + 2, y0 + 33.5), 'FIRST ANGLE', 2.0, 'start')
        self.text((x0 + 2, y0 + 36.5), 'PROJECTION', 2.0, 'start')

    # ---- output -----------------------------------------------------------------------------
    def svg(self):
        o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="594mm" height="420mm" viewBox="0 0 594 420" '
             f'fill="none" stroke="#000">',
             '<rect class="paper" width="594" height="420" fill="#fff" stroke="none"/>']
        o += self.raw
        for k, attrs in self.STYLES.items():
            if self.layers[k]:
                o.append(f'<g {attrs}>' + ''.join(self.layers[k]) + '</g>')
        o.append('<g fill="#000" stroke="none">' + ''.join(self.fills) + '</g>')
        o.append(f'<g fill="#000" stroke="none" font-family="{FONT}" xml:space="preserve" style="white-space:pre">' + ''.join(self.texts) + '</g>')
        o.append('</svg>')
        return '\n'.join(o)


class View:
    """Maps model mm (u right, v up) to paper: origin (ox, oy), scale k = paper / model."""

    def __init__(self, sheet, ox, oy, k, fx=1, fy=1):
        self.sh, self.ox, self.oy, self.k, self.fx, self.fy = sheet, ox, oy, k, fx, fy

    def P(self, u, v):
        return (self.ox + self.fx * u * self.k, self.oy - self.fy * v * self.k)

    def line(self, a, b, cls='vis'):
        self.sh.line(self.P(*a), self.P(*b), cls)

    def poly(self, pts, cls='vis', close=False):
        self.sh.poly([self.P(*p) for p in pts], cls, close)

    def circle(self, c, r, cls='vis'):
        self.sh.circle(self.P(*c), r * self.k, cls)

    def ellipse(self, c, a, b, rot=0, cls='vis', t0=0, t1=360, n=72):
        cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        pts = []
        for i in range(n + 1):
            t = math.radians(t0 + (t1 - t0) * i / n)
            x, y = a * math.cos(t), b * math.sin(t)
            pts.append((c[0] + x * cr - y * sr, c[1] + x * sr + y * cr))
        self.poly(pts, cls)

    def cross(self, c, r, cls='cen'):
        self.line((c[0] - r, c[1]), (c[0] + r, c[1]), cls)
        self.line((c[0], c[1] - r), (c[0], c[1] + r), cls)

    def dim_h(self, a, b, y, text=None, **kw):
        self.sh.dim_h(self.P(*a), self.P(*b), y, text if text is not None else fmt(abs(a[0] - b[0])), **kw)

    def dim_v(self, a, b, x, text=None, **kw):
        self.sh.dim_v(self.P(*a), self.P(*b), x, text if text is not None else fmt(abs(a[1] - b[1])), **kw)
