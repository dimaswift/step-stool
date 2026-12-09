#!/usr/bin/env python3
"""Generate the production drawing set (4 x A2) for the oak step stool.

    python3 tools/make_drawings.py

Writes cad/drawings/sheet-N-*.svg and the copies the viewer loads from docs/assets/sheet-N.svg.
With rsvg-convert on the PATH it also writes PNG previews and the 4-page cad/blueprint.pdf.
The assembly views are SolidCraft's hidden-line projections of the model (tools/assembly-views.json);
every dimension comes from tools/stool_geometry.py, which holds the model's numbers.
"""
import json, math, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drafting import Sheet, View, fmt, deg, rrect, CH
import stool_geometry as G
from stool_geometry import SEAT, STEP, FRONT, BACK, RAIL_FRONT, RAIL_SIDE, TENON_D

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE = '2026-12-09'
TOTAL = 4
VIEWS = json.load(open(os.path.join(ROOT, 'tools', 'assembly-views.json')))


def place(sh, name, dx, dy):
    sh.raw.append(f'<g transform="translate({dx:.3f} {dy:.3f})" stroke-width="0.5" stroke-linecap="round">'
                  + ''.join(f'<path d="{d}"/>' for d in VIEWS[name]) + '</g>')


# =============================================================================================
def sheet1():
    sh = Sheet()
    sh.frame('STEP STOOL', 'General assembly', 'SS-440-01', 1, TOTAL, '1:3', DATE, 'GENERAL ASSEMBLY')
    k = 1 / 3
    F = View(sh, 128, 200, k)             # front: u = X, v = Z
    S = View(sh, 318, 200, k, fx=-1)      # left side: u = Y (front of the stool to the right), v = Z
    T = View(sh, 128, 304, k)             # top: u = X, v = Y
    place(sh, 'front', 128 - 150, 200 - 203.3333)
    place(sh, 'side', 318 - 324.923, 200 - 203.3333)
    place(sh, 'top', 128 - 150, 304 - 297.923)
    place(sh, 'iso', 497 - 498, 100 - 152)

    fx, fyf, fyb = FRONT.foot[0], FRONT.foot[1], BACK.foot[1]
    tx, ty = FRONT.top[0], 90.0
    wx = 216.5                             # half overall width across the feet
    yf, yb = -229.22, 168.76               # overall depth across the feet

    # ---- front view ----
    F.line((0, -8), (0, 452), 'cen')
    for s in (-1, 1):
        F.line((s * (fx + 3), -20), (s * (tx - 1.5), 450), 'cen')
    F.line((-195, RAIL_FRONT['z']), (195, RAIL_FRONT['z']), 'cen')
    F.dim_h((-tx, 440), (tx, 440), 45, fmt(2 * tx))
    F.dim_h((-180, 440), (180, 440), 37)
    F.dim_h((-fx, 0), (fx, 0), 210, fmt(2 * fx))
    F.dim_h((-wx, 0), (wx, 0), 218, '433')
    F.dim_v((-wx, 0), (-180, 440), 34, '440')
    F.dim_v((-wx, 0), (-165, 235), 42, '235')
    F.dim_v((180, 410), (180, 440), 212, '30')
    F.dim_v((165, 209), (165, 235), 220, '26')
    F.dim_v((wx, 0), (195, RAIL_FRONT['z']), 212, '199')
    # splay
    c = F.P(-fx, 0)
    sh.line(c, (c[0], c[1] - 52), 'cen')
    sh.dim_ang(c, 90 - FRONT.splay, 90, 46, deg(FRONT.splay), ta=97, tr=47, anchor='end')
    sh.balloon(F.P(-70, 428), (95, 70 - 46), 1)
    sh.balloon(F.P(75, 226), (172, 100), 2)
    sh.balloon(F.P(-45, 196), (100, 158), 5)
    sh.view_title((128, 232), 'FRONT VIEW', '1:3')

    # ---- side view ----
    S.line((0, -8), (0, 452), 'cen')
    for leg in (FRONT, BACK):
        a, b = leg.foot, leg.top
        d = (b - a) / 440
        S.line((a[1] - d[1] * 20, -20), (a[1] + d[1] * 450, 450), 'cen')
    S.line((-185, RAIL_SIDE['z']), (150, RAIL_SIDE['z']), 'cen')
    S.dim_h((-ty, 440), (ty, 440), 45, '180')
    S.dim_h((-130, 440), (130, 440), 37, '260')
    S.dim_h((fyf, 0), (0, -8), 210, fmt(-fyf))
    S.dim_h((0, -8), (fyb, 0), 210, fmt(fyb))
    S.dim_h((yf, 0), (yb, 0), 218, '398')
    S.dim_v((yb, 0), (150, RAIL_SIDE['z']), 250, '170')
    S.dim_h((-217, 235), (-107, 235), 106, '110')
    S.dim_h((-130, 410), (-217, 235), 98, '87')
    c = S.P(fyf, 0)
    sh.line(c, (c[0], c[1] - 52), 'cen')
    sh.dim_ang(c, 90, 90 + FRONT.rake, 46, deg(FRONT.rake), ta=80, tr=48, anchor='start')
    c = S.P(fyb, 0)
    sh.line(c, (c[0], c[1] - 52), 'cen')
    sh.dim_ang(c, 90 - BACK.rake, 90, 46, deg(BACK.rake), ta=98, tr=47, anchor='end')
    sh.balloon(S.P(-128, 310), (392, 74), 3)
    sh.balloon(S.P(118, 250), (252, 100), 4)
    sh.balloon(S.P(30, 170), (322, 120), 6)
    sh.text((S.P(yb, 0)[0], 226), 'BACK', 2.4, 'start')
    sh.text((S.P(yf, 0)[0], 226), 'FRONT', 2.4, 'end')
    sh.view_title((328, 232), 'VIEW FROM LEFT', '1:3')

    # ---- top view ----
    T.line((0, 185), (0, -245), 'cen')
    T.line((-235, 0), (235, 0), 'cen')
    T.dim_h((-165, -217), (165, -217), 390, '330')
    T.dim_v((-180, -130), (-180, 130), 42, '260')
    T.dim_v((180, -130), (165, -217), 214, '87')
    sh.view_title((128, 398), 'VIEW FROM ABOVE', '1:3')
    sh.view_title((497, 188), 'ISOMETRIC VIEW', '1:4')

    # ---- parts list ----
    rows = [['ITEM', 'QTY', 'PART', 'FINISHED SIZE', 'SAWN BLANK', 'SHEET'],
            ['1', '1', 'Seat', '360 × 260 × 30', '375 × 270 × 34', '2'],
            ['2', '1', 'Step', '330 × 110 × 26', '345 × 120 × 30', '3'],
            ['3', '2', 'Front leg (1 RH + 1 LH)', f'Ø30 × {FRONT.overall:.0f}', '34 × 34 × 490', '4'],
            ['4', '2', 'Back leg (1 RH + 1 LH)', f'Ø30 × {BACK.overall:.0f}', '34 × 34 × 475', '4'],
            ['5', '1', 'Front rail', 'Ø20 × 347', '24 × 24 × 365', '3'],
            ['6', '2', 'Side rail', 'Ø22 × 297', '26 × 26 × 315', '3'],
            ['7', '4', 'Wedge', '18 × 22 × 3', 'oak offcut', '3'],
            ['8', '2', 'Wood screw, countersunk', 'Ø4 × 40', 'steel, zinc plated', '–']]
    sh.table(406, 208, [10, 9, 54, 38, 45, 16], rows, 6.2, 2.6, ['c', 'c', 'l', 'l', 'l', 'c'], 'PARTS LIST')

    rows = [['LEG', 'SPLAY (FRONT VIEW)', 'RAKE (SIDE VIEW)', 'TRUE TILT', 'SIGHT LINE', 'AXIS FLOOR–SEAT TOP'],
            ['Front (3)', deg(FRONT.splay), deg(FRONT.rake), deg(FRONT.tilt), deg(FRONT.sight), f'{FRONT.length:.1f}'],
            ['Back (4)', deg(BACK.splay), deg(BACK.rake), deg(BACK.tilt), deg(BACK.sight), f'{BACK.length:.1f}']]
    sh.table(406, 278, [20, 34, 32, 22, 22, 42], rows, 6.2, 2.3, ['l', 'c', 'c', 'c', 'c', 'c'], 'LEG AXES')
    sh.notes(406, 299, '', [
        'True tilt: angle between the leg axis and the vertical.',
        'Sight line: angle in plan between the leg axis and the long centre line',
        'of the seat. All legs lean outwards towards the corners.'], 2.3, 3.6)

    sh.notes(246, 252, 'NOTES', [
        ' 1. All dimensions in millimetres. Overall 433 wide × 398 deep × 440 high,',
        '    measured across the feet.',
        ' 2. Material: European oak, kiln dried to 8–10 % moisture content, free of',
        '    sapwood, shakes and dead knots. Mass about 3.5 kg.',
        ' 3. Seat (1) and step (2): edge-glued full-length staves 40–70 wide,',
        '    grain along the long dimension.',
        ' 4. Legs (3, 4) and rails (5, 6): straight-grained turning stock,',
        '    slope of grain no steeper than 1 in 15.',
        ' 5. Legs: Ø18 through tenons in the seat, glued and wedged. Kerfs and',
        '    wedges (7) run across the seat grain. Trim and sand flush.',
        ' 6. Rails: glued into blind mortises drilled to the leg centre line.',
        '    Rail axes are horizontal: front rail 199, side rails 170 above floor.',
        ' 7. Step: coped to the front legs and bearing on the front rail. Glue the',
        '    copes; fix with 2 screws (8) up through the front rail, 100 either',
        '    side of centre.',
        ' 8. Adhesive: PVA to EN 204 class D3.',
        ' 9. After assembly level the feet: the stool must stand on a flat surface',
        '    without rocking, gap under any foot 0.5 max.',
        '10. Finish: sand to P180, end grain to P240, break all arrises.',
        '    Two coats of clear matt hardwax oil.',
        '11. Left-hand legs are mirror images of the right-hand legs drawn.'], 2.5, 4.05)
    return sh


# =============================================================================================
def edge_profile(half, T, r_bot, r_top, n=12):
    """Edge of a board at u = +half: (u, v) from the bottom flat up to the top flat."""
    pts = [(half - r_bot + r_bot * math.cos(math.radians(-90 + 90 * i / n)),
            r_bot + r_bot * math.sin(math.radians(-90 + 90 * i / n))) for i in range(n + 1)]
    pts += [(half - r_top + r_top * math.cos(math.radians(90 * i / n)),
             T - r_top + r_top * math.sin(math.radians(90 * i / n))) for i in range(n + 1)]
    return pts


def board_outline(half, T, r_bot, r_top):
    right = edge_profile(half, T, r_bot, r_top)
    return right + [(-u, v) for u, v in reversed(right)]


def sheet2():
    sh = Sheet()
    sh.frame('STEP STOOL', 'Item 1 – Seat', 'SS-440-02', 2, TOTAL, 'AS SHOWN', DATE, 'ITEM 1 – SEAT – 1 OFF')
    L, W, T = SEAT['L'], SEAT['W'], SEAT['T']
    holes = G.seat_holes()

    # ---- front view ----
    E = View(sh, 150, 70, 0.5)
    E.poly(board_outline(L / 2, T, SEAT['r_bot'], SEAT['r_top']), 'vis', True)
    hw = TENON_D / 2 / math.cos(math.radians(FRONT.splay))
    for sx in (-1, 1):
        t, b = FRONT.top[0], FRONT.at_z(SEAT['z0'])[0]
        for o in (-hw, hw):
            E.line((sx * (t + o), T), (sx * (b + o), 0), 'hid')
        E.line((sx * (t - (b - t) * 0.3), T * 1.3), (sx * (b + (b - t) * 0.3), -T * 0.3), 'cen')
    E.line((0, -6), (0, T + 6), 'cen')
    E.dim_v((L / 2, 0), (L / 2, T), 252, '30')
    sh.view_title((150, 40), 'FRONT VIEW', '1:2')

    # ---- plan ----
    Pv = View(sh, 150, 172, 0.5)
    Pv.poly(rrect(0, 0, L, W, SEAT['rc']), 'vis', True)
    Pv.poly(rrect(0, 0, SEAT['slot_l'], SEAT['slot_w'], SEAT['slot_w'] / 2), 'vis', True)
    Pv.line((-L / 2 - 16, 0), (L / 2 + 16, 0), 'cen')
    Pv.line((0, -W / 2 - 8), (0, W / 2 + 8), 'cen')
    for h in holes:
        leg, sx = h['leg'], h['sx']
        sy = -1 if leg is FRONT else 1
        d = (sx * math.cos(math.radians(leg.sight)), sy * math.sin(math.radians(leg.sight)))
        rot = math.degrees(math.atan2(d[1], d[0]))
        a = TENON_D / 2 / math.cos(math.radians(leg.tilt))
        Pv.ellipse(h['top'], a, TENON_D / 2, rot, 'vis')
        Pv.ellipse(h['bot'], a, TENON_D / 2, rot, 'hid')
        c = h['top']
        Pv.line((c[0] - d[0] * 26, c[1] - d[1] * 26), (c[0] + d[0] * 62, c[1] + d[1] * 62), 'cen')
        Pv.line((c[0], c[1] - 15), (c[0], c[1] + 15), 'med')            # wedge line, across the grain
        sh.text(Pv.P(c[0] - sx * 4, c[1] + (17 if sy > 0 else -24)), h['name'], 3.0, 'end' if sx > 0 else 'start', bold=True)
    # sight line angles, right-hand holes
    for h, a0, a1, ta in ((holes[0], -FRONT.sight, 0, -20), (holes[2], 0, BACK.sight, 16)):
        c = Pv.P(*h['top'])
        sh.line(c, (c[0] + 36, c[1]), 'cen')
        sh.dim_ang(c, a0, a1, 24, deg(h['leg'].sight), ta=ta, tr=26.5, anchor='start')
    for h, ch in ((holes[0], 'B'), (holes[2], 'C')):
        leg, c = h['leg'], h['top']
        sy = -1 if leg is FRONT else 1
        d = (math.cos(math.radians(leg.sight)), sy * math.sin(math.radians(leg.sight)))
        for t in (-32, 68):
            sh.text(Pv.P(c[0] + d[0] * t, c[1] + d[1] * t + (0 if t > 0 else 0)), ch, 3.6, bold=True)
    # section line A-A
    for ya, yb in ((92, 86), (258, 264)):
        sh.line((150, ya), (150, yb), 'frame')
        sh.line((150, yb), (142, yb), 'med'); sh.arrow((142, yb), math.pi)
        sh.text((153, (ya + yb) / 2 + 1.3), 'A', 3.6, 'start', bold=True)
    tx, ty = FRONT.top[0], 90.0
    Pv.dim_h((-tx, ty), (tx, ty), 99, fmt(2 * tx))
    Pv.dim_h((-L / 2, -W / 2), (L / 2, -W / 2), 252, '360')
    Pv.dim_v((-L / 2, -W / 2), (-L / 2, W / 2), 44, '260')
    Pv.dim_v((tx, -ty), (tx, ty), 266, '180')
    Pv.dim_h((-55, -12), (55, -12), 188, '110')
    Pv.dim_v((43, -12), (43, 12), 186, '24')
    sh.leader(Pv.P(-51.5, 8.5), (113, 153), 'SLOT 110 × 24 THROUGH\nFULL-RADIUS ENDS (R12)\nR4 ON BOTH ARRISES', 2.6, -1)
    sh.leader(Pv.P(-169.75, 119.75), (55, 100), '4× R35', 3.0, -1)
    sh.leader(Pv.P(-138 + 6.5, 90 - 6.5), (99, 141), '4× Ø18 THROUGH, INCLINED\nSEE DRILLING TABLE', 2.6, 1)
    sh.leader(Pv.P(-138, -90 - 14), (97, 229), 'WEDGE LINE ACROSS GRAIN', 2.6, 1)
    g0, g1 = (104, 204), (140, 204)
    sh.line(g0, g1, 'med'); sh.arrow(g0, math.pi); sh.arrow(g1, 0)
    sh.text((122, 202.6), 'GRAIN', 2.6)
    sh.view_title((150, 276), 'VIEW FROM ABOVE', '1:2')
    sh.text((172, 243), 'FRONT EDGE', 2.3, 'start')

    # ---- section A-A, full size ----
    A = View(sh, 432, 82, 1.0)
    right = [(12 + 4 + 4 * math.cos(math.radians(a)), 4 + 4 * math.sin(math.radians(a))) for a in range(-90, -181, -10)]
    right += [(12 + 4 + 4 * math.cos(math.radians(a)), T - 4 + 4 * math.sin(math.radians(a))) for a in range(180, 89, -10)]
    right += list(reversed(edge_profile(W / 2, T, SEAT['r_bot'], SEAT['r_top'])))
    for sgn in (1, -1):
        poly = [(sgn * u, v) for u, v in right]
        A.poly(poly, 'vis', True)
        sh.hatch([[A.P(*q) for q in poly]], 2.4, 45 if sgn > 0 else 45)
    A.line((-16, T), (16, T), 'med'); A.line((-16, 0), (16, 0), 'med')
    A.line((0, -8), (0, T + 8), 'cen')
    A.dim_h((-W / 2, 0), (W / 2, 0), 96, '260')
    A.dim_h((-12, T - 4), (12, T - 4), 43, '24')
    A.dim_v((W / 2, 0), (W / 2, T), 572, '30')
    A.dim_v((-W / 2, 18), (-W / 2, 24), 293, '6')
    sh.leader(A.P(W / 2 - 6 + 6 * 0.7071, T - 6 + 6 * 0.7071), (553, 40), 'R6 TOP ARRIS', 2.6, -1)
    sh.leader(A.P(W / 2 - 18 + 18 * 0.7071, 18 - 18 * 0.7071), (548, 103), 'R18 UNDERSIDE ARRIS', 2.6, -1)
    sh.leader(A.P(12 + 4 - 4 * 0.7071, T - 4 + 4 * 0.7071), (462, 40), 'R4', 2.6, 1)
    sh.view_title((432, 114), 'SECTION A–A', '1:1')
    sh.text((304, 89.5), 'FRONT', 2.3, 'start'); sh.text((560, 89.5), 'BACK', 2.3, 'end')

    # ---- sections along the sight lines ----
    for ch, leg, cx in (('B', FRONT, 338), ('C', BACK, 478)):
        V = View(sh, cx, 196, 1.0)
        tT = math.tan(math.radians(leg.tilt))
        off, hw2 = T * tT, TENON_D / 2 / math.cos(math.radians(leg.tilt))
        lp = [(-30, 0), (off - hw2, 0), (-hw2, T), (-30, T)]
        rp = [(off + hw2, 0), (44, 0), (44, T), (hw2, T)]
        for poly in (lp, rp):
            sh.hatch([[V.P(*q) for q in poly]], 2.4, 45)
        V.line((-30, 0), (off - hw2, 0)); V.line((-30, T), (-hw2, T)); V.line((-hw2, T), (off - hw2, 0))
        V.line((off + hw2, 0), (44, 0)); V.line((hw2, T), (44, T)); V.line((hw2, T), (off + hw2, 0))
        for u in (-30, 44):
            V.poly([(u, -3), (u, 10), (u - 1.5, 13), (u + 1.5, 17), (u, 20), (u, T + 3)], 'thin')
        V.line((off + 10 * tT, -10), (-36 * tT, T + 36), 'cen')
        V.line((0, T - 8), (0, T + 36), 'cen')
        c = V.P(0, T)
        sh.dim_ang(c, 90, 90 + leg.tilt, 30, deg(leg.tilt))
        V.dim_h((0, 0), (off, 0), 208, fmt(off))
        V.line((0, 0), (0, -3), 'thin')
        sh.leader(V.P(off * 0.4 + hw2, T * 0.6), (cx + 26, 150), 'Ø18 +0.1/0', 2.6, 1)
        sh.text((cx - 29, 163), 'TOP FACE', 2.2, 'start')
        sh.text((cx + 44, 201.5), 'TO CORNER', 2.2, 'end')
        sh.view_title((cx + 6, 224), f'SECTION {ch}–{ch}', f'1:1 – on sight line of {"M1" if leg is FRONT else "M3"}')

    # ---- drilling table ----
    rows = [['HOLE', 'X', 'Y', 'Ø', 'TILT', 'SIGHT LINE', 'EXIT X', 'EXIT Y']]
    for h in holes:
        rows.append([h['name'], f"{h['top'][0]:+.1f}", f"{h['top'][1]:+.1f}", '18 +0.1/0', deg(h['leg'].tilt),
                     deg(h['leg'].sight), f"{h['bot'][0]:+.1f}", f"{h['bot'][1]:+.1f}"])
    sh.table(300, 252, [16, 22, 22, 30, 22, 28, 24, 24], rows, 6.2, 2.6, ['c'] * 8, 'DRILLING TABLE – SEAT MORTISES')
    sh.notes(300, 290, '', [
        'X, Y: hole centre on the TOP face, from the seat centre (X right, Y to the back).',
        'EXIT X, Y: hole centre on the underside (for checking).',
        'TILT: angle between the hole axis and the normal to the top face.',
        'SIGHT LINE: angle in plan between the hole axis and the long centre line.',
        'Every hole leans outwards, towards its corner, as it goes down.'], 2.4, 3.8)

    sh.notes(34, 304, 'NOTES', [
        '1. Blank: edge-glued oak staves 40–70 wide, grain parallel to the 360 dimension,',
        '   growth rings alternated. Plane to 30 finished thickness.',
        '2. The top face is the datum for all hole positions. Holes symmetrical about',
        '   both centre lines.',
        '3. Mortises M1–M4: drill Ø18 +0.1/0 from the top face, tilted along the sight',
        '   line, on a backing board to prevent break-out on the underside.',
        '4. Slot: rout 110 × 24 through, centred; round both arrises R4.',
        '5. Outline: corners R35. Round the top arris R6 and the underside arris R18',
        '   all round, leaving a 6 flat on the edge.',
        '6. After the legs are wedged: trim tenons and wedges, sand the top face flush.'], 2.5, 4.05)
    return sh


# =============================================================================================
def cope_curves():
    """The cope the front right leg cuts in the step end: branches of (x, y_lo, y_hi, z)."""
    r, x1, z0, z1 = STEP['r_edge'], STEP['L'] / 2, STEP['z0'], STEP['z1']
    upper = [(x, z1) for x in np.arange(150, x1 - r + 1e-9, 0.25)]
    upper += [(x1 - r + r * math.sin(a), z1 - r + r * math.cos(a)) for a in np.linspace(0, math.pi / 2, 40)[1:]]
    lower = [(x1, z) for z in np.linspace(z1 - r, z0 + r, 9)[1:]]
    lower += [(x1 - r + r * math.cos(a), z0 + r - r * math.sin(a)) for a in np.linspace(0, math.pi / 2, 40)[1:]]
    lower += [(x, z0) for x in np.arange(x1 - r - 0.25, 150, -0.25)]
    out = []
    for branch in (upper, lower):
        pts = []
        for x, z in branch:
            sp = G.cope_span(z, x)
            if sp:
                pts.append((x, sp[0], sp[1], z))
        out.append(pts)
    return out


def sheet3():
    sh = Sheet()
    sh.frame('STEP STOOL', 'Items 2, 5, 6, 7', 'SS-440-03', 3, TOTAL, 'AS SHOWN', DATE,
             'ITEM 2 – STEP – 1 OFF')
    L, W, T, cy, rc, re = STEP['L'], STEP['W'], STEP['T'], STEP['cy'], STEP['rc'], STEP['r_edge']
    upper, lower = cope_curves()
    flat = [q for q in upper[-1:] + lower if abs(q[0] - L / 2) < 1e-6]
    ga, gb = max(q[1] for q in flat) - cy, min(q[2] for q in flat) - cy       # gap in the end outline
    mid = G.cope_span(222, 165)
    ax_t, ax_m, ax_b = FRONT.at_z(STEP['z1']), FRONT.at_z(222), FRONT.at_z(STEP['z0'])
    reach = min(q[0] for q in upper + lower)
    ry = RAIL_FRONT['y'] - cy                                                 # front rail axis, step-local

    def plan(V, both=True, pilots=True):
        pts = rrect(0, 0, L, W, rc)
        n = len(pts) // 4
        V.poly(pts[:2 * n], 'vis'); V.poly(pts[2 * n:], 'vis')
        for sx in ((1, -1) if both else (1,)):
            for a, b in ((-(W / 2 - rc), ga), (gb, W / 2 - rc)):
                V.line((sx * L / 2, a), (sx * L / 2, b))
            for br in (upper, lower):
                V.poly([(sx * q[0], q[1] - cy) for q in reversed(br)] + [(sx * q[0], q[2] - cy) for q in br], 'med')
        if not both:
            V.line((-L / 2, -(W / 2 - rc)), (-L / 2, W / 2 - rc))
        if pilots:
            for sx in (-1, 1):
                V.circle((sx * G.SCREW_X, ry), 1.25, 'hid'); V.cross((sx * G.SCREW_X, ry), 6)

    # ---- front view ----
    E = View(sh, 140, 66, 0.5)
    E.poly(board_outline(L / 2, T, re, re), 'vis', True)
    E.line((0, -6), (0, T + 6), 'cen')
    for sx in (-1, 1):
        E.line((sx * (ax_b[0] + 4.4), -30), (sx * (ax_t[0] - 4.4), T + 30), 'cen')
        for o in (-1.25, 1.25):
            E.line((sx * G.SCREW_X + o, 0), (sx * G.SCREW_X + o, 15), 'hid')
    E.dim_v((L / 2, 0), (L / 2, T), 234, '26')
    sh.leader(E.P(-L / 2 + re - re * 0.7071, T - re + re * 0.7071), (48, 44), 'R11 ALL ARRISES', 2.6, -1)
    sh.view_title((140, 36), 'FRONT VIEW', '1:2')

    # ---- plan ----
    Pv = View(sh, 140, 132, 0.5)
    plan(Pv)
    Pv.line((-L / 2 - 14, 0), (L / 2 + 14, 0), 'cen'); Pv.line((0, -W / 2 - 12), (0, W / 2 + 12), 'cen')
    Pv.dim_h((-L / 2, -W / 2), (L / 2, -W / 2), 172, '330')
    Pv.dim_v((-L / 2, -W / 2), (-L / 2, W / 2), 42, '110')
    Pv.dim_h((-G.SCREW_X, ry), (0, ry), 97, '100'); Pv.dim_h((0, ry), (G.SCREW_X, ry), 97, '100')
    sh.leader(Pv.P(-L / 2 + rc - rc * 0.7071, W / 2 - rc + rc * 0.7071), (52, 96), '4× R30', 3.0, -1)
    sh.leader(Pv.P(-G.SCREW_X - 1, ry - 1), (72, 150), f'2× Ø2.5 × 15 DEEP PILOT IN UNDERSIDE\n{ry:.1f} BEHIND CENTRE LINE (ON RAIL AXIS)', 2.6, 1)
    sh.leader(Pv.P(L / 2 - 4, ax_m[1] - cy), (238, 112), 'COPE TO FRONT LEG\nBOTH ENDS – DETAIL D', 2.6, 1)
    g0, g1 = (122, 147), (158, 147)
    sh.line(g0, g1, 'med'); sh.arrow(g0, math.pi); sh.arrow(g1, 0); sh.text((140, 145.6), 'GRAIN', 2.6)
    sh.text((60, 163.5), 'FRONT EDGE', 2.3, 'start'); sh.text((60, 103.5), 'BACK EDGE', 2.3, 'start')
    sh.view_title((140, 184), 'VIEW FROM ABOVE', '1:2')

    # ---- view on the right-hand end, full size ----
    R = View(sh, 360, 90, 1.0)
    R.poly(rrect(0, T / 2, W, T, re), 'vis', True)
    allp = upper + lower
    R.poly([(q[1] - cy, q[3] - STEP['z0']) for q in allp], 'med'); R.poly([(q[2] - cy, q[3] - STEP['z0']) for q in allp], 'med')
    d = (ax_t - ax_b) / T
    R.line((ax_b[1] - cy - d[1] * 16, -16), (ax_b[1] - cy + d[1] * (T + 30), T + 30), 'cen')
    R.line((0, -8), (0, T + 14), 'cen')
    R.line((-W / 2 - 6, T / 2), (W / 2 + 6, T / 2), 'cen')
    R.dim_h((0, T / 2), (ax_m[1] - cy, T / 2), 112, fmt(ax_m[1] - cy), ext=True)
    R.dim_h((mid[0] - cy, T / 2), (mid[1] - cy, T / 2), 104, f'({mid[1] - mid[0]:.1f})')
    R.dim_h((-W / 2, 0), (W / 2, 0), 118.5, '110')
    R.dim_v((W / 2, 0), (W / 2, T), 424, '26')
    R.dim_v((-W / 2, re), (-W / 2, T - re), 297, '4')
    c = R.P(ax_t[1] - cy, T)
    sh.line(c, (c[0], c[1] - 32), 'cen')
    sh.dim_ang(c, 90 - FRONT.rake, 90, 27, deg(FRONT.rake), ta=75, tr=30, anchor='start')
    sh.text((306, 97), 'FRONT', 2.3, 'start'); sh.text((414, 97), 'BACK', 2.3, 'end')
    sh.view_title((360, 132), 'VIEW ON RIGHT-HAND END', '1:1')

    # ---- detail D: cope in plan, full size ----
    D = View(sh, 500 - 150, 100, 1.0)                 # paper x = 350 + X
    c0 = (490, 100)
    for sx in (1,):
        for a, b in ((-(W / 2 - rc), ga), (gb, W / 2 - rc)):
            D.line((L / 2, a), (L / 2, b))
        for br in (upper, lower):
            D.poly([(q[0], q[1] - cy) for q in reversed(br)] + [(q[0], q[2] - cy) for q in br], 'med')
    for qy, a0 in ((1, 0), (-1, 270)):
        D.poly([(L / 2 - rc + rc * math.cos(math.radians(a0 + 90 * i / 14)),
                 qy * (W / 2 - rc) + rc * math.sin(math.radians(a0 + 90 * i / 14))) for i in range(15)])
        D.line((L / 2 - rc, qy * W / 2), (112, qy * W / 2))
    D.poly([(112, -W / 2 - 3), (112, -20), (110.5, -8), (113.5, 4), (112, 16), (112, W / 2 + 3)], 'thin')
    D.line((104, 0), (192, 0), 'cen')
    sd = (math.cos(math.radians(FRONT.sight)), -math.sin(math.radians(FRONT.sight)))
    D.line((ax_m[0] - sd[0] * 34, ax_m[1] - cy - sd[1] * 34), (ax_m[0] + sd[0] * 30, ax_m[1] - cy + sd[1] * 30), 'cen')
    for a in (ax_t, ax_m, ax_b):
        D.cross((a[0], a[1] - cy), 3, 'thin')
    D.dim_h((L / 2, -W / 2), (ax_m[0], ax_m[1] - cy), 168, fmt(ax_m[0] - L / 2), side=1)
    D.dim_v((ax_m[0], 0), (ax_m[0], ax_m[1] - cy), 556, fmt(ax_m[1] - cy), ext=True)
    D.dim_h((reach, W / 2), (L / 2, W / 2), 36, fmt(L / 2 - reach) + ' MAX', side=-1)
    e = (ax_m[0] + sd[0] * 30, ax_m[1] - cy + sd[1] * 30)
    sh.leader(D.P(*e), (D.P(*e)[0] + 8, D.P(*e)[1] + 8), f'LEG AXIS IN PLAN:\nSIGHT LINE {FRONT.sight:.1f}°\nTO STEP CENTRE LINE', 2.6, 1, arrow=False)
    sh.leader(D.P(ax_m[0] - 13.6, ax_m[1] - cy + 5), (476, 62), f'COPE Ø{2 * FRONT.radius(FRONT.station(222)):.1f}\nON LEG AXIS', 2.6, -1)
    sh.view_title((505, 182), 'DETAIL D – COPE, FROM ABOVE', '1:1 – axis shown at mid thickness')

    # ---- rails ----
    for (item, rail, yy, qty) in ((5, RAIL_FRONT, 252, '1 OFF'), (6, RAIL_SIDE, 318, '2 OFF')):
        Rv = View(sh, 140, yy, 0.5)
        hl, r = rail['len'] / 2, rail['d'] / 2
        Rv.poly([(-hl, -r), (hl, -r), (hl, r), (-hl, r)], 'vis', True)
        Rv.line((-hl - 12, 0), (hl + 12, 0), 'cen')
        sh.circle((250, yy), r * 0.5, 'vis'); sh.line((250 - r * 0.5 - 3, yy), (250 + r * 0.5 + 3, yy), 'cen')
        sh.line((250, yy - r * 0.5 - 3), (250, yy + r * 0.5 + 3), 'cen')
        Rv.dim_h((-hl, -r), (hl, -r), yy + r * 0.5 + 10, f"{rail['len']:.0f} 0/-1")
        Rv.dim_v((-hl, -r), (-hl, r), 140 - hl * 0.5 - 9, f"Ø{rail['d']:.0f}", side=-1)
        sh.text((30, yy - 24), f"ITEM {item} – {'FRONT' if item == 5 else 'SIDE'} RAIL – {qty}", 4.2, 'start', bold=True)
        sh.text((30, yy - 18.5), '1:2', 2.8, 'start')
        if item == 5:
            for sx in (-1, 1):
                x = sx * G.SCREW_X
                for o in (-2.25, 2.25):
                    Rv.line((x + o, -r + 2.3), (x + o, r), 'hid')
                Rv.line((x - 4.5, -r), (x - 2.25, -r + 2.3), 'hid'); Rv.line((x + 4.5, -r), (x + 2.25, -r + 2.3), 'hid')
                Rv.line((x, -r - 5), (x, r + 5), 'cen')
            Rv.dim_h((-G.SCREW_X, r), (0, r), yy - 13, '100'); Rv.dim_h((0, r), (G.SCREW_X, r), yy - 13, '100')
            Rv.line((0, -r - 5), (0, r + 5), 'cen')
            sh.leader(Rv.P(G.SCREW_X + 2.25, -r + 4), (212, yy + 19), '2× Ø4.5 THROUGH, VERTICAL\nCOUNTERSUNK Ø9 UNDERSIDE', 2.6, 1)

    # ---- wedge, twice full size ----
    sh.text((300, 228), 'ITEM 7 – WEDGE – 4 OFF', 4.2, 'start', bold=True)
    sh.text((300, 233.5), '2:1', 2.8, 'start')
    Wv = View(sh, 318, 262, 2.0)
    Wv.poly([(0, 1.5), (22, 0.25), (22, -0.25), (0, -1.5)], 'vis', True)
    Wv.dim_h((0, -1.5), (22, -0.25), 276, '22')
    Wv.dim_v((0, -1.5), (0, 1.5), 308, '3', side=-1)
    Wv.dim_v((22, -0.25), (22, 0.25), 370, '0.5', side=1)
    Wf = View(sh, 318, 318, 2.0)
    Wf.poly([(0, -9), (22, -9), (22, 9), (0, 9)], 'vis', True)
    Wf.dim_v((0, -9), (0, 9), 308, '18')
    for i in range(1, 6):
        Wf.line((1, -9 + i * 3), (21, -9 + i * 3), 'hatch')
    sh.text((368, 319), 'GRAIN ALONG LENGTH', 2.4, 'start')

    sh.notes(404, 232, 'NOTES', [
        '1. Step: edge-glued oak staves, grain parallel to the 330',
        '   dimension. Corners R30, all arrises R11 leaving a 4 flat.',
        '2. Copes: each end is coped to its front leg. The cope axis is',
        '   the leg axis: tilted 17.8° from the vertical on a 62.6°',
        '   sight line (parallel to seat mortises M1 / M2), cutter',
        '   Ø28.6. Detail D gives the axis at mid thickness. Check',
        '   against the legs at dry assembly; gaps 0.3 max.',
        '3. The underside of the step bears on the front rail, whose',
        f'   axis is {ry:.1f} behind the step centre line.',
        '4. Rails: turn from straight-grained stock. Diameter',
        '   tolerance 0/-0.2 to suit mortises drilled +0.1/0. Ends',
        '   square, arrises broken 0.5.',
        '5. Front rail: screw holes on the vertical diameter as fitted.',
        '6. Wedges: saw from straight-grained oak, grain along the',
        '   22 length. Drive across the seat grain.'], 2.5, 4.05)
    return sh


# =============================================================================================
def sheet4():
    sh = Sheet()
    sh.frame('STEP STOOL', 'Items 3, 4 – Legs', 'SS-440-04', 4, TOTAL, 'AS SHOWN', DATE,
             'ITEMS 3 AND 4 – LEGS – RIGHT-HAND LEGS SHOWN, LEFT-HAND LEGS MIRROR IMAGE')
    r0, rs, rt = G.LEG_D_FOOT / 2, G.LEG_D_SHOULDER / 2, TENON_D / 2
    table = [['ITEM', 'FEATURE', 'Ø', 'STATION', 'CLOCK FROM R', 'LEAN', 'DEPTH']]

    def runs(pts, vis):
        """Split a polyline into runs of equal visibility."""
        out, cur, state = [], [], None
        for q, v in zip(pts, vis):
            if state is not None and v != state:
                out.append((state, cur + [q])); cur = []
            cur.append(q); state = v
        out.append((state, cur))
        return out

    for leg, item, y0, name in ((FRONT, 3, 82, 'FRONT LEG'), (BACK, 4, 240, 'BACK LEG')):
        tT = math.tan(math.radians(leg.tilt))
        k = (rs - r0) / leg.s_shoulder
        s_sh, Ls = leg.s_shoulder, leg.length
        cut = lambda s0, sign: ((s0 - sign * r0 * tT) / (1 + sign * k * tT),
                                sign * leg.radius((s0 - sign * r0 * tT) / (1 + sign * k * tT)))
        FU, FL, SU, SL = cut(0, 1), cut(0, -1), cut(s_sh, 1), cut(s_sh, -1)
        sh.text((30, y0 - 42), f'ITEM {item} – {name} – 1 RIGHT-HAND + 1 LEFT-HAND', 4.2, 'start', bold=True)

        # ---------- view A: square to the plane of tilt ----------
        A = View(sh, 64, y0, 0.5)
        A.poly([FL, FU, SU, SL], 'vis', True)
        TU0, TU1 = (s_sh - rt * tT, rt), (Ls - rt * tT, rt)
        TL0, TL1 = (s_sh + rt * tT, -rt), (Ls + rt * tT, -rt)
        A.poly([TU0, TU1, TL1, TL0], 'vis')
        A.line((-16, 0), (Ls + 14, 0), 'cen')
        A.line((Ls - G.KERF_DEPTH, 0), (Ls, 0), 'hid')
        for m in leg.mortises:
            loc = [leg.local(q) for q in leg.mouth_curve(m)]
            for vis, run in runs([(q[0], q[1]) for q in loc], [q[2] > 0 for q in loc]):
                A.poly(run, 'med' if vis else 'hid')
            A.line((m['s'], -7), (m['s'], 7), 'cen')
        # station dimensions
        row = [y0 + 18 + 8 * i for i in range(6)]
        i = 0
        for m in sorted(leg.mortises, key=lambda m: m['s']):
            A.dim_h((0, 0), (m['s'], 0), row[i], f"{m['s']:.1f}"); i += 1
        A.dim_h((0, 0), (s_sh, 0), row[i], f'{s_sh:.1f}')
        A.dim_h((s_sh, 0), (Ls, 0), row[i], f'{leg.tenon_len:.1f}'); i += 1
        A.dim_h((0, 0), (Ls, 0), row[i], f'{Ls:.1f}'); i += 1
        A.dim_h(FU, TL1, row[i], f'({leg.overall:.1f})')
        A.dim_v((0, -r0), (0, r0), 64 - 12, 'Ø27', side=-1)
        for s0 in (0, s_sh):
            c = A.P(s0, 0)
            sh.line(c, (c[0], c[1] - 29), 'cen')
            sh.line(c, sh.pt(c, 29, 90 + leg.tilt), 'cen')
            sh.dim_ang(c, 90, 90 + leg.tilt, 25, deg(leg.tilt))
        sh.leader(A.P(300, leg.radius(300)), (64 + 150 + 12, y0 - 19),
                  'STRAIGHT TAPER: Ø27 AT STATION 0 TO Ø30 AT THE SHOULDER STATION', 2.6, -1)
        sh.leader(A.P(Ls - 8, 0), (64 + Ls / 2 + 4, y0 - 17), 'KERF 2 WIDE × 20 DEEP', 2.6, 1)
        sh.leader(A.P(340, -leg.radius(340)), (64 + 177, y0 + 12.5), 'REFERENCE LINE R', 2.6, 1)
        sh.leader(A.P(Ls - 14, -rt), (64 + Ls / 2 - 1, y0 + 12.5), 'Ø18 0/-0.1', 2.6, 1)
        sh.text((64 + 60, y0 - 28), 'VIEW A – SQUARE TO THE PLANE OF TILT – 1:2', 2.8, 'start', bold=True)

        # ---------- view B: on the reference line ----------
        y1 = y0 + 78
        B = View(sh, 64, y1, 0.5)
        B.poly([(0, r0), (s_sh, rs)]); B.poly([(0, -r0), (s_sh, -rs)])
        B.poly([(-r0 * math.cos(a) * tT, -r0 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 49)])
        half = np.linspace(math.pi / 2, 3 * math.pi / 2, 25)
        B.poly([(s_sh - rs * math.cos(a) * tT, -rs * math.sin(a)) for a in half])
        t0 = s_sh + math.sqrt(rs * rs - rt * rt) * tT
        B.poly([(t0, rt), (Ls, rt)]); B.poly([(t0, -rt), (Ls, -rt)])
        B.poly([(Ls - rt * math.cos(a) * tT, -rt * math.sin(a)) for a in half])
        B.line((-16, 0), (Ls + 14, 0), 'cen')
        for j, m in enumerate(sorted(leg.mortises, key=lambda m: m['s'])):
            loc = [leg.local(q) for q in leg.mouth_curve(m)]
            for vis, run in runs([(q[0], -q[2]) for q in loc], [q[1] < 0 for q in loc]):
                B.poly(run, 'med' if vis else 'hid')
            c = leg.local(leg.world(m['s'], 0, 0) + m['m'] * m['depth'])
            B.cross((c[0], -c[2]), 5, 'thin')
            tip = B.P(c[0] + (m['dia'] / 2 - 1) * 0.7, -c[2] - (m['dia'] / 2 - 1) * 0.7)
            sh.leader(tip, (tip[0] + 10 + 34 * j, y1 + 14 + 9 * (1 - j) * (len(leg.mortises) - 1)),
                      f"{m['label'].upper()} MORTISE\nØ{m['dia']:.0f} +0.1/0 × {m['depth']:.1f} DEEP", 2.6, 1)
            cw = m['clock'] > 180
            table.append([str(item), f"{m['label'].capitalize()} mortise", f"{m['dia']:.0f} +0.1/0", f"{m['s']:.1f}",
                          f"{(360 - m['clock']) if cw else m['clock']:.1f}° {'CW' if cw else 'CCW'}",
                          deg(m['lean']), f"{m['depth']:.1f}"])
        table.append([str(item), 'Wedge kerf', '2 wide', 'tenon end', 'as side-rail mortise', '–', '20'])
        sh.leader(B.P(60, 0), (64 + 20, y1 - 13), 'REFERENCE LINE R', 2.6, 1)
        sh.text((64 + 100, y1 - 12), 'VIEW B – ON THE REFERENCE LINE – 1:2', 2.8, 'start', bold=True)

        # ---------- view C: on the tenon end, twice full size ----------
        cx, cyy = 350, y0 + 30
        C = View(sh, cx, cyy, 2.0)
        C.circle((0, 0), rs, 'vis'); C.circle((0, 0), rt, 'vis')
        C.line((-20, 0), (20, 0), 'cen'); C.line((0, -24), (0, 20), 'cen')
        b = C.P(0, -rs)
        sh.fills.append(f'<path d="M{b[0]:.2f} {b[1] + 0.8:.2f}L{b[0] - 2:.2f} {b[1] + 5:.2f}L{b[0] + 2:.2f} {b[1] + 5:.2f}Z"/>')
        sh.text((b[0] - 4, b[1] + 5.4), 'R', 3.6, 'end', bold=True)
        c0 = C.P(0, 0)
        for m in leg.mortises:
            a = (m['clock'] + 180) % 360 - 180 - 90          # paper angle, R is straight down (-90)
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            C.line((0, 0), (ca * 24, sa * 24), 'cen')
            h, rl = m['dia'] / 2, m['r_leg']
            e = math.sqrt(rl * rl - h * h)
            for sg in (-1, 1):
                C.line((-sa * h * sg, ca * h * sg), (-sa * h * sg + ca * e, ca * h * sg + sa * e), 'hid')
            C.line((-sa * h, ca * h), (sa * h, -ca * h), 'hid')
            right = a > -90
            sh.dim_ang(c0, min(-90, a), max(-90, a), 38, f"{min(m['clock'], 360 - m['clock']):.1f}°",
                       ta=(a - 90) / 2, tr=41, anchor='start' if right else 'end')
            tp = sh.pt(c0, 48, a)
            sh.text((tp[0] - (4 if right else 0), tp[1] + 4.2), m['label'].upper(), 2.4, 'start' if right else 'middle')
        ka = leg.kerf_clock - 90
        ck, sk = math.cos(math.radians(ka)), math.sin(math.radians(ka))
        for sg in (-1, 1):
            o = (-sk * sg, ck * sg)
            C.line((o[0] - ck * rt, o[1] - sk * rt), (o[0] + ck * rt, o[1] + sk * rt), 'med')
        sg = 1 if sk > 0 else -1                             # point at the upper half of the kerf
        sh.leader(C.P(sg * ck * 6, sg * sk * 6), (cx + 26, cyy - 36), 'KERF', 2.6, 1)
        sh.view_title((cx, cyy + 64), 'VIEW C – ON THE TENON END', '2:1')

    y = sh.table(412, 62, [11, 39, 24, 21, 39, 14, 16], table, 6.2, 2.4, ['c', 'l', 'c', 'c', 'c', 'c', 'c'],
                 'MORTISES AND KERFS – RIGHT-HAND LEGS')
    rows = [['ITEM', 'TILT', 'SHOULDER STN', 'TENON ON AXIS', 'AXIS LENGTH', 'OVERALL'],
            ['3', deg(FRONT.tilt), f'{FRONT.s_shoulder:.1f}', f'{FRONT.tenon_len:.1f}', f'{FRONT.length:.1f}', f'{FRONT.overall:.1f}'],
            ['4', deg(BACK.tilt), f'{BACK.s_shoulder:.1f}', f'{BACK.tenon_len:.1f}', f'{BACK.length:.1f}', f'{BACK.overall:.1f}']]
    y = sh.table(412, y + 12, [14, 22, 34, 34, 30, 30], rows, 6.2, 2.4, ['c'] * 6, 'LEG LENGTHS')
    sh.notes(412, y + 10, 'NOTES', [
        '1. Turn from straight-grained oak. Straight taper Ø27 at station 0',
        '   to Ø30 at the shoulder station; tenon Ø18 0/-0.1.',
        '2. Stations are measured along the leg axis from station 0, the',
        '   point where the axis meets the floor plane.',
        '3. Reference line R is the inner side of the leg: it faces the',
        '   floor and the centre of the stool, and runs through the short',
        '   point of the bevelled foot. Mark it on the blank.',
        '4. Foot and shoulder are bevelled in parallel planes (floor and',
        '   seat underside), at the TILT angle to a plane square to the',
        '   axis. On R the foot is at its short point and the shoulder at',
        '   its long point (view A). Trim the tenon flush after wedging.',
        '5. Clock angles are measured about the axis from R, looking from',
        '   the tenon end, on the right-hand leg. Reverse the direction',
        '   for the left-hand leg.',
        '6. Mortises: flat-bottomed bit. LEAN: the mortise axis is off',
        '   square to the leg axis by this angle, mouth towards the tenon',
        '   end (rails are horizontal in the assembled stool). DEPTH: along',
        '   the mortise axis, from the leg surface to the leg axis.',
        '7. Kerf: saw through the tenon axis in the plane of the side-rail',
        '   mortise axis, so the wedge lies across the seat grain.',
        '8. Overall length is given for reference: long point of the foot',
        '   to long point of the tenon end.'], 2.4, 3.85)
    return sh


SHEETS = [('sheet-1-assembly', sheet1), ('sheet-2-seat', sheet2), ('sheet-3-step-rails', sheet3), ('sheet-4-legs', sheet4)]

if __name__ == '__main__':
    import shutil, subprocess
    out = os.path.join(ROOT, 'cad', 'drawings')
    os.makedirs(out, exist_ok=True)
    os.makedirs(os.path.join(ROOT, 'docs', 'assets'), exist_ok=True)
    files = []
    for i, (name, fn) in enumerate(SHEETS, 1):
        svg = fn().svg()
        path = os.path.join(out, name + '.svg')
        open(path, 'w').write(svg)
        shutil.copyfile(path, os.path.join(ROOT, 'docs', 'assets', f'sheet-{i}.svg'))
        files.append(path)
        print(name, len(svg) // 1024, 'KB')
    if shutil.which('rsvg-convert'):
        pdf = os.path.join(ROOT, 'cad', 'blueprint.pdf')
        subprocess.run(['rsvg-convert', '-f', 'pdf', '-o', pdf] + files, check=True)
        shutil.copyfile(pdf, os.path.join(ROOT, 'docs', 'assets', 'step-stool-drawings.pdf'))
        for path in files:
            subprocess.run(['rsvg-convert', '-w', '2400', '-o', path[:-4] + '.png', path], check=True)
        print('wrote', os.path.relpath(pdf, ROOT), 'and PNG previews')
    else:
        print('rsvg-convert not found: SVG only')
