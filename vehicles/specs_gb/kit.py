"""Parts shared by the British vehicle families: running gear, lamps, controls, seats and the body shell."""
import math
import numpy as np
from geo import Model, curve, spline, lerp, superarch

RH = -1.0          # British cars are driven from the right: vehicle right is -X
SIDES = ((1, "l"), (-1, "r"))


def rot2(p, a):
    c, s = math.cos(a), math.sin(a)
    return p[0] * c - p[1] * s, p[0] * s + p[1] * c


# ------------------------------------------------------------------ lamps and small fittings
def headlamp(m, s, c, r, depth=None, body="paint", stand=None, rim="chrome", hood=False, sfx=None):
    x, y, z = c
    depth = depth or r * 1.3
    key = sfx or ("l" if s > 0 else "r" if s < 0 else "c")
    m.into()
    m.lathe("headlamp_shell", body, [(r * .25, -depth), (r * .6, -depth * .85), (r * .9, -depth * .45), (r, -depth * .1), (r, 0)], c, (0, 0, 1), 16)
    m.ring("headlamp_rim", rim, [(r * .86, .004), (r * 1.06, -.012), (r * 1.08, .008), (r * .98, .022), (r * .86, .018)], c, (0, 0, 1), 16)
    if hood:
        m.lathe("blackout_mask", "black", [(r * .98, .018), (r * .95, .04), (r * .3, .05)], c, (0, 0, 1), 16)
        m.box("blackout_slot", "lens", x - r * .5, x + r * .5, y - .012, y + .012, z + .045, z + .053)
    m.group("&headlight_" + key)
    m.lathe("headlamp_lens", "lens", [(r * .87, .005), (r * .8, .022), (r * .45, .036)] if not hood else [(r * .5, .04), (r * .4, .056)], c, (0, 0, 1), 16)
    m.into()
    if stand:
        m.beam("headlamp_stand", "black", (x, y - r * .6, z - depth * .45), stand, .03, .03)
    m.layout.setdefault("headlights", []).append([key, round(x, 4), round(y, 4), round(z + .06, 4)])


def tail_lamp(m, s, c, r=.035, key=None, brake=True, axis=(0, 0, -1), body="black"):
    x, y, z = c
    key = key or ("l" if s > 0 else "r" if s < 0 else "c")
    d = -1 if axis[2] < 0 else 1
    m.into()
    m.lathe("tail_lamp_body", body, [(r * 1.25, -.03), (r * 1.25, .012), (r * 1.05, .016)], c, axis, 10)
    m.group("&taillight_" + key)
    m.lathe("tail_lamp_glass", "red", [(r, .01), (r * .9, .03), (r * .5, .036)], c, axis, 10)
    if brake:
        m.into()
        m.lathe("stop_lamp_body", body, [(r * 1.05, -.03), (r * 1.05, .012), (r * .9, .016)], (x, y - r * 2.5, z), axis, 10)
        m.group("&brakelight_" + key)
        m.lathe("stop_lamp_glass", "red", [(r * .85, .01), (r * .7, .028), (r * .4, .032)], (x, y - r * 2.5, z), axis, 10)
    m.into()


def plate(m, txt, c, n="z-", w=.44, h=.11, bg="#111214", fg="#e8e6dc"):
    d = 1 if n[1] == "+" else -1
    m.box("number_plate_back", "black", c[0] - w / 2 - .01, c[0] + w / 2 + .01, c[1] - h / 2 - .01, c[1] + h / 2 + .01, c[2] - d * .012, c[2] - d * .002)
    m.decal(("text", txt, bg, fg), c, w, h, n)


REG = "BCDEFGHJKLMNPRSTVWXY"


def registration(id_, mil=False):
    import zlib
    k = zlib.crc32(id_.encode())
    if mil:
        return f"{'LZHCM'[k % 5]} {100000 + k // 7 % 899999}"
    return f"{REG[k % 20]}{REG[k // 20 % 20]}{REG[k // 400 % 20]} {k // 8000 % 899 + 100}"


def steering_wheel(m, x, y, z, tilt=35, r=.205, col=.62, spokes=3, mat="black"):
    t = math.radians(tilt)
    n = np.array([0, -math.sin(t), math.cos(t)])          # away from the driver, down the column
    c = np.array([x, y, z])
    m.group("$steering_wheel", c)
    q = .013
    m.ring("steering_rim", mat, [(r + q * math.cos(a), q * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 7)[:-1]], c, n, 20)
    m.lathe("steering_boss", mat, [(.035, -.012), (.042, .0), (.03, .05)], c, n, 10)
    e1 = np.array([1., 0, 0]); e2 = np.cross(n, e1)
    for k in range(spokes):
        a = math.pi / 2 + 2 * math.pi * k / spokes
        d = e1 * math.cos(a) + e2 * math.sin(a)
        m.beam("steering_spoke", "steel", c + d * .03, c + d * (r - .004), .022, .009, n)
    m.into()
    m.tube("steering_column", "black", [c + n * .02, c + n * col], .021, 8)
    m.layout["steering"] = dict(center=[round(float(v), 4) for v in c], tilt=tilt)


def dashboard(m, hw, y, z, x_dr, h=.17, mat="wood", dials=3, lower=True):
    m.cbox("dashboard", mat, -hw, hw, y - h, y, z - .03, z + .09, .02)
    w = min(.42, hw * .8)
    m.decal(("dial", "row"), (x_dr, y - h * .48, z - .0345), w, w / 3.2, "z-", .003)
    m.box("glovebox_door", "trim", -x_dr - hw * .30, -x_dr + hw * .30, y - h * .85, y - h * .2, z - .038, z - .028)
    m.lathe("glovebox_knob", "chrome", [(.012, 0), (.012, .012), (.006, .018)], (-x_dr, y - h * .5, z - .037), (0, 0, -1), 8)
    for k in range(4):
        m.lathe("switch", "chrome", [(.007, 0), (.007, .012), (.004, .02)], (-.06 + k * .04, y - h * .7, z - .026), (0, 0, -1), 6)


def pedals(m, x, y, z):
    for k, w in ((-.13, .05), (0, .05), (.12, .035)):
        m.box("pedal_pad", "rubber", x + k - w / 2, x + k + w / 2, y + .06, y + .13, z - .012, z + .012)
        m.beam("pedal_arm", "steel", (x + k, y + .08, z + .005), (x + k, y - .03, z + .045), .014, .014)


def gear_lever(m, x, y, z, h=.34, brake=True):
    m.lathe("gear_gaiter", "rubber", [(.055, 0), (.045, .03), (.011, .07)], (x, y, z), (0, 1, 0), 8)
    m.tube("gear_lever", "chrome", [(x, y + .04, z), (x, y + h * .6, z - .02), (x, y + h, z - .07)], .008, 6)
    m.lathe("gear_knob", "black", [(.012, -.02), (.022, 0), (.012, .02)], (x, y + h, z - .07), (0, 1, -.3), 8)
    if brake:
        m.beam("handbrake", "steel", (x + .07, y - .03, z - .11), (x + .07, y + .26, z - .2), .018, .025)


def seat(m, x0, x1, y, z, depth=.46, back=.52, mat="seat", rake=.12, base=None, t=.13):
    """Upholstered seat; y is the cushion top and z the front edge."""
    m.cbox("seat_cushion", mat, x0, x1, y - t, y, z - depth, z, .035)
    c = [(z - depth + .09, y - .05), (z - depth - .03, y - .05), (z - depth - .03 - rake, y + back - .03), (z - depth + .0 - rake, y + back), (z - depth + .06 - rake, y + back - .02)]
    m.prism("seat_back", mat, c, "x", x0 + .005, x1 - .005)
    if base is not None and y - t > base + .005:
        m.box("seat_frame", "black", x0 + .03, x1 - .03, base, y - t + .02, z - depth + .03, z - .05)


def leaf(m, x, y, z, half=.42, sag=.07, n=4, w=.05):
    for k in range(n):
        h = half * (1 - .2 * k)
        m.sheet("spring_leaf", "black", lambda u, v, k=k, h=h: (x + (v - .5) * w, y - .012 * k + sag * ((2 * u - 1) * h / half) ** 2, z + (2 * u - 1) * h),
                np.linspace(0, 1, 5), (0, 1), .011, ref=(x, y - 9, z))
    m.box("spring_clamp", "black", x - w * .7, x + w * .7, y - .012 * n - .01, y + .02, z - .05, z + .05)
    for d in (-1, 1):
        m.beam("spring_hanger", "black", (x, y + sag - .02, z + d * half), (x, y + sag + .09, z + d * half * .985), w * .7, .035, (0, 0, 1))


def axle(m, z, y, track, live=False, r=.03, mat="black"):
    if live:
        m.tube("rear_axle", mat, [(-track / 2, y, z), (track / 2, y, z)], r * 1.35, 8)
        m.lathe("differential", mat, [(r * 1.4, -.12), (.10 + r, -.06), (.125 + r, 0), (.10 + r, .06), (r * 1.4, .12)], (0, y, z), (1, 0, 0), 10)
    else:
        m.tube("front_axle", mat, [(-track / 2, y, z), (-track * .36, y - r * .6, z), (track * .36, y - r * .6, z), (track / 2, y, z)], r, 6)
    for s in (1, -1):
        m.lathe("brake_backplate", mat, [(.05, -.03), (.13 if track < 1.4 else .19, -.01), (.13 if track < 1.4 else .19, .02)], (s * (track / 2 - .05), y, z), (s, 0, 0), 14)


def chassis(m, z0, z1, y, x, h=.10, w=.05, cross=4, mat="black", up=None):
    """Ladder frame; up: curve of extra height along z (kick-up over the axles)."""
    up = up or (lambda z: 0)
    zs = np.linspace(z0, z1, 9)
    for s in (1, -1):
        m.sheet("chassis_rail", mat, lambda u, v: (s * x, y + up(lerp(z0, z1, u)) - h / 2 + v * h, lerp(z0, z1, u)), np.linspace(0, 1, 9), (0, 1), w,
                ref=(0, y, (z0 + z1) / 2), both=.5 * w * 0)
    for k in range(cross):
        z = lerp(z0 + .06, z1 - .06, k / (cross - 1))
        m.box("chassis_cross_member", mat, -x, x, y + up(z) - h * .35, y + up(z) + h * .3, z - .035, z + .035)


def drivetrain(m, z_eng, z_diff, y, yd, r=.028):
    m.cbox("gearbox", "cast", -.13, .13, y - .13, y + .10, z_eng - .55, z_eng, .03)
    m.cbox("engine_sump", "cast", -.14, .14, y - .17, y + .04, z_eng, z_eng + .5, .04)
    m.tube("propeller_shaft", "steel", [(0, y - .02, z_eng - .53), (0, yd, z_diff + .1)], r, 8)


def exhaust(m, x, y, z0, z1, r=.022, box=True, tail=None):
    """Exhaust under the body from the engine (z0) to the tail (z1)."""
    p = [(x * .4, y + .08, z0), (x, y, z0 - .25), (x, y, z1 + .1)] + ([tail] if tail else [(x, y - .01, z1)])
    m.tube("exhaust_pipe", "rust", p, r, 8)
    if box:
        zc = lerp(z0, z1, .55)
        m.lathe("exhaust_silencer", "rust", [(r, -.33), (r * 2.7, -.29), (r * 2.7, .29), (r, .33)], (x, y, zc), (0, 0, 1), 10)
        for d in (-.3, .3):
            m.beam("exhaust_hanger", "black", (x, y, zc + d), (x * .92, y + .14, zc + d), .02, .01)
    e = p[-1]
    m.layout["exhaust"] = [round(float(v), 4) for v in (e[0], e[1], e[2] - .05)]


def mirror(m, s, root, out=.16, up=.05, r=.05, mat="chrome"):
    x, y, z = root
    c = (x + s * out, y + up, z)
    m.tube("mirror_arm", mat, [(x - s * .01, y, z), (x + s * out * .7, y + up * .6, z), c], .006, 5)
    m.lathe("mirror_head", mat, [(r * .4, .03), (r, .008), (r, -.004)], c, (0, 0, 1), 12)
    m.lathe("mirror_glass", "chrome", [(r * .9, 0), (r * .9, .004)], (c[0], c[1], c[2] - .008), (0, 0, 1), 12)


def wiper(m, a, b):
    a, b = np.array(a, float), np.array(b, float)
    m.beam("wiper_arm", "chrome", a, lerp(a, b, .6) + (0, 0, .012), .008, .006, (0, 0, 1))
    m.beam("wiper_blade", "rubber", lerp(a, b, .25) + (0, 0, .0075), b + (0, 0, .0075), .0125, .0185, (0, 0, 1))
    m.lathe("wiper_spindle", "chrome", [(.012, -.03), (.012, .012)], a, (0, 0, 1), 8)


def tow_hitch(m, y, z, mat="black", ring=False):
    m.box("tow_bracket", mat, -.12, .12, y - .06, y + .06, z, z + .03)
    m.tube("tow_jaw", "steel", [(-.05, y, z + .01), (-.05, y, z - .08), (0, y, z - .100), (.05, y, z - .08), (.05, y, z + .01)], .013, 6)
    m.lathe("tow_pin", "steel", [(.017, -.05), (.017, .06), (.024, .07)], (0, y, z - .075), (0, 1, 0), 8)
    m.layout["hitch"] = [0, round(y, 4), round(z - .1, 4)]


def louvres(m, xf, y0, y1, z0, z1, n, mat="paint", s=(1, -1), w=None, d=.014):
    """Pressed bonnet louvres standing off the surface x = xf(y, z)."""
    w = w or (z1 - z0) / n * .55
    for sd in s:
        for k in range(n):
            z = lerp(z0, z1, (k + .5) / n)
            V = []
            for y in (y0, (y0 + y1) / 2, y1):
                x = xf(y, z)
                e = d if y == (y0 + y1) / 2 else d * .6
                V.append([(sd * (x - .008), y, z - w / 2), (sd * (x - .008), y, z + w / 2), (sd * (x + e), y, z - w / 2)])
            m.loft("bonnet_louvre", mat, V)


# ------------------------------------------------------------------ body shell
class Shell:
    """Cab or saloon body behind the scuttle.

    belt, sill: curves over z; xb: half width at the belt; edge: [(z, y, x)] roof edge from the windscreen header to the tail;
    centre: [(z, y)] roof line on the centre plane with the same number of points; zw0/zw1: windscreen foot and header.
    """

    def __init__(self, m, zw0, zw1, belt, sill, xb, edge, centre, tuck=.06, t=.03, paint="paint", lining="trim", crown=2.6, zbelt=None, n=22, roof=None):
        self.m, self.zw0, self.zw1, self.t, self.p, self.lin, self.crown = m, zw0, zw1, t, paint, lining, crown
        self.belt, self.sill, self.xb, self.tuck = curve(belt), curve(sill), curve(xb), tuck
        self.roofmat = roof or paint
        e = spline([(z, y, x) for z, y, x in edge], n)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(e, axis=0), axis=1))]
        c = spline(centre, n)
        self.e, self.c, self.n = e, c, n
        self.zend = e[-1][0]
        z = e[::-1, 0]
        z = np.maximum.accumulate(z + np.arange(n) * 1e-7)
        self._z, self._y, self._x = z, e[::-1, 1], e[::-1, 2]

    def cant(self, z):
        return float(np.interp(z, self._z, self._y))

    def xc(self, z):
        return float(np.interp(z, self._z, self._x))

    def X(self, y, z):
        yc = self.cant(z)
        yb = min(self.belt(z), yc - .05)
        xb = self.xb(z)
        if self.belt(z) > yc - .05:                      # behind the point where the roof has come down to the waist
            xb = self.xc(z)
        if y <= yb:
            t = (yb - y) / max(.05, yb - self.sill(z))
            return xb * (1 - self.tuck * t * t)
        t = min(1.02, (y - yb) / (yc - yb))
        return lerp(xb, self.xc(z), t) + .012 * math.sin(math.pi * min(1, t))

    def side(self, name, s, zs, ylo, yhi, holes=(), nv=5, mat=None, t=None, lining=None, off=0., group=None, nu=None):
        """Panel on one side; zs = (front, rear) or ((front low, front high), (rear low, rear high))."""
        a, b = [(q, q) if not isinstance(q, tuple) else q for q in zs]
        lo = ylo if callable(ylo) else lambda z: ylo
        hi = yhi if callable(yhi) else lambda z: yhi

        def P(u, v):
            z = lerp(lerp(a[0], a[1], v), lerp(b[0], b[1], v), u)
            y = lerp(lo(z), hi(z), v)
            return s * (self.X(y, z) + off), y, z
        nu = nu or max(2, int(abs(a[0] - b[0]) / .11) + 2)
        ref = (0, (lo(a[0]) + hi(a[0])) / 2, (a[0] + b[0]) / 2)
        return self.m.sheet(name, mat or self.p, P, np.linspace(0, 1, nu), np.linspace(0, 1, nv), t or self.t, holes, ref,
                            inner=self.lin if lining is None else lining or None), P

    def glass(self, s, zs, ylo, yhi, hole, group, inset=.012):
        keep = self.m.cur
        self.m.group(group)
        a, b = [(q, q) if not isinstance(q, tuple) else q for q in zs]
        lo = ylo if callable(ylo) else lambda z: ylo
        hi = yhi if callable(yhi) else lambda z: yhi
        u0, u1, v0, v1 = hole

        def P(u, v):
            z = lerp(lerp(a[0], a[1], v), lerp(b[0], b[1], v), u)
            y = lerp(lo(z), hi(z), v)
            return s * (self.X(y, z) - inset), y, z
        self.m.sheet("window_glass", "glass", P, np.linspace(u0 - .004, u1 + .004, max(3, int(abs(a[0] - b[0]) / .09))), np.linspace(v0 - .004, v1 + .006, 3), .006, ref=(0, 1, (a[0] + b[0]) / 2))
        self.m.cur = keep

    def frame_hole(self, zs, ylo, yhi, mz=.05, my=.045):
        a, b = [(q, q) if not isinstance(q, tuple) else q for q in zs]
        w = abs(a[1] - b[1])
        z = (a[0] + b[0]) / 2
        lo = ylo(z) if callable(ylo) else ylo
        hi = yhi(z) if callable(yhi) else yhi
        return mz / w, 1 - mz / w, .02 / (hi - lo), 1 - my / (hi - lo)

    def door(self, s, key, zf, zr, bottom, hinge="front", zft=None, zrt=None, glass=True, window=True, handle="chrome", card=True, my=.045):
        """Hinged door with its own window frame and glass; the opening edges are left as real shut lines."""
        m, g = self.m, .005
        nm = f"$door_{key}"
        lo = lo0 = bottom if callable(bottom) else (lambda z: bottom)
        zh = zf if hinge == "front" else zr
        hx = s * (self.X(self.belt(zh), zh) + .004)
        m.group(nm, (hx, lo0(zh), zh))

        self.side("door_panel", s, (zf - g, zr + g), lambda z: lo(z) + g, self.belt, nv=5)
        if card:
            self.side("door_card", s, (zf - .05, zr + .05), lambda z: lo(z) + .06, lambda z: self.belt(z) - .03, nv=3, mat=self.lin, t=.012, lining=False, off=-self.t - .001)
        zft, zrt = zft if zft is not None else zf, zrt if zrt is not None else zr
        if window:
            zs = ((zf - g, zft - g), (zr + g, zrt + g))
            hi = lambda z: self.cant(z) - .014
            h = self.frame_hole(zs, self.belt, hi, my=my)
            self.side("door_window_frame", s, zs, self.belt, hi, (h,), nv=3)
            if glass:
                self.glass(s, zs, self.belt, hi, h, f"$window_door_{key}")
        m.group(nm)
        zl = zr + .09 if hinge == "front" else zf - .09
        yl = self.belt(zl) - .10
        xl = s * self.X(yl, zl)
        if handle:
            d = -1 if hinge == "front" else 1
            m.tube("door_handle", handle, [(xl - s * .004, yl, zl), (xl + s * .035, yl, zl), (xl + s * .037, yl - .005, zl - d * .10)], .009, 6)
            m.tube("inside_handle", "chrome", [(xl - s * (self.t + .01), yl, zl), (xl - s * (self.t + .04), yl, zl), (xl - s * (self.t + .04), yl - .02, zl - d * .07)], .007, 5)
        for y in (lo(zh) + .1, self.belt(zh) - .08):
            m.lathe("door_hinge", self.p, [(.012, -.035), (.012, .035)], (s * (self.X(y, zh) + .004), y, zh + (-.002 if hinge == "front" else .002)), (0, 1, 0), 6)
        m.into()
        off = -self.t - .003
        for za, zb, up in ((zf, zft, "f"), (zr, zrt, "r")):
            q = .024
            self.side("door_jamb", s, (za + q, za - q), lambda z: lo(z) - .01, self.belt, nv=3, off=off, t=.012, lining=False)
            if window:
                self.side("door_jamb", s, ((za + q, zb + q), (za - q, zb - q)), self.belt, self.cant, nv=3, off=off, t=.012, lining=False)
        self.side("door_sill_plate", s, (zf + .02, zr - .02), lambda z: lo(z) - .03, lambda z: lo(z) + .025, nv=2, off=off, t=.012, lining=False)
        if window:
            self.side("door_header", s, (zft + .02, zrt - .02), lambda z: self.cant(z) - .035, self.cant, nv=2, off=off, t=.012, lining=False)
        m.layout.setdefault("doors", []).append(dict(obj=nm, hinge=[round(hx, 4), round(float(lo(zh)), 4), round(zh, 4)], sign=int(s if hinge == "front" else -s)))

    def upper(self, name, s, zs, window=False, group="window", mz=.05, my=.045):
        hi = lambda z: self.cant(z)
        if window:
            h = self.frame_hole(zs, self.belt, hi, mz, my)
            self.side(name, s, zs, self.belt, hi, (h,), nv=3)
            self.glass(s, zs, self.belt, hi, h, group)
        else:
            self.side(name, s, zs, self.belt, hi, nv=4)

    def lower(self, name, s, z0, z1, lo=None, hi=None, nv=5, nu=None):
        self.side(name, s, (z0, z1), lo or self.sill, hi or self.belt, nv=nv, nu=nu)

    def full(self, name, s, z0, z1, lo=None, nv=8, nu=None):
        self.side(name, s, (z0, z1), lo or self.sill, self.cant, nv=nv, nu=nu)

    def roofP(self, u, v):
        k = u * (self.n - 1)
        i = min(self.n - 2, int(k)); f = k - i
        z, y, x = lerp(self.e[i], self.e[i + 1], f)
        cz, cy = lerp(self.c[i], self.c[i + 1], f)
        q = 1 - abs(v) ** self.crown
        return x * v, y + (cy - y) * q, z + (cz - z) * q

    def u_at(self, y=None, z=None):
        """Roof parameter where the centre line reaches a height (behind the crown) or a z position."""
        us = np.linspace(0, 1, 400)
        P = np.array([self.roofP(u, 0) for u in us])
        if y is not None:
            top = int(P[:, 1].argmax())
            return float(us[top + int(np.abs(P[top:, 1] - y).argmin())])
        return float(us[np.abs(P[:, 2] - z).argmin()])

    def roof(self, windows=(), nv=11, gutter="paint", t=None, u1=1.0, gutter_to=1.0):
        """windows: (y_top, y_bottom, v0, v1) openings on the tail, glazed."""
        hs = []
        for yt, yb, v0, v1 in windows:
            hs.append((self.u_at(y=yt), self.u_at(y=yb), v0, v1))
        us = np.linspace(0, u1, self.n)
        self.m.sheet("roof_panel", self.roofmat, self.roofP, us, np.linspace(-1, 1, nv), t or self.t, hs, ref=(0, .8, (self.zw1 + self.zend) / 2), inner=self.lin)
        for h in hs:
            keep = self.m.cur
            self.m.group("window")
            c = np.array([0, .9, (self.zw1 + self.zend) / 2 + .3])

            def G(u, v):
                p = np.array(self.roofP(u, v)); d = c - p
                return p + d / np.linalg.norm(d) * .010
            self.m.sheet("rear_window", "glass", G, np.linspace(h[0] - .003, h[1] + .003, 3), np.linspace(h[2] - .008, h[3] + .008, 5), .006, ref=c)
            self.m.cur = keep
            q = []
            for u, v in [(h[0], v) for v in np.linspace(h[2], h[3], 6)] + [(u, h[3]) for u in np.linspace(h[0], h[1], 4)[1:]] + \
                        [(h[1], v) for v in np.linspace(h[3], h[2], 6)[1:]] + [(u, h[2]) for u in np.linspace(h[1], h[0], 4)[1:-1]]:
                q.append(self.roofP(u, v))
            self.m.tube("rear_window_seal", "rubber", q, .009, 5, closed=True)
        if gutter:
            k = int(self.n * gutter_to)
            for s in (1, -1):
                self.m.tube("roof_gutter", gutter, [(s * (x + .003), y - .001, z) for z, y, x in self.e[:k]], .011, 5)

    def windscreen(self, split=False, border=.045, drop=.10, base=None, frame=None, group="window", crownb=.03, wipers=1, yb=None):
        """Glazed screen between the scuttle and the front edge of the roof; base(v) gives the foot."""
        m = self.m
        xb, y0, z0 = self.xb(self.zw0), self.belt(self.zw0) if yb is None else yb, self.zw0
        foot = base or (lambda v: np.array([v * xb, y0 + crownb * (1 - v * v), z0]))
        head = lambda v: np.array(self.roofP(0, v))
        hgt = np.linalg.norm(head(0) - foot(0))
        lo = -drop / hgt

        def P(u, v):
            a, b = foot(u), head(u)
            return a + (b - a) * v
        bx = border / xb
        by = border / hgt
        hs = [(-1 + bx, -bx * .4, by * .7, 1 - by), (bx * .4, 1 - bx, by * .7, 1 - by)] if split else [(-1 + bx, 1 - bx, by * .7, 1 - by)]
        us = np.linspace(-1, 1, 9)
        m.sheet("windscreen_frame", frame or self.p, P, us, (lo, 0, 1), self.t, hs, ref=(0, 1, self.zw0 - 2), inner=self.lin)
        keep = m.cur
        m.group(group)
        off = np.array([0, -.004, -.011])
        for h in hs:
            m.sheet("windscreen_glass", "glass", lambda u, v: P(u, v) + off, np.linspace(h[0] - .006, h[1] + .006, 7), np.linspace(h[2] - .008, h[3] + .008, 3), .006, ref=(0, 1, self.zw0 - 2))
        m.cur = keep
        self.PW = P
        for k in range(wipers):
            u = (RH * .45, -RH * .35)[k]
            if frame != "none":
                wiper(m, P(u, by * .3) + (0, 0, .004), P(u + .22 * (1 if u < 0 else -1), .72) + (0, 0, .006))
        return P

    def back(self, z, lo, windows=(), name="cab_back", nv=7, hi=None):
        """Flat rear wall closing a cab at z. windows: (x0, x1, y0, y1)."""
        yc = self.cant(z)
        cy = self.roofP(1, 0)[1]
        hi = hi or (lambda v: yc + (cy - yc) * (1 - abs(v) ** self.crown))
        x = lambda y: self.X(min(y, yc), z)
        top = lambda v: hi(v)

        def P(u, v):
            y = lerp(lo, top(u), v)
            return x(y) * u, y, z
        h0 = yc - lo
        hs = [(a / x((c + d) / 2), b / x((c + d) / 2), (c - lo) / (cy - lo), (d - lo) / (cy - lo)) for a, b, c, d in windows]
        self.m.sheet(name, self.p, P, np.linspace(-1, 1, 9), np.linspace(0, 1, nv), self.t, hs, ref=(0, 1, z + 5), inner=self.lin)
        for h in hs:
            keep = self.m.cur
            self.m.group("window")
            self.m.sheet("cab_rear_glass", "glass", lambda u, v: np.array(P(u, v)) + (0, 0, .012), np.linspace(h[0] - .01, h[1] + .01, 3), np.linspace(h[2] - .01, h[3] + .01, 2), .006, ref=(0, 1, z + 5))
            self.m.cur = keep


def bonnet(m, st, n=4.0, mat="paint", name="bonnet", k=15, cap=(True, True), hinge=True):
    """Solid bonnet through stations (z, half width, bottom y, top y[, exponent]); returns the outer half-width function x(y, z)."""
    st = sorted(st)
    zs = [q[0] for q in st]
    f = [curve([(q[0], q[i]) for q in st]) for i in (1, 2, 3)]
    e = curve([(q[0], q[4] if len(q) > 4 else n) for q in st])
    z = np.linspace(zs[0], zs[-1], max(5, int((zs[-1] - zs[0]) / .14) + 2))
    rings = [[(x, y, q) for x, y in superarch(f[0](q), f[1](q), f[2](q), e(q), k)] for q in z]
    m.loft(name, mat, rings, cap)
    if hinge:
        m.tube(name + "_hinge", "chrome" if hinge == "chrome" else mat, [(0, f[2](q) + .003, q) for q in z], .007, 5)

    def X(y, q):
        t = min(1., max(0., (y - f[1](q)) / (f[2](q) - f[1](q))))
        return f[0](q) * max(0., 1 - t ** e(q)) ** (1 / e(q))
    X.top, X.bot, X.hw = f[2], f[1], f[0]
    return X


def wing(m, name, s, path, xin, xout, mat="paint", lip=.09, crown=.05, n=15, nv=7, t=.022, skirt=.55):
    """Swept mudguard: path [(z, y)] of the crown from front to rear; xin/xout may be curves over the path parameter 0..1."""
    q = spline(path, n)
    tan = np.gradient(q, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    nrm = np.stack([-tan[:, 1], tan[:, 0]], 1)
    c = q.mean(0)
    if ((q - c) * nrm).sum() > 0:
        nrm = -nrm                                      # towards the wheel
    xi = curve(xin) if isinstance(xin, list) else (xin if callable(xin) else lambda u: xin)
    xo = curve(xout) if isinstance(xout, list) else (xout if callable(xout) else lambda u: xout)
    lp = curve(lip) if isinstance(lip, list) else (lambda u: lip)

    def P(u, v):
        k = u * (n - 1); i = min(n - 2, int(k)); f = k - i
        z, y = lerp(q[i], q[i + 1], f)
        nz, ny = lerp(nrm[i], nrm[i + 1], f)
        w = max(0., (v - skirt) / (1 - skirt))
        d = lp(u) * (1 - math.sqrt(max(0, 1 - w * w))) + crown * (1 - math.sin(min(1, v / skirt) * math.pi / 2)) * 1.0
        x = lerp(xi(u), xo(u), v if v < skirt else skirt + (1 - skirt) * math.sin(w * math.pi / 2))
        return s * x, y + ny * d, z + nz * d
    m.sheet(name, mat, P, np.linspace(0, 1, n), np.linspace(0, 1, nv), t, ref=(0, c[1] - .1, c[0]))
    return P
