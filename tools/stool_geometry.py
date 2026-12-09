"""Geometry of the step stool, derived from the same numbers as the SolidCraft model.

World frame (mm): X = width (right +), Y = depth (back +, front -), Z = up.
Everything the drawings quote (drilling angles, stations, clock angles) is computed here.
"""
import math
import numpy as np

SEAT = dict(L=360.0, W=260.0, T=30.0, z0=410.0, z1=440.0, rc=35.0, r_top=6.0, r_bot=18.0,
            slot_l=110.0, slot_w=24.0, slot_ease=4.0)
STEP = dict(L=330.0, W=110.0, T=26.0, cy=-162.0, z0=209.0, z1=235.0, rc=30.0, r_edge=11.0)
TENON_D = 18.0
LEG_D_FOOT, LEG_D_SHOULDER = 27.0, 30.0
RAIL_FRONT = dict(d=20.0, z=199.0)
RAIL_SIDE = dict(d=22.0, z=170.0)
KERF_W, KERF_DEPTH = 2.0, 20.0
SCREW_X = 100.0          # step-to-rail screws, +/- from centre

X, Y, Z = np.eye(3)


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


class Leg:
    """A right-hand leg. Stations s run along the axis from the foot centre (s = 0) to the tenon end."""

    def __init__(self, name, top, foot):
        self.name = name
        self.top, self.foot = np.array(top, float), np.array(foot, float)
        v = self.top - self.foot
        self.length = float(np.linalg.norm(v))            # on axis, floor to seat top
        self.es = v / self.length                          # foot -> tenon
        self.tilt = math.degrees(math.acos(self.es[2]))    # axis to vertical
        h = self.foot - self.top
        self.sight = math.degrees(math.atan2(abs(h[1]), abs(h[0])))   # plan angle to the X axis
        self.splay = math.degrees(math.atan2(abs(h[0]), self.top[2]))  # seen from the front
        self.rake = math.degrees(math.atan2(abs(h[1]), self.top[2]))   # seen from the side
        self.ep = unit(Z - self.es[2] * self.es)           # in the tilt plane, towards the high side
        self.en = np.cross(self.es, self.ep)               # horizontal, square to the tilt plane
        self.s_shoulder = SEAT['z0'] / self.es[2]          # axis point at the seat underside
        self.tenon_len = SEAT['T'] / self.es[2]
        tt = math.tan(math.radians(self.tilt))
        self.foot_over = LEG_D_FOOT / 2 * tt               # how far the bevelled foot runs past s = 0
        self.tenon_over = TENON_D / 2 * tt
        self.shoulder_over = LEG_D_SHOULDER / 2 * tt
        self.overall = self.length + self.foot_over + self.tenon_over

    def radius(self, s):
        return LEG_D_FOOT / 2 + (LEG_D_SHOULDER - LEG_D_FOOT) / 2 * s / self.s_shoulder

    def at_z(self, z):
        return self.foot + self.es * (z / self.es[2])

    def station(self, z):
        return z / self.es[2]

    def local(self, p):
        """World point -> (s, p, n) in the leg frame."""
        d = np.asarray(p, float) - self.foot
        return np.array([d @ self.es, d @ self.ep, d @ self.en])

    def world(self, s, p, n):
        return self.foot + s * self.es + p * self.ep + n * self.en

    def clock(self, v):
        """Clock angle of a world direction about the axis, looking from the tenon end to the foot,
        counter-clockwise from the reference line R: the inner side of the leg (-ep), which faces the
        floor and the centre of the stool and runs through the short point of the bevelled foot."""
        v = np.asarray(v, float)
        sx, sy = -(v @ self.en), v @ self.ep               # screen right = -en, screen up = ep
        return math.degrees(math.atan2(sx, -sy)) % 360     # 0 at screen-down, CCW positive

    def mortise(self, label, z, mouth, dia):
        """A rail mortise whose axis is horizontal at height z; `mouth` is the world direction it opens."""
        m = unit(mouth)
        s0 = self.station(z)
        ms = float(m @ self.es)
        mperp = math.sqrt(1 - ms * ms)
        k = (LEG_D_SHOULDER - LEG_D_FOOT) / 2 / self.s_shoulder
        depth = self.radius(s0) / (mperp - k * ms)         # along the mortise axis, surface to leg axis
        return dict(label=label, z=z, dia=dia, s=s0, m=m, clock=self.clock(m),
                    lean=math.degrees(math.asin(ms)), depth=depth, r_leg=self.radius(s0))

    def inside(self, p):
        s, a, b = self.local(p)
        return math.hypot(a, b) - self.radius(s)

    def mouth_curve(self, mort, n=96):
        """World points where the mortise bore meets the leg surface."""
        m, c = mort['m'], self.world(mort['s'], 0, 0)
        a = unit(np.cross(m, self.es)); b = np.cross(m, a)
        out = []
        for i in range(n + 1):
            t = 2 * math.pi * i / n
            q = c + mort['dia'] / 2 * (math.cos(t) * a + math.sin(t) * b)
            lo, hi = 0.0, 40.0                              # march out along m until outside the cone
            for _ in range(50):
                mid = (lo + hi) / 2
                if self.inside(q + mid * m) < 0: lo = mid
                else: hi = mid
            out.append(q + lo * m)
        return out


FRONT = Leg('front', (138.0, -90.0, 440.0), (202.86, -215.2, 0.0))
BACK = Leg('back', (138.0, 90.0, 440.0), (202.86, 155.12, 0.0))
LEGS = (FRONT, BACK)

FRONT.mortises = [FRONT.mortise('front rail', RAIL_FRONT['z'], -X, RAIL_FRONT['d']),
                  FRONT.mortise('side rail', RAIL_SIDE['z'], +Y, RAIL_SIDE['d'])]
BACK.mortises = [BACK.mortise('side rail', RAIL_SIDE['z'], -Y, RAIL_SIDE['d'])]
for leg in LEGS:
    leg.kerf_clock = leg.clock(Y - (Y @ leg.es) * leg.es) % 180   # wedge kerf runs across the seat grain

RAIL_FRONT['len'] = 2 * FRONT.at_z(RAIL_FRONT['z'])[0]
RAIL_SIDE['len'] = BACK.at_z(RAIL_SIDE['z'])[1] - FRONT.at_z(RAIL_SIDE['z'])[1]
RAIL_SIDE['x'] = FRONT.at_z(RAIL_SIDE['z'])[0]
RAIL_FRONT['y'] = FRONT.at_z(RAIL_FRONT['z'])[1]


def seat_holes():
    """Seat mortises: centre on the top face, exit centre on the underside, tilt and sight line."""
    rows = []
    for name, leg, sx in (('M1', FRONT, 1), ('M2', FRONT, -1), ('M3', BACK, 1), ('M4', BACK, -1)):
        top, bot = leg.at_z(SEAT['z1']), leg.at_z(SEAT['z0'])
        rows.append(dict(name=name, leg=leg, sx=sx, top=(sx * top[0], top[1]), bot=(sx * bot[0], bot[1])))
    return rows


def cope_span(z, x):
    """Where the front right leg crosses the line (x, y, z): (y_min, y_max) or None."""
    c = FRONT.at_z(z)
    best = min(np.linspace(c[1] - 20, c[1] + 20, 161), key=lambda y: FRONT.inside((x, y, z)))
    if FRONT.inside((x, best, z)) >= 0:
        return None
    res = []
    for sign in (-1, 1):
        lo, hi = best, best + sign * 30
        for _ in range(50):
            mid = (lo + hi) / 2
            if FRONT.inside((x, mid, z)) < 0: lo = mid
            else: hi = mid
        res.append(lo)
    return tuple(res)


def step_end_profile(n=10):
    """Right end of the step in the XZ plane: (x, z) from the top flat round to the bottom flat."""
    r, x1, z0, z1 = STEP['r_edge'], STEP['L'] / 2, STEP['z0'], STEP['z1']
    pts = [(x1 - r - 14, z1), (x1 - r, z1)]
    pts += [(x1 - r + r * math.sin(a), z1 - r + r * math.cos(a)) for a in np.linspace(0, math.pi / 2, n)[1:]]
    pts += [(x1 - r + r * math.cos(a), z0 + r - r * math.sin(a)) for a in np.linspace(0, math.pi / 2, n)]
    pts += [(x1 - r - 14, z0)]
    return pts


if __name__ == '__main__':
    for leg in LEGS:
        print(f"{leg.name} leg: axis length {leg.length:.2f}, tilt {leg.tilt:.2f}, sight {leg.sight:.2f}, "
              f"splay {leg.splay:.2f}, rake {leg.rake:.2f}, shoulder station {leg.s_shoulder:.2f}, "
              f"tenon on axis {leg.tenon_len:.2f}, overall {leg.overall:.2f}, kerf clock {leg.kerf_clock:.1f}")
        for m in leg.mortises:
            print(f"   {m['label']}: station {m['s']:.2f}, clock {m['clock']:.1f}, lean {m['lean']:.2f}, "
                  f"depth {m['depth']:.2f}, leg dia {2*m['r_leg']:.2f}")
    print('rails', RAIL_FRONT, RAIL_SIDE)
    for h in seat_holes(): print(h['name'], np.round(h['top'], 2), np.round(h['bot'], 2))
    for z in (235, 222, 209):
        c = FRONT.at_z(z); print('cope z', z, 'axis', np.round(c, 2), 'dia', round(2 * FRONT.radius(FRONT.station(z)), 2),
                                 'span at end face', cope_span(z, 165))
    # innermost reach of the cope at mid height
    xs = [x for x in np.arange(150, 165.01, 0.05) if cope_span(222, x)]
    print('cope reach at z=222: x =', round(min(xs), 2), ' depth', round(165 - min(xs), 2))
