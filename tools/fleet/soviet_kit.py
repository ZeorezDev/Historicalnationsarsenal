"""Soviet shipwright kit (0.12.0 Phase V): hull dressing, gunhouses, funnels, masts, derricks, furnished
compartments and below-deck spaces. Units are blocks, +Z bow, +X port, y = 0 waterline; all values are fictional
gameplay dimensions. Built on the same Layout / loft / room primitives as the German fleet.
"""
import math
from naval_build import Layout, ring, tbox, tcyl
from fleet.common import (standard_naval_palette, interp_profile, build_lofted_hull, add_walkable_room,
                          add_helm_console, add_ladder, add_lifeboat, add_bow_anchor_gear)

BOW, STERN, PORT, STBD = (-145, 145), (35, 325), (15, 165), (-165, -15)

# Half-breadth curves as fractions of half length / half beam: the visible difference between hull families.
FORMS = {
    'gangut': [(-1, .05), (-.97, .30), (-.90, .56), (-.78, .80), (-.6, .95), (-.4, 1), (.3, 1), (.5, .95), (.68, .78), (.82, .53), (.93, .25), (.985, .07), (1, .02)],
    'dreadnought': [(-1, .10), (-.96, .38), (-.88, .64), (-.74, .87), (-.55, .98), (-.35, 1), (.38, 1), (.58, .93), (.74, .74), (.87, .46), (.96, .17), (1, .02)],
    'soyuz': [(-1, .20), (-.96, .42), (-.86, .66), (-.70, .86), (-.48, .98), (-.28, 1), (.22, 1), (.42, .93), (.60, .74), (.77, .46), (.90, .20), (.98, .06), (1, .02)],
    'cruiser': [(-1, .34), (-.95, .56), (-.84, .78), (-.64, .94), (-.42, 1), (.22, 1), (.42, .94), (.60, .77), (.76, .52), (.89, .25), (.97, .09), (1, .02)],
    'svetlana': [(-1, .08), (-.96, .34), (-.87, .62), (-.70, .86), (-.48, .98), (-.28, 1), (.30, 1), (.50, .92), (.68, .70), (.83, .42), (.94, .17), (1, .02)],
    'destroyer': [(-1, .34), (-.95, .56), (-.85, .77), (-.66, .93), (-.42, 1), (.22, 1), (.42, .94), (.60, .77), (.76, .53), (.89, .26), (.97, .09), (1, .02)],
    'novik': [(-1, .10), (-.96, .36), (-.87, .62), (-.68, .87), (-.42, 1), (.24, 1), (.46, .90), (.64, .70), (.80, .44), (.92, .19), (1, .02)],
    'merchant': [(-1, .24), (-.965, .48), (-.88, .74), (-.70, .95), (-.5, 1), (.5, 1), (.70, .92), (.84, .69), (.94, .35), (.985, .12), (1, .04)],
    'liberty': [(-1, .34), (-.96, .62), (-.86, .86), (-.70, .99), (-.5, 1), (.62, 1), (.76, .92), (.88, .66), (.96, .32), (1, .05)],
    'liner': [(-1, .26), (-.96, .46), (-.86, .70), (-.68, .91), (-.45, 1), (.30, 1), (.50, .94), (.68, .74), (.83, .46), (.94, .19), (1, .03)],
    'ice': [(-1, .16), (-.96, .42), (-.87, .70), (-.70, .92), (-.45, 1), (.30, 1), (.52, .95), (.70, .79), (.85, .52), (.95, .24), (1, .06)],
    'river': [(-1, .46), (-.95, .72), (-.82, .92), (-.6, 1), (.55, 1), (.74, .88), (.88, .60), (.96, .30), (1, .08)],
    'barge': [(-1, .62), (-.95, .84), (-.85, .98), (-.7, 1), (.78, 1), (.9, .86), (.97, .60), (1, .42)],
    'boat': [(-1, .74), (-.86, .88), (-.6, .97), (-.3, 1), (.15, 1), (.40, .92), (.62, .72), (.80, .44), (.93, .17), (1, .03)],
    'trawler': [(-1, .22), (-.95, .50), (-.84, .76), (-.64, .94), (-.4, 1), (.35, 1), (.56, .92), (.73, .72), (.87, .43), (.96, .17), (1, .04)],
    'fisher': [(-1, .80), (-.92, .90), (-.78, .97), (-.6, 1), (.32, 1), (.54, .92), (.72, .72), (.87, .43), (.96, .17), (1, .04)],
    'monitor': [(-1, .50), (-.95, .74), (-.83, .92), (-.65, 1), (.55, 1), (.72, .90), (.86, .63), (.95, .32), (1, .08)],
}


class Ship:
    """A lofted hull plus the deck/width functions every fitting is placed with."""

    def __init__(self, id, half, hw, keel, d, form, palette, fd=None, fb=None, sheer=0., boarding=None, **hull):
        L = self.L = Layout(id)
        standard_naval_palette(L, **palette)
        L.mat('ensign', '#f2f0ea', 'flag', f='navy')
        L.mat('red_flag', '#b3261c', 'flag', f='merchant')
        L.mat('tarp', '#5d6650', 'steeldeck')
        L.mat('blanket', '#6d7480', 'canvas')
        L.mat('lamp', '#fff2c0', 'paint')
        self.h, self.hw, self.keel, self.d = half, hw, keel, d
        self.fd, self.fb, self.sheer = (d if fd is None else fd), (half * .3 if fb is None else fb), sheer
        self.step = fd is not None
        self.boarding = boarding or (-half * .56, -half * .46)
        widths = [(round(t * half, 3), max(.03, f * hw)) for t, f in FORMS[form]]
        for c in hull.pop('cuts', ()):                       # exact stations where the shell is opened for a sunken compartment
            if all(abs(c - z) > 1e-6 for z, _ in widths): widths = sorted(widths + [(c, interp_profile(widths, c))])
        self.stern_cut, self.bow_cut = hull.pop('stern_cut', half * .16), hull.pop('bow_cut', half * .16)
        self.w = build_lofted_hull(L, widths, keel, d, fdeck=fd, fbreak=self.fb, stern_cut=self.stern_cut, bow_cut=self.bow_cut,
                                   atlantic_sheer=sheer, boarding_z=self.boarding, **hull)
        for lo in L.lofts: lo.update(boot=.03, stripe=.03)   # antifouling meets the topsides exactly at the waterline knuckle
        self.flare = hull.get('flare', 1.08) if hull.get('flare_from') is not None else 1.0
        self.flare_from = hull.get('flare_from') if hull.get('flare_from') is not None else 1e9
        self.rail_h = hull.get('rail_h', .80)
        self.bilge = hull.get('bilge_factor', .38)

    def dk(self, z):
        base = self.fd if self.step and z > self.fb else self.d
        if self.sheer > 0 and z > self.fb:
            u = (z - self.fb) / max(1., self.h - self.fb)
            return base + self.sheer * u * u
        return base

    def inner(self, z, y):
        """Half-breadth of the underwater body at height y, including bilge radius and rising stem / stern."""
        w, k, h = self.w(z), self.keel, self.h
        if z < -h + self.stern_cut: k += (-h + self.stern_cut - z) / self.stern_cut * abs(k) * .68
        elif z > h - self.bow_cut: k += (z - h + self.bow_cut) / self.bow_cut * abs(self.keel) * .62
        w /= self.flare if z > self.flare_from else 1
        b = min(abs(self.keel) * .58, (self.dk(z) - k) * self.bilge)
        return interp_profile([(k, 0), (k + .03, w * .46), (k + b * .45, w * .86), (k + b, w * .98), (.08, w), (self.dk(z), self.w(z))], y)

    def side(self, z, y):
        """Half-breadth of the shell plating at height y above the waterline."""
        w = self.w(z)
        if z <= self.flare_from: return w
        t = max(0, min(1, (y - .08) / max(.1, self.dk(z) - .08)))
        return w / self.flare + (w - w / self.flare) * t


# --------------------------------------------------------------------------------------------- oriented members
def strut(L, g, name, mat, a, b, r, r2=None, sides=8, cap=None):
    """Round member from point a to point b (legs, booms, stays, shafts)."""
    dx, dy, dz = (b[i] - a[i] for i in range(3))
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    ax = math.degrees(math.asin(max(-1, min(1, dz / ln))))
    bz = math.degrees(math.atan2(-dx, dy)) if abs(dx) + abs(dy) > 1e-6 else 0
    L.cyl(g, name, mat, *[(a[i] + b[i]) / 2 for i in range(3)], r, ln, axis='y', sides=sides, r2=r2, cap=cap, rot=(ax, 0, bz))


def hull_plate(S, z, y0, y1, length, mat, name='nameplate', both=True, t=.035):
    """Thin panel following the shell plating (ship's names, draught marks)."""
    L = S.L
    y = (y0 + y1) / 2
    a, b = S.side(z - length / 2, y), S.side(z + length / 2, y)
    ang = math.degrees(math.atan2(b - a, length))
    for s in ((1, -1) if both else (1,)):
        c = s * ((a + b) / 2 + t * .35)
        L.box('hull', name, mat, c - t, y0, z - length / 2, c + t, y1, z + length / 2, rot=(0, s * ang, 0), origin=(c, y, z))


def lettering(S, text, z, size=.42, color='#f2efe4', back=None, y=None, mat='hullname'):
    L = S.L
    ln = max(size * 1.6, len(text) * size * .74)
    L.mat(mat, back or L.mats['hull']['c'], 'name', t=text, a=round(ln / size, 3), k=color)
    top = S.dk(z) - .16 if y is None else y + size
    hull_plate(S, z, top - size, top, ln, mat)


def ensign(S, mat='ensign', staff=2.3, y=None, z=None):
    L, z = S.L, -S.h + .34 if z is None else z
    y = S.dk(z) if y is None else y
    L.cyl('deckgear', 'ensign_staff', 'wood', 0, y + staff / 2 - .03, z, .04, staff + .06, axis='y', sides=8, r2=.025)
    L.box('deckgear', 'ensign', mat, -.018, y + staff * .5, z - staff * .74, .018, y + staff * .96, z - .02)


# --------------------------------------------------------------------------------------------- hull dressing
def scuttles(S, z0, z1, step, y, r=.10, skip=()):
    """Rows of brass-rimmed scuttles set into the plating."""
    z = z0
    while z <= z1 + 1e-6:
        if not any(a <= z <= b for a, b in skip) and y < S.dk(z) - r - .12:
            for s in (1, -1):
                x = s * S.side(z, y)
                S.L.cyl('hull', 'scuttle', 'brass', x, y, z, r, .075, axis='x', sides=10, cap='glasspane')
        z += step


def bollards(S, zs, r=.09):
    L = S.L
    for z in zs:
        y, x = S.dk(z), S.w(z) - .34
        if x < .3: continue
        for s in (1, -1):
            L.box('deckgear', 'bitt_plate', 'metal', s * x - r * 1.6, y - .03, z - r * 2, s * x + r * 1.6, y + .045, z + .30 + r * 2)
            for dz in (0, .30):
                L.cyl('deckgear', 'bitt', 'metal', s * x, y + .20, z + dz, r, .36, axis='y', sides=10)
                L.cyl('deckgear', 'bitt_cap', 'metal', s * x, y + .39, z + dz, r * 1.28, .05, axis='y', sides=10)


def fairleads(S, zs):
    for z in zs:
        y, x = S.dk(z), S.w(z) - .10
        for s in (1, -1):
            S.L.box('deckgear', 'fairlead', 'metal', s * x - .07, y - .03, z - .18, s * x + .07, y + .09, z + .18)
            for dz in (-.14, .14):
                S.L.cyl('deckgear', 'fairlead_roller', 'metal', s * x, y + .15, z + dz, .05, .16, axis='y', sides=8)


def cowl(L, x, y, z, h=.9, r=.13, mat='super', g='deckgear', mouth='red', turn=1):
    L.cyl(g, 'vent_trunk', mat, x, y + h / 2 - .02, z, r, h, axis='y', sides=10)
    L.cyl(g, 'vent_cowl', mat, x, y + h + r * .5, z + turn * r * .55, r * 1.25, r * 2.5, axis='z', sides=10,
          r2=r * 1.75 if turn > 0 else r * 1.25, cap=mouth) if turn > 0 else \
        L.cyl(g, 'vent_cowl', mat, x, y + h + r * .5, z - r * .55, r * 1.75, r * 2.5, axis='z', sides=10, r2=r * 1.25, cap=mouth)


def mushroom(L, x, y, z, r=.17, g='deckgear'):
    L.cyl(g, 'mushroom_trunk', 'super_dark', x, y + .15, z, r * .7, .34, axis='y', sides=10)
    L.cyl(g, 'mushroom_head', 'super', x, y + .36, z, r * 1.25, .12, axis='y', sides=12, r2=r * .8)


def hatch(L, x, y, z, w=.9, l=.9, h=.22, mat='super_dark', g='deckgear', cover='steeldeck', solid=True):
    L.box(g, 'hatch_coaming', mat, x - w / 2, y - .03, z - l / 2, x + w / 2, y + h, z + l / 2, solid=solid)
    L.box(g, 'hatch_cover', cover, x - w / 2 + .05, y + h - .01, z - l / 2 + .05, x + w / 2 - .05, y + h + .06, z + l / 2 - .05)
    for s in (-1, 1):
        L.box(g, 'hatch_hinge', 'metal', x + s * w * .3 - .05, y + h, z - l / 2 - .03, x + s * w * .3 + .05, y + h + .09, z - l / 2 + .07)


def reel(L, x, y, z, w=.7, r=.24, g='deckgear', mat='rope'):
    """Mooring wire / hose reel in its frame."""
    for s in (-1, 1):
        L.box(g, 'reel_frame', 'metal', x + s * w / 2 - .04, y - .03, z - r * .8, x + s * w / 2 + .04, y + r * 1.35, z + r * .8)
        L.cyl(g, 'reel_flange', 'metal', x + s * w * .38, y + r * 1.2, z, r * 1.1, .05, axis='x', sides=12)
    L.cyl(g, 'reel_drum', mat, x, y + r * 1.2, z, r * .82, w, axis='x', sides=12)


def locker(L, x, y, z, w=.9, h=.6, l=.5, g='deckgear', mat='super_dark', solid=True):
    L.box(g, 'ready_locker', mat, x - w / 2, y - .03, z - l / 2, x + w / 2, y + h, z + l / 2, solid=solid)
    L.box(g, 'ready_lid', 'metal', x - w / 2 - .03, y + h - .02, z - l / 2 - .03, x + w / 2 + .03, y + h + .05, z + l / 2 + .03)


def lifebuoy(L, x, y, z, side, g='super'):
    ring(L, g, 'lifebuoy', 'red', x + side * .05, y, z, .21, .075, axis='x', n=10)


def raft(L, x, y, z, w=.8, l=1.3, g='amid'):
    for s in (-1, 1):
        L.cyl(g, 'raft_tube', 'canvas', x + s * w / 2, y + .13, z, .13, l, axis='z', sides=8)
        L.cyl(g, 'raft_end', 'canvas', x, y + .13, z + s * l / 2, .13, w, axis='x', sides=8)
    L.box(g, 'raft_grid', 'grating', x - w / 2, y + .06, z - l / 2, x + w / 2, y + .12, z + l / 2)


def dress(S, bitts, vents=(), hatches=(), lockers=(), reels=(), mushrooms=()):
    bollards(S, bitts)
    fairleads(S, [z + .9 for z in bitts])
    for x, z in vents: cowl(S.L, x, S.dk(z), z)
    for x, z in hatches: hatch(S.L, x, S.dk(z), z)
    for x, z in lockers: locker(S.L, x, S.dk(z), z)
    for x, z in reels: reel(S.L, x, S.dk(z), z)
    for x, z in mushrooms: mushroom(S.L, x, S.dk(z), z)


def anchors(S, z_wind, z_anchor, scale=1.0):
    """Windlass with gypsies, chain to hawse pipes and both bower anchors; the starboard one is the animated group."""
    L, y = S.L, S.dk(z_wind)
    add_bow_anchor_gear(L, y, z_wind, z_anchor, x_anchor=-(S.side(z_anchor, S.dk(z_anchor) - .6) + .06))
    x = S.side(z_anchor, S.dk(z_anchor) - .6) + .06
    ay = S.dk(z_wind) - .45
    L.box('hull', 'anchor_shank_p', 'metal', x - .07, ay - .82, z_anchor - .07, x + .07, ay + .08, z_anchor + .07)
    L.box('hull', 'anchor_flukes_p', 'metal', x - .32, ay - .90, z_anchor - .09, x + .32, ay - .70, z_anchor + .09)
    for s in (1, -1):
        hx = S.side(z_anchor, ay)
        L.cyl('hull', 'hawse_lip', 'metal', s * (hx - .02), ay + .06, z_anchor, .17 * scale, .16, axis='x', sides=12, cap='rubber')
        L.cyl('deckgear', 'gypsy', 'metal', s * .40, y + .24, z_wind, .19, .16, axis='x', sides=12)
        L.box('deckgear', 'chain_stopper', 'metal', s * .34 - .09, y - .02, (z_wind + z_anchor) / 2 - .16, s * .34 + .09, y + .13, (z_wind + z_anchor) / 2 + .16)


def running_gear(S, screws=2, spread=.42, r=.6, rudders=1, blades=3, z_prop=None, z_rud=None, y=None, rudder_x=None, keels=True):
    """Shafts, A-brackets, bossings, screws (prop / propL / propR groups) and rudder(s)."""
    L, h = S.L, S.h
    y = S.keel * .56 if y is None else y
    zp = -h + S.stern_cut * .72 if z_prop is None else z_prop
    zr = -h + S.stern_cut * .30 if z_rud is None else z_rud

    def screw(g, x, y, z, hand):
        L.pivots[g] = [round(x, 3), round(y, 3), round(z, 3)]
        L.cyl(g, 'screw_boss', 'bronze', x, y, z, r * .26, r * .62, axis='z', sides=10)
        L.cyl(g, 'screw_cone', 'bronze', x, y, z - r * .42, r * .10, r * .26, axis='z', sides=10, r2=r * .25)
        for k in range(blades):
            L.box(g, 'screw_blade', 'bronze', x - r * .20, y + r * .15, z - r * .06, x + r * .20, y + r, z + r * .06,
                  rot=(0, hand * 26, k * 360 / blades), origin=(x, y, z))
    if screws in (1, 3):
        cy, cz = y - (.1 if screws == 3 else 0), zp - (.3 if screws == 3 else 0)
        screw('prop', 0, cy, cz, 1)
        strut(L, 'hull', 'centre_shaft', 'metal', (0, cy, cz + r * .2), (0, cy + .12, cz + S.stern_cut * .75), r * .13)
        L.box('hull', 'stern_post', 'hull_plain', -.09, cy + r * 1.06, cz - .10, .09, max(.12, cy + r * 1.7), cz + S.stern_cut * .6)
    if screws >= 2:
        sx = S.hw * spread
        for s, g in ((-1, 'propL'), (1, 'propR')):
            screw(g, s * sx, y, zp, s)
            strut(L, 'hull', 'shaft', 'metal', (s * sx, y, zp + r * .2), (s * sx * .92, y + .16, zp + S.stern_cut * .95), r * .12)
            for a in (-.24, .24):
                strut(L, 'hull', 'a_bracket', 'metal', (s * sx, y, zp + r * .55), (s * sx + a, min(-.1, y + r * 1.25 + .35), zp + r * .6), .05)
    ry, rh = y + .1, r * 1.35
    L.pivots['rudder'] = [0., round(ry, 3), round(zr, 3)]
    for x in ((0,) if rudders == 1 else (-(rudder_x or S.hw * spread * .55), rudder_x or S.hw * spread * .55)):
        L.box('rudder', 'rudder_blade', 'boot', x - .08, ry - rh, zr - r * 1.15, x + .08, ry + rh * .62, zr + r * .22)
        L.cyl('rudder', 'rudder_stock', 'metal', x, ry + rh * .8, zr, .07, rh * 1.0, axis='y', sides=8)
    for x in (S.hw * .62, -S.hw * .62) if keels else ():
        L.box('hull', 'bilge_keel', 'boot', x * 1.18 - .05, S.keel * .80, -h * .42, x * 1.18 + .05, S.keel * .62, h * .34,
              rot=(0, 0, 38 if x > 0 else -38))


# --------------------------------------------------------------------------------------------- funnels and masts
def funnel(L, z, y, ht, r, rake=0., r2=None, cap='flat', band=None, x=0., ell=1, mat='funnel', bend=None, pipes=2, solid=True, g='amid'):
    """Raked (degrees aft) or trunked funnel with base skirt, stiffening hoops, steam pipes, rungs and a black cap.
    bend=(height fraction, degrees) kinks the upper trunk aft, the mark of the modernised Marat and Oktyabrskaya Revolyutsiya."""
    r2 = r if r2 is None else r2
    def run(x0, y0, z0, h, deg, ra, rb, name, m):
        t = math.radians(deg)
        end = (x0, y0 + h * math.cos(t), z0 - h * math.sin(t))
        strut(L, g, name, m, (x0, y0, z0), end, ra, rb, sides=18, cap='rubber')
        return end
    L.cyl(g, 'funnel_skirt', 'super_dark', x, y + .13, z, r * 1.18, .30, axis='y', sides=18, r2=r * 1.04)
    p = (x, y, z)
    parts = [(ht, rake, r, r2)] if not bend else [(ht * bend[0], rake, r, r), (ht * (1 - bend[0]) * 1.15, bend[1], r * 1.01, r2)]
    for i, (h, deg, a, b) in enumerate(parts):
        q = run(*p, h, deg, a, b, 'funnel', mat)
        t = math.radians(deg)
        for f in (.34, .66):
            c = (p[0], p[1] + h * f * math.cos(t), p[2] - h * f * math.sin(t))
            L.cyl(g, 'funnel_hoop', 'super_dark', *c, (a + (b - a) * f) * 1.035, .07, axis='y', sides=18, rot=(-deg, 0, 0))
        if i == len(parts) - 1:
            def at(f): return (p[0], p[1] + h * f * math.cos(t), p[2] - h * f * math.sin(t))
            if band:
                L.cyl(g, 'funnel_band', band, *at(.80), b * 1.045, h * .15, axis='y', sides=18, rot=(-deg, 0, 0))
            c = at(1.0)
            L.cyl(g, 'funnel_cap', 'stripe', *c, b * (1.10 if cap == 'flat' else 1.16), .26 if cap == 'flat' else .42, axis='y',
                  sides=18, r2=b * (1.10 if cap == 'flat' else .95), cap='rubber', rot=(-deg, 0, 0))
        p = q
    top = p
    for k in range(pipes):
        s = (-1, 1)[k % 2]
        zz = z + (r * 1.12 if k < 2 else -r * 1.12)
        strut(L, g, 'steam_pipe', 'metal', (x + s * r * .32, y, zz), (x + s * r * .32, y + ht * .94, zz - (z - top[2]) * .94), .055)
        L.cyl(g, 'steam_pipe_lip', 'brass', x + s * r * .32, y + ht * .95, zz - (z - top[2]) * .94, .085, .12, axis='y', sides=8)
    for k in range(int(ht / .42)):
        f = (k + .7) * .42 / ht
        if not bend and f < .95:
            L.box(g, 'funnel_rung', 'metal', x - .16, y + ht * f - .02, z - (z - top[2]) * f - r * 1.12, x + .16, y + ht * f + .03, z - (z - top[2]) * f - r * .9)
    if solid: L.solid(x - r * .9, y, min(z, top[2]) - r * .6, x + r * .9, y + ht, z + r * .9)
    return top


def mast(L, z, y, ht, r=.14, kind='pole', yards=((.72, 2.4), (.86, 1.6)), rake=2, spread=.9, x=0., top=None, g='masts', mat='super_dark', wires=()):
    """pole / tripod / goal mast with yards, truck, lights and aerial wires to the given (z, y) points."""
    lean = ht * math.tan(math.radians(rake))
    tip = (x, y + ht, z - lean)
    strut(L, g, 'mast', mat, (x, y - .04, z), tip, r, r * .42, sides=10)
    if kind == 'tripod':
        f = .62
        for s in (-1, 1):
            strut(L, g, 'mast_leg', mat, (x + s * spread, y - .04, z - spread * 1.25), (x, y + ht * f, z - lean * f), r * .72, r * .5)
    for f, w in yards:
        yy, zz = y + ht * f, z - lean * f
        strut(L, g, 'yard', 'metal', (x - w, yy, zz), (x + w, yy, zz), .05)
        for s in (-1, 1): L.cyl(g, 'yard_block', 'metal', x + s * w * .94, yy - .08, zz, .06, .14, axis='y', sides=6)
    L.cyl(g, 'truck', 'brass', *tip, .085, .10, axis='y', sides=8)
    L.box(g, 'masthead_light', 'lamp', x - .08, y + ht * .55, z - lean * .55 + r * .4, x + .08, y + ht * .55 + .18, z - lean * .55 + r + .14)
    if top:
        f, tw = top
        L.cyl(g, 'fighting_top', 'super', x, y + ht * f, z - lean * f, tw, .62, axis='y', sides=14, cap='grating')
        L.cyl(g, 'top_roof', 'super_dark', x, y + ht * f + .74, z - lean * f, tw * 1.08, .09, axis='y', sides=14)
        for k in range(4):
            a = k * math.pi / 2 + .78
            L.box(g, 'top_post', 'metal', x + math.cos(a) * tw * .85 - .03, y + ht * f + .28, z - lean * f + math.sin(a) * tw * .85 - .03,
                  x + math.cos(a) * tw * .85 + .03, y + ht * f + .72, z - lean * f + math.sin(a) * tw * .85 + .03)
    for wz, wy in wires:
        for s in (-1, 1):
            strut(L, g, 'aerial', 'metal', (x + s * .5 * yards[0][1], y + ht * yards[0][0], z - lean * yards[0][0]), (s * .25, wy, wz), .018, sides=5)
    return tip


def shrouds(L, x, y, z, top, w, n=3, g='masts'):
    for s in (-1, 1):
        for k in range(n):
            strut(L, g, 'shroud', 'metal', (x + s * w, y, z - .5 * (k + .4)), (x + s * .06, top, z), .018, sides=5)


def derrick(L, x, y, z, ht, reach, aim, r=.13, g='amid', boom_up=.55, mat='metal'):
    """King post, cleats, topped boom, purchase wire and cargo hook. aim: degrees from the bow, counter-clockwise."""
    a = math.radians(aim)
    tip = (x + math.sin(a) * reach, y + ht * boom_up + reach * .42, z + math.cos(a) * reach)
    L.cyl(g, 'king_post', mat, x, y + ht / 2 - .03, z, r, ht + .06, axis='y', sides=10, r2=r * .75)
    L.cyl(g, 'king_post_cap', 'metal', x, y + ht + .04, z, r * 1.25, .12, axis='y', sides=10)
    strut(L, g, 'boom', mat, (x, y + ht * .24, z), tip, r * .62, r * .42)
    strut(L, g, 'topping_lift', 'metal', (x, y + ht, z), tip, .022, sides=5)
    strut(L, g, 'cargo_wire', 'metal', tip, (tip[0], tip[1] - reach * .28, tip[2]), .02, sides=5)
    L.box(g, 'cargo_hook', 'metal', tip[0] - .07, tip[1] - reach * .28 - .20, tip[2] - .07, tip[0] + .07, tip[1] - reach * .28 + .02, tip[2] + .07)
    L.solid(x - r, y, z - r, x + r, y + min(ht, 3), z + r)


def lattice(L, x, y, z, ht, w0, w1, g='masts', mat='super_dark'):
    c = lambda f, sx, sz: (x + sx * (w0 + (w1 - w0) * f), y + ht * f, z + sz * (w0 + (w1 - w0) * f))
    n = max(2, int(ht / 1.1))
    for sx in (-1, 1):
        for sz in (-1, 1): strut(L, g, 'lattice_leg', mat, c(0, sx, sz), c(1, sx, sz), .055)
    for k in range(n):
        f0, f1 = k / n, (k + 1) / n
        for s in (-1, 1):
            strut(L, g, 'lattice_brace', mat, c(f0, -s, s), c(f1, s, s), .03, sides=6)
            strut(L, g, 'lattice_brace', mat, c(f0, s, -s), c(f1, s, s), .03, sides=6)
            strut(L, g, 'lattice_ring', mat, c(f1, -1, s), c(f1, 1, s), .03, sides=6)
            strut(L, g, 'lattice_ring', mat, c(f1, s, -1), c(f1, s, 1), .03, sides=6)


def searchlight(L, x, y, z, r=.24, g='super', aim=1):
    L.cyl(g, 'projector_stand', 'super_dark', x, y + r * .7, z, r * .4, r * 1.5, axis='y', sides=8)
    L.cyl(g, 'projector', 'metal', x, y + r * 2.1, z, r, r * 1.5, axis='z', sides=12, cap='lamp')


def rangefinder(L, x, y, z, w=2.2, r=.52, g='super', solid=False, tiers=1):
    """Soviet KDP director: drum, armoured hood and long-base rangefinder arms."""
    L.cyl(g, 'kdp_drum', 'super', x, y + .34, z, r, .72, axis='y', sides=14)
    L.cyl(g, 'kdp_hood', 'turret', x, y + .92, z, r * 1.12, .52, axis='y', sides=14, r2=r * .86)
    L.cyl(g, 'kdp_arms', 'super_dark', x, y + .92, z, .13, w, axis='x', sides=10, cap='glasspane')
    for s in (-1, 1): L.box(g, 'kdp_eye', 'turret', x + s * w * .46 - .13, y + .76, z - .16, x + s * w * .46 + .13, y + 1.08, z + .16)
    if solid: L.solid(x - r, y, z - r, x + r, y + 1.2, z + r)


def boat(S, x, y, z, length=2.8, half=.40, deck=None, cover=None, g='amid', hull='white'):
    add_lifeboat(S.L, g, x, y, z, length=length, half_w=half, hull_mat=hull, deck_top=cover or 'tarp', deck_y=deck)
    for dz in (-length * .28, length * .28):
        S.L.box(g, 'boat_chock', 'wood', x - half * .8, (deck if deck is not None else y) - .01, z + dz - .06, x + half * .8, y + .12, z + dz + .06)


def torpedo_tubes(L, y, z, tubes=3, length=3.0, g='amid', x=0., aim=0):
    w = tubes * .29
    L.cyl(g, 'tt_ring', 'metal', x, y + .06, z, .62, .14, axis='y', sides=16)
    L.cyl(g, 'tt_base', 'super_dark', x, y + .22, z, .48, .30, axis='y', sides=14)
    L.box(g, 'tt_cradle', 'super_dark', x - w / 2, y + .30, z - length * .22, x + w / 2, y + .44, z + length * .22)
    for k in range(tubes):
        tx = x + (k - (tubes - 1) / 2) * .29
        L.cyl(g, 'tt_tube', 'super', tx, y + .56, z, .135, length, axis='z', sides=10, cap='rubber')
        for f in (-.42, -.1, .3): L.cyl(g, 'tt_band', 'metal', tx, y + .56, z + f * length, .15, .07, axis='z', sides=10)
        L.cyl(g, 'tt_door', 'brass', tx, y + .56, z - length / 2 - .03, .11, .08, axis='z', sides=10)
    L.box(g, 'tt_sight', 'super', x - .30, y + .68, z - length * .10, x + .30, y + 1.06, z + .20)
    L.solid(x - w / 2, y, z - length / 2, x + w / 2, y + 1.05, z + length / 2)


def seaplane(L, x, y, z, span=3.3, g='amid', mat='super', yaw=0):
    """Beriev KOR-1 shipboard biplane with central float on its launching cradle, nose forward."""
    L.cyl(g, 'kor_fuselage', mat, x, y + 1.02, z, .15, 2.4, axis='z', sides=10, r2=.25)
    L.cyl(g, 'kor_engine', 'metal', x, y + 1.02, z + 1.30, .29, .34, axis='z', sides=12, r2=.23, cap='rubber')
    L.box(g, 'kor_blade', 'wood', x - .56, y + .97, z + 1.48, x + .56, y + 1.07, z + 1.52)
    for yy, w, zz in ((.84, span * .92, .32), (1.62, span, .52)):
        L.box(g, 'kor_wing', mat, x - w / 2, y + yy, z + zz - .34, x + w / 2, y + yy + .07, z + zz + .34)
    for s in (-1, 1):
        for zz in (.18, .62): strut(L, g, 'kor_strut', 'metal', (x + s * span * .36, y + .88, z + zz), (x + s * span * .36, y + 1.64, z + zz + .1), .025, sides=6)
        strut(L, g, 'kor_cabane', 'metal', (x + s * .16, y + 1.16, z + .5), (x + s * .24, y + 1.64, z + .55), .025, sides=6)
        L.cyl(g, 'kor_tip_float', 'red', x + s * span * .40, y + .62, z + .3, .08, .62, axis='z', sides=8)
        strut(L, g, 'kor_tip_strut', 'metal', (x + s * span * .40, y + .64, z + .3), (x + s * span * .40, y + .88, z + .3), .025, sides=6)
        L.box(g, 'kor_star', 'red', x + s * span * .30 - .14, y + 1.685, z + .38, x + s * span * .30 + .14, y + 1.70, z + .66)
    L.box(g, 'kor_tail', mat, x - .56, y + 1.05, z - 1.28, x + .56, y + 1.11, z - .88)
    L.box(g, 'kor_fin', 'red', x - .035, y + 1.06, z - 1.34, x + .035, y + 1.62, z - .86)
    L.cyl(g, 'kor_float', mat, x, y + .50, z + .22, .13, 2.3, axis='z', sides=10, r2=.17)
    for zz in (-.3, .7): strut(L, g, 'kor_float_strut', 'metal', (x, y + .56, z + zz), (x, y + .92, z + zz), .045, sides=6)
    L.box(g, 'kor_cradle', 'metal', x - .26, y - .02, z - .7, x + .26, y + .42, z + 1.0)


def catapult(L, y, z, length=6.0, plane=True, g='amid', deg=0):
    L.cyl(g, 'catapult_turntable', 'super_dark', 0, y + .20, z, .78, .44, axis='y', sides=18)
    for s in (-1, 1):
        L.box(g, 'catapult_rail', 'metal', s * .34 - .07, y + .52, z - length / 2, s * .34 + .07, y + .64, z + length / 2)
        L.box(g, 'catapult_chord', 'metal', s * .34 - .05, y + .38, z - length * .38, s * .34 + .05, y + .44, z + length * .38)
        k = -length * .38
        while k < length * .38 - .5:
            strut(L, g, 'catapult_web', 'metal', (s * .34, y + .41, z + k), (s * .34, y + .56, z + k + .6), .03, sides=6)
            k += .6
    for zz in (-.45, -.2, .2, .45): L.box(g, 'catapult_tie', 'metal', -.36, y + .53, z + zz * length - .05, .36, y + .60, z + zz * length + .05)
    L.solid(-.42, y, z - length / 2, .42, y + .64, z + length / 2)
    if plane: seaplane(L, 0, y + .66, z)


def mines(S, z0, z1, x=None, step=.62):
    """Mine rails with sinkers: scenery without any function."""
    L = S.L
    for s in (-1, 1):
        zz = z0
        for dx in (-.15, .15): L.box('deckgear', 'mine_rail', 'metal', s * x + dx - .025, S.d - .02, z0 - .3, s * x + dx + .025, S.d + .06, z1 + .2)
        while zz <= z1:
            L.box('deckgear', 'mine_sinker', 'metal', s * x - .17, S.d + .05, zz - .19, s * x + .17, S.d + .24, zz + .19)
            L.cyl('deckgear', 'mine', 'stripe', s * x, S.d + .42, zz, .20, .36, axis='y', sides=10, r2=.17)
            zz += step
        L.solid(s * x - .2, S.d, z0 - .2, s * x + .2, S.d + .6, z1 + .2)


def charges(S, z, x=.42, n=3):
    L, y = S.L, S.dk(z)
    for s in (-1, 1):
        for zz in (z, z + n * .31): L.box('deckgear', 'dc_frame', 'metal', s * x - .22, y - .02, zz - .19, s * x + .22, y + .42, zz - .14)
        for dx in (-.18, .18): L.box('deckgear', 'dc_rail', 'metal', s * x + dx - .025, y + .10, z - .19, s * x + dx + .025, y + .15, z + n * .31 - .14)
        for k in range(n): L.cyl('deckgear', 'dc_drum', 'super_dark', s * x, y + .29, z + k * .31, .145, .32, axis='x', sides=10)


# --------------------------------------------------------------------------------------------- gun mounts
def mount(L, style, at, arc, barrels=1, length=2.4, spacing=.42, kind=None, axis=None, elev=(-5, 45), mat='turret', seat_y=.03, blind=0):
    """Soviet gun mounts as abstract gameplay turrets (turret_<i> / barrel_<i>), built facing their stowed bearing.
    mk3: low flat-roofed triple gunhouse of the Gangut type; mk4: British twin; mk5: sloped faceted triple (Kirov);
    b2: closed destroyer twin; shield: curved open-backed shield; open: pedestal; aa: light automatic; tank: BKA turret; cup: G-5 ring mount."""
    spec = dict(mk3=('HEAVY', .82, 2.0), mk4=('HEAVY', .95, 2.0), mk5=('MEDIUM', .74, 1.7), mk6=('HEAVY', 1.0, 2.2), b2=('SECONDARY', .58, 1.2),
                shield=('SECONDARY', .55, 1.0), open=('SECONDARY', .62, .9), aa=('LIGHT', .56, .62), tank=('SECONDARY', .36, .75), cup=('LIGHT', .50, .50), case=('SECONDARY', .42, 1.0))[style]
    kind, axis, seat = kind or spec[0], axis or spec[1], spec[2]
    i, stow = L.gun(kind, at, barrels=barrels, spacing=spacing, length=length, axis=axis, arc=arc, elev=elev, seat_back=seat, seat_y=seat_y)
    if blind: L.guns[i]['blind'] = blind
    if style.startswith('mk'):                               # big gunhouses are entered through the rear door
        a, q = math.radians(stow), length * .46
        L.stations[-1]['at'] = [round(at[0] - math.sin(a) * q, 3), round(at[1] + 1.0, 3), round(at[2] - math.cos(a) * q, 3)]
    x, y, z = at
    t, b = f'turret_{i}', f'barrel_{i}'
    L.pivots[t], L.pivots[b] = [x, y, z], [x, y + axis, z]
    B = lambda n, m, *a, rx=0, g=t: tbox(L, g, n, m, x, y, z, stow, *a, rx=rx)
    C = lambda n, m, *a, g=t, **k: tcyl(L, g, n, m, x, y, z, stow, *a, **k)
    hw = (barrels - 1) * spacing / 2
    br = {'HEAVY': .19, 'MEDIUM': .125, 'SECONDARY': .085, 'LIGHT': .042}[kind]
    if style in ('mk3', 'mk4', 'mk5', 'mk6'):
        w = hw + (.62 if style == 'mk3' else .78 if style in ('mk4', 'mk6') else .54)
        f, a = length * (.36 if style != 'mk4' else .33), length * (.44 if style == 'mk3' else .50)
        top = axis + (.42 if style == 'mk3' else .62 if style == 'mk4' else .52 if style == 'mk5' else .68)
        C('roller_path', 'super_dark', 0, .10, 0, w * .92, .24, axis='y', sides=20)
        B('house', mat, -w, .20, -a, w, top - .10, f * .62)
        if style == 'mk3':                                   # flat box, bevelled corners, three roof hoods
            B('face', mat, -w * .97, .22, f * .60, w * .97, top - .16, f * .92)
            B('roof', 'turret_top', -w * .97, top - .12, -a * .97, w * .97, top, f * .80)
            for s in (-1, 1): B('cheek', mat, s * w * .99 - .06, .22, -a * .86, s * w * .99 + .06, top - .2, f * .46)
            for k in range(3): B('sight_hood', mat, (k - 1) * w * .62 - .16, top - .02, -a * .30, (k - 1) * w * .62 + .16, top + .15, .06)
            B('rf_box', mat, -w * .52, top - .02, -a * .92, w * .52, top + .22, -a * .62)
        else:
            B('glacis', mat, -w * .95, .24, f * .46, w * .95, top - .10, f * .94, rx=-24)
            B('bustle', mat, -w * .84, .28, -a * 1.18, w * .84, top - .16, -a * .96)
            B('roof', 'turret_top', -w * .96, top - .13, -a * .98, w * .96, top, f * .56)
            C('rangefinder', mat, 0, top - .16, -a * .72, .15, w * 2 + .62, axis='x', sides=10, cap='glasspane')
            for s in (-1, 1):
                B('rf_hood', mat, s * (w + .13) - .17, top - .36, -a * .72 - .22, s * (w + .13) + .17, top - .02, -a * .72 + .22)
                B('side_step', 'metal', s * w - .05, .55, -a * .3, s * w + .05, .60, a * .02)
                B('sight_hood', mat, s * w * .66 - .14, top - .02, -.05, s * w * .66 + .14, top + .16, .34)
        B('hatch', 'metal', -.24, top - .01, -a * .56, .24, top + .06, -a * .28)
        B('rear_door', 'door', -.30, .36, -a - (.02 if style == 'mk3' else a * .20), .30, min(top - .2, 1.3), -a * .9)
        L.solid(x - w * .92, y, z - a * .92, x + w * .92, y + top, z + a * .92)
    elif style == 'b2':
        w = hw + .52
        C('roller_path', 'super_dark', 0, .08, 0, w * .92, .20, axis='y', sides=16)
        B('house', mat, -w, .16, -1.12, w, 1.12, .46)
        B('glacis', mat, -w * .95, .20, .30, w * .95, 1.08, .78, rx=-20)
        B('roof', 'turret_top', -w * .96, 1.08, -1.08, w * .96, 1.20, .42)
        B('sight', mat, -w * .8, 1.18, -.36, -w * .4, 1.38, .04)
        B('door', 'door', -.30, .22, -1.16, .30, 1.04, -1.08)
        L.solid(x - w, y, z - 1.0, x + w, y + 1.2, z + 1.0)
    elif style == 'shield':
        w = max(.56, hw + .48)
        C('pedestal', 'super_dark', 0, .12, 0, w * .74, .26, axis='y', sides=14)
        C('trunnion_post', 'metal', 0, axis * .55, 0, .17, axis, axis='y', sides=10)
        B('platform', 'grating', -w * .9, .20, -.86, w * .9, .27, .50)
        B('shield_face', mat, -w, .22, .50, w, axis + .24, .60)
        B('shield_brow', mat, -w * .99, axis + .15, .34, w * .99, axis + .62, .44, rx=-32)
        B('shield_roof', mat, -w * .97, axis + .54, -.62, w * .97, axis + .62, .30)
        for s in (-1, 1):
            B('shield_side', mat, s * w - .05, .22, -.56, s * w + .05, axis + .56, .56)
            B('shield_wing', mat, s * w - .045, .42, -.86, s * w + .045, axis + .40, -.52)
            B('layer_seat', 'metal', s * w * .62 - .12, .52, -.44, s * w * .62 + .12, .58, -.18)
            B('sight_port', 'metal', s * w * .62 - .11, axis + .22, .54, s * w * .62 + .11, axis + .38, .64)
        B('loading_tray', 'brass', -.10, axis - .16, -.92, .10, axis - .08, -.30)
    elif style == 'open':
        C('pedestal', 'super_dark', 0, .08, 0, .46, .18, axis='y', sides=14)
        C('cone', mat, 0, axis * .5, 0, .27, axis * .95, axis='y', sides=12, r2=.17)
        for s in (-1, 1):
            B('trunnion', 'metal', s * (hw + .19) - .05, axis - .24, -.20, s * (hw + .19) + .05, axis + .14, .22)
            C('hand_wheel', 'brass', s * (hw + .30), axis - .10, -.16, .11, .04, axis='x', sides=10)
            B('foot_rest', 'metal', s * .36 - .14, .20, -.62, s * .36 + .14, .25, -.20)
        B('half_shield_p', mat, .15 + hw, axis - .20, .26, .62 + hw, axis + .40, .32)
        B('half_shield_s', mat, -.62 - hw, axis - .20, .26, -.15 - hw, axis + .40, .32)
        B('foot_beam', 'metal', -.42, .16, -.40, .42, .22, -.28)
    elif style in ('aa', 'cup'):
        if style == 'cup':
            C('ring', 'metal', 0, .10, 0, .44, .22, axis='y', sides=14)
            C('cupola', mat, 0, .26, 0, .40, .20, axis='y', sides=14)
        else:
            C('base', 'metal', 0, .06, 0, .38, .14, axis='y', sides=12)
            C('column', mat, 0, axis * .5, 0, .15, axis * .96, axis='y', sides=10, r2=.10)
        B('yoke', 'metal', -hw - .15, axis - .24, -.12, hw + .15, axis - .14, .16)
        for s in (-1, 1):
            B('yoke_arm', 'metal', s * (hw + .12) - .035, axis - .24, -.12, s * (hw + .12) + .035, axis + .10, .16)
            B('gunner_seat', 'metal', s * .30 - .10, .30, -.42, s * .30 + .10, .36, -.18)
            B('seat_arm', 'metal', s * .20 - .16, .24, -.32, s * .20 + .16, .30, -.24)
        B('seat_post', 'metal', -.05, .10 if style == 'aa' else .20, -.34, .05, .30, .02)
        B('plate', mat, -hw - .40, axis - .20, .24, hw + .40, axis + .34, .29)
        for s in (-1, 1): B('plate_stay', 'metal', s * (hw + .12) - .025, axis - .18, .10, s * (hw + .12) + .025, axis - .13, .26)
    elif style == 'case':
        C('casemate_shield', mat, 0, axis, 0, .56, .98, axis='y', sides=16)
        C('casemate_band', 'metal', 0, axis - .45, 0, .59, .08, axis='y', sides=16)
        B('port_lid', 'metal', -.26, axis + .28, .42, .26, axis + .36, .72)
    elif style == 'tank':
        C('race', 'metal', 0, .05, 0, .62, .14, axis='y', sides=18)
        C('turret_body', mat, 0, .36, 0, .60, .56, axis='y', sides=8, r2=.45)
        B('bustle', mat, -.38, .20, -.78, .38, .58, -.30)
        C('hatch', 'turret_top', -.14, .66, -.14, .21, .07, axis='y', sides=12)
        C('periscope', 'metal', .20, .70, .12, .055, .16, axis='y', sides=8)
        B('mantlet', 'metal', -.20, axis - .19, .38, .20, axis + .19, .62)
        L.solid(x - .5, y, z - .5, x + .5, y + .68, z + .5)
    for k in range(barrels):
        o = (k - (barrels - 1) / 2) * spacing
        cl = length * (.24 if kind != 'LIGHT' else .36)
        tbox(L, b, 'breech', 'metal', x, y, z, stow, o - br * 1.5, axis - br * 1.5, -length * (.16 if kind != 'LIGHT' else .22), o + br * 1.5, axis + br * 1.5, cl)
        s0 = cl - .03
        tcyl(L, b, 'jacket', 'metal', x, y, z, stow, o, axis, s0 + length * .16, br * 1.28, length * .32, axis='z', sides=12, r2=br * 1.08)
        tcyl(L, b, 'tube', 'metal', x, y, z, stow, o, axis, (s0 + length) / 2, br, length - s0, axis='z', sides=12, r2=br * .74)
        tcyl(L, b, 'muzzle', 'metal', x, y, z, stow, o, axis, length - .07, br * .92, .14, axis='z', sides=12, cap='rubber')
        if kind in ('HEAVY', 'MEDIUM'):
            tcyl(L, b, 'blast_bag', 'canvas', x, y, z, stow, o, axis, cl + .06, br * 1.9, .24, axis='z', sides=12, r2=br * 1.35)
        if kind == 'LIGHT': tbox(L, b, 'clip', 'brass', x, y, z, stow, o - .035, axis + .04, -.10, o + .035, axis + .24, .06)
    return i


# --------------------------------------------------------------------------------------------- compartments
def furnish(L, g, kind, x0, y, z0, x1, z1):
    """Fits out a compartment against its side walls and leaves the centre passage clear. Returns usable points."""
    ln = z1 - z0
    if kind in ('mess', 'quarters'):
        z = z0 + .75
        while z + 1.75 < z1 - .1:
            for lvl in (.30, 1.12):
                L.box(g, 'bunk', 'wood', x1 - .72, y + lvl, z, x1 - .02, y + lvl + .09, z + 1.7, solid=lvl < 1)
                L.box(g, 'mattress', 'blanket', x1 - .70, y + lvl + .08, z + .04, x1 - .06, y + lvl + .20, z + 1.66)
                L.box(g, 'pillow', 'white', x1 - .62, y + lvl + .19, z + 1.30, x1 - .14, y + lvl + .27, z + 1.60)
            for zz in (z + .02, z + 1.64): L.box(g, 'bunk_post', 'metal', x1 - .74, y, zz, x1 - .67, y + 1.62, zz + .05)
            z += 2.1
        z = z0 + .85
        while z + 1.3 < z1 - .2:
            L.box(g, 'table_top', 'wood', x0 + .04, y + .70, z, x0 + .74, y + .78, z + 1.2, solid=True)
            L.box(g, 'table_leg', 'metal', x0 + .60, y, z + .55, x0 + .67, y + .71, z + .62)
            L.cyl(g, 'mug', 'brass', x0 + .34, y + .83, z + .35, .05, .11, axis='y', sides=8)
            L.box(g, 'plate', 'white', x0 + .25, y + .775, z + .66, x0 + .47, y + .80, z + .88)
            L.box(g, 'bench', 'wood', x0 + .10, y, z + 1.32, x0 + .70, y + .40, z + 1.60, solid=True)
            z += 2.3
    elif kind == 'engine':
        m, cx = (z0 + z1) / 2, 0
        half = min(max(.45, ln * .5 - 1.15), 2.6)
        e = .52 if x1 > 1.45 else max(.22, x1 - .88)
        L.box(g, 'engine_bed', 'metal', -e, y, m - half, e, y + .26, m + half)
        L.solid(-e, y, m - half, e, y + 1.45, m + half)
        n = max(2, int(half / .55))
        for k in range(n):
            zz = m - half + (k + .5) * 2 * half / n
            L.box(g, 'engine_column', 'engine', -e * .77, y + .24, zz - half / n * .74, e * .77, y + .92, zz + half / n * .74)
            L.cyl(g, 'cylinder', 'engine', 0, y + 1.12, zz, e * .58, .46, axis='y', sides=12, cap='metal')
            L.cyl(g, 'cylinder_head', 'brass', 0, y + 1.38, zz, e * .46, .10, axis='y', sides=12)
            strut(L, g, 'steam_branch', 'brass', (e * .38, y + 1.36, zz), (e * .8, y + 1.62, zz), .05)
        strut(L, g, 'steam_main', 'brass', (e * .8, y + 1.62, m - half), (e * .8, y + 1.62, m + half), .08)
        for zz in (m - half * .5, m + half * .5): L.cyl(g, 'pressure_gauge', 'white', x0 + .05, y + 1.38, zz, .14, .06, axis='x', sides=12)
        L.box(g, 'switchboard', 'super_dark', x0 + .01, y + .5, m - half * .8, x0 + .09, y + 1.16, m + half * .8)
        for k in range(5): L.box(g, 'switch', 'brass', x0 + .08, y + .72, m - half * .6 + k * half * .3 - .03, x0 + .13, y + .92, m - half * .6 + k * half * .3 + .03)
        L.box(g, 'tool_chest', 'red', x0 + .06, y, z1 - 1.0, x0 + .36, y + .62, z1 - .25)
    elif kind == 'cargo':
        z, k = z0 + .30, 0
        while z + 1.0 < z1 - .2:
            for s in (-1, 1):
                w = min(.95, (x1 - x0) * .26)
                a = x1 - .04 - w if s > 0 else x0 + .04
                ht = (.72, .95, .58)[(k + (s > 0)) % 3]
                L.box(g, 'crate', 'wood', a, y, z, a + w, y + ht, z + .95, solid=True)
                for zz in (z + .12, z + .80): L.box(g, 'crate_batten', 'wood_door', a - .02, y + .02, zz - .05, a + w + .02, y + ht + .02, zz + .05)
                if k % 2: L.cyl(g, 'barrel', 'wood_door', a + w / 2, y + ht + .24, z + .48, .22, .50, axis='y', sides=12, cap='metal')
            z += 1.35; k += 1
    elif kind == 'saloon':
        z = z0 + .7
        while z + 1.0 < z1 - .3:
            for s in (-1, 1):
                xw = x1 - .06 if s > 0 else x0 + .06
                a, b = sorted((xw, xw - s * .52))
                L.box(g, 'sofa', 'sofa', a, y, z, b, y + .42, z + 1.0, solid=True)
                L.box(g, 'sofa_back', 'sofa', *(sorted((xw, xw - s * .12))[0], y + .41, z + .02, sorted((xw, xw - s * .12))[1], y + .92, z + .98))
            z += 1.75
        L.box(g, 'carpet', 'carpet', -.34, y + .012, z0 + .35, .34, y + .035, z1 - .35)
    elif kind == 'fish':
        z, w = z0 + .3, min(.9, (x1 - x0) * .28)
        while z + .8 < z1 - .2:
            for s in (-1, 1):
                a = x1 - .04 - w if s > 0 else x0 + .04
                L.box(g, 'fish_bin', 'wood_door', a, y, z, a + w, y + .62, z + .8, solid=True)
                L.box(g, 'ice', 'white', a + .06, y + .60, z + .06, a + w - .06, y + .67, z + .74)
            z += 1.0
    for zz in ([z0 + ln / 2] if ln < 4 else [z0 + ln * .25, z0 + ln * .75]):
        pass


def cabin(S, g, name, x, y, z0, z1, kind, h=2.25, wall='super', roof='steeldeck', floor='wooddeck', ports=1.7, seats=0, **kw):
    """Deckhouse compartment: watertight shell, furniture, overhead light, scuttles."""
    L = S.L
    zs = []
    z = z0 + 1.0
    while z < z1 - .7: zs.append(z); z += ports
    add_walkable_room(L, g, name, -x, y, z0, x, y + h, z1, wall_mat=wall, roof_mat=roof, floor_mat=floor, portholes_z=zs, **kw)
    if kind: furnish(L, g, kind, -x + .18, y, z0 + .18, x - .18, z1 - .18)
    L.box(g, 'deckhead_light', 'lamp', -.12, y + h - .21, (z0 + z1) / 2 - .28, .12, y + h - .13, (z0 + z1) / 2 + .28)
    if seats:
        n, z = 0, z0 + 1.38
        while n < seats and z < z1 - .8:
            for s in (-1, 1):
                L.station('seat_passenger', (s * (x - .46), y + .72, z), (s * (x - .46), y + .44, z)); n += 1
            z += 1.75
    return y + h


def below(S, name, x, z0, z1, kind, depth=2.12, hatch_z=None, hatch_x=0., floor_y=None, deck_mat=None, stations=()):
    """Compartment inside the hull under a companion hatch: collision columns are trimmed around it, the deck above stays
    solid, the box is registered as a dry room. Must run before anything else adds solids in this span."""
    L = S.L
    d = min(S.dk(z0), S.dk(z1))
    fy = d - .16 - depth if floor_y is None else floor_y
    assert fy > S.keel + .12, (L.id, name, 'floor through the bottom', fy, S.keel)
    x = min([x] + [S.inner(z, y) - .07 for z in (z0, (z0 + z1) / 2, z1) for y in (fy - .08, d - .1)])
    assert x > .78, (L.id, name, 'too narrow', x)
    if kind == 'engine':                                     # companion comes down in the port gangway
        i = x - .12
        hatch_x = ((.52 if i > 1.45 else max(.22, i - .88)) + i) / 2
    old, L.solids = L.solids, []
    for a, b, c, e, f, g in old:
        if g <= z0 or c >= z1 or f > d + .3 or b >= d - .05:
            L.solids.append([a, b, c, e, f, g]); continue
        if c < z0: L.solid(a, b, c, e, f, z0)
        if g > z1: L.solid(a, b, z1, e, f, g)
        L.solid(a, b, max(c, z0), e, fy, min(g, z1))
    t, top = .12, d - .16
    L.solid(-S.w((z0 + z1) / 2), top, z0, S.w((z0 + z1) / 2), d, z1)
    L.box('below', name + '_floor', 'grating' if kind == 'engine' else 'steeldeck' if kind in ('cargo', 'fish') else 'wooddeck', -x + t, fy - .08, z0 + t, x - t, fy, z1 - t)
    L.box('below', name + '_ceil', 'bulkhead', -x, top, z0, x, d - .045, z1)
    for s in (-1, 1): L.box('below', name + '_side', 'bulkhead', s * x, fy - .08, z0, s * (x - t), top + .02, z1, solid=True)
    L.box('below', name + '_aft', 'bulkhead', -x + t, fy - .08, z0, x - t, top + .02, z0 + t, solid=True)
    L.box('below', name + '_fwd', 'bulkhead', -x + t, fy - .08, z1 - t, x - t, top + .02, z1, solid=True)
    z = z0 + 1.2
    while z < z1 - .4:                                       # frames and beams
        L.box('below', 'deck_beam', 'super', -x + t, top - .09, z - .05, x - t, top + .02, z + .05)
        z += 1.6
    for z in ([(z0 + z1) / 2] if z1 - z0 < 5 else [z0 + (z1 - z0) * .27, z0 + (z1 - z0) * .73]):
        L.box('below', 'deckhead_light', 'lamp', -.12, top - .13, z - .25, .12, top + .02, z + .25)
    furnish(L, 'below', kind, -x + t, fy, z0 + t, x - t, z1 - t)
    hz = z0 + .42 if hatch_z is None else hatch_z            # companion
    hx = hatch_x
    for k in range(int((d - fy) / .29)):
        L.box('below', 'companion_rung', 'metal', hx - .22, fy + .2 + k * .29, z0 + t, hx + .22, fy + .25 + k * .29, z0 + t + .07)
    for s in (-1, 1): L.box('below', 'companion_rail', 'metal', hx + s * .22 - .03, fy, z0 + t, hx + s * .22 + .03, top + .02, z0 + t + .09)
    L.box('deckgear', 'companion_coaming', 'super_dark', hx - .42, d - .03, hz - .42, hx + .42, d + .20, hz + .42)
    L.box('deckgear', 'companion_well', 'rubber', hx - .34, d + .19, hz - .34, hx + .34, d + .215, hz + .34)
    L.box('deckgear', 'companion_lid', 'steeldeck', hx - .40, d + .20, hz - .48, hx + .40, d + .96, hz - .42)
    L.station('ladder', (hx, d + .45, hz), (hx, fy + .03, z0 + .75))
    L.station('ladder', (hx, fy + 1.25, z0 + .28), (hx, d + .24, hz + .02))
    for k, px, pz in stations: L.station(k, (px, fy + 1.05, pz))
    L.rooms.append([round(-x, 3), round(fy - .08, 3), round(z0, 3), round(x, 3), round(d - .02, 3), round(z1, 3)])
    return fy


def bridge_room(S, name, x, y, z0, z1, wings=0., wall='super', h=2.18, wheel=True, open_wings=True, g='bridge', lamp=True):
    L = S.L
    add_walkable_room(L, g, name, -x, y, z0, x, y + h, z1, wall_mat=wall, door_aft=True, windows_front=True, portholes_z=(z1 - .9,) if z1 - z0 > 1.7 else ())
    for s in (-1, 1):                                        # side lights
        z = z1 - 1.5
        while z > z0 + .5:
            L.box(g, 'side_window', 'window', s * x, y + 1.02, z - .26, s * (x + .035), y + 1.60, z + .26)
            z -= .8
    L.box(g, 'sun_visor', 'super_dark', -x, y + 1.80, z1 - .02, x, y + 1.86, z1 + .20)
    if wheel: add_helm_console(L, g, 0, y, z1 - .78)
    L.box(g, 'chart_table', 'wood', x - .60, y, z0 + .28, x - .20, y + .84, min(z0 + 1.2, z1 - 1.1), solid=True)
    L.box(g, 'chart', 'white', x - .57, y + .835, z0 + .34, x - .23, y + .855, min(z0 + 1.1, z1 - 1.2))
    if wings:
        za, zb = max(z0, z1 - 1.9), z1 - .2
        for s in (-1, 1):
            L.box(g, 'wing_deck', 'grating', s * (x - .02), y - .13, za, s * wings, y + .01, zb, solid=True)
            L.box(g, 'wing_front', wall, s * (x + .02), y, zb - .10, s * wings, y + .92, zb, solid=True)
            L.box(g, 'wing_side', wall, s * (wings - .10), y, za, s * wings, y + .92, zb - .09, solid=True)
            strut(L, g, 'wing_stay', 'metal', (s * (x - .02), y - 1.0, zb - .5), (s * (wings - .15), y - .10, zb - .5), .05)
            if lamp: L.box(g, 'side_lamp', 'red' if s > 0 else 'green', s * wings, y + .40, zb - .55, s * (wings + .12), y + .68, zb - .15)
            L.station('seat_lookout', (s * (wings - .5), y + .8, (za + zb) / 2), (s * (wings - .5), y + .04, (za + zb) / 2))
    elif lamp:
        for s in (-1, 1): L.box(g, 'side_lamp', 'red' if s > 0 else 'green', s * x, y + .35, z1 - .5, s * (x + .12), y + .62, z1 - .14)
    return y + h


def rails(L, y, x0, x1, z0, z1, g='super', mat='metal', gaps=(), h=.86, solid=True):
    """Open rail round a deckhouse roof; gaps lists sides left out ('aft','fwd','port','stbd')."""
    def run(ax, a, b, c, name):
        n = max(1, int(round((b - a) / 1.15)))
        for yy in (.44, h):
            if ax == 'z': L.box(g, name, mat, c - .022, y + yy - .022, a, c + .022, y + yy + .022, b)
            else: L.box(g, name, mat, a, y + yy - .022, c - .022, b, y + yy + .022, c + .022)
        for k in range(n + 1):
            p = a + (b - a) * k / n
            if ax == 'z': L.box(g, 'rail_post', mat, c - .03, y - .02, p - .03, c + .03, y + h + .03, p + .03)
            else: L.box(g, 'rail_post', mat, p - .03, y - .02, c - .03, p + .03, y + h + .03, c + .03)
        if solid:
            if ax == 'z': L.solid(c - .04, y, a, c + .04, y + h, b)
            else: L.solid(a, y, c - .04, b, y + h, c + .04)
    if 'port' not in gaps: run('z', z0, z1, x1, 'roof_rail')
    if 'stbd' not in gaps: run('z', z0, z1, x0, 'roof_rail')
    if 'aft' not in gaps: run('x', x0, x1, z0, 'roof_rail')
    if 'fwd' not in gaps: run('x', x0, x1, z1, 'roof_rail')


def boarding(S, zs=None):
    z = sum(S.boarding) / 2 if zs is None else zs
    y, w = S.dk(z), S.w(z)
    for s in (-1, 1):
        S.L.station('ladder', (s * (w + .06), .62, z), (s * (min(S.w(z - .5), w, S.w(z + .5)) - .56), y + .03, z))
        for dz in (-.26, .26): S.L.box('hull', 'side_ladder_rail', 'metal', s * (w - .02), -.35, z + dz - .03, s * (w + .07), y + .05, z + dz + .03)
        k = -.25
        while k < y - .1:
            S.L.box('hull', 'side_ladder_rung', 'metal', s * (w - .02), k, z - .26, s * (w + .065), k + .05, z + .26); k += .3


def casemate(S, z, length=1.7, drop=1.02):
    for s in (1, -1):
        y = S.dk(z) - drop
        mount(S.L, 'case', (s * (S.side(z, y) - .22), y, z), (30, 150) if s > 0 else (-150, -30), length=length, elev=(-5, 25), seat_y=drop + .02)


def barbette(L, z, y0, y1, r, mat='super'):
    L.cyl('hull', 'barbette', mat, 0, (y0 + y1) / 2, z, r, y1 - y0, axis='y', sides=22)
    L.cyl('hull', 'barbette_lip', 'super_dark', 0, y1 - .06, z, r * 1.04, .12, axis='y', sides=22)
    L.solid(-r * .88, y0, z - r * .88, r * .88, y1, z + r * .88)


def platform(L, x0, x1, y, z0, z1, g='super', mat='steeldeck', rail=True, gaps=(), stays=None, h=.86):
    L.box(g, 'platform', mat, x0, y - .13, z0, x1, y, z1, solid=True)
    if rail: rails(L, y, x0 + .05, x1 - .05, z0 + .05, z1 - .05, g=g, gaps=gaps, h=h)
    if stays is not None:
        for x in (x0 + .18, x1 - .18):
            for z in (z0 + .18, z1 - .18): L.cyl(g, 'platform_post', 'metal', x, (stays + y) / 2 - .06, z, .06, y - stays, axis='y', sides=8)


def finish(S, cat, year, mass, speed, hp, rows, height, fuel, burn, oil=True, **kw):
    """Boarding ladders and the abstract gameplay numbers."""
    L, ln, w = S.L, S.h * 2, S.hw
    if not kw.pop('no_boarding', False): boarding(S)
    p = dict(id=L.id, category=cat, year=max(1936, year), length=ln, beam=round(w * 2, 2), draft=round(-S.keel, 2), height=height,
             mass=round(mass), maxSpeed=speed, reverseSpeed=round(min(.12, speed * .38), 3), accel=round(.0034 * (150 / mass) ** .32 * (speed / .3), 5),
             turnRate=round(min(.95, 18 / ln), 3), fuel=fuel, burn=burn, fuelKind='oil' if oil else 'coal', health=hp, cargoRows=rows,
             wake=round(.35 + ln * .0125 + w * .13, 2))
    p.update(kw)
    return L, p


def trunk(S, name, x, z0, z1, fy, top, kind=None, wall='super', windows=True, stations=(), helm=False, hatch_x=0., g='super', out=None, roof='steeldeck', side_windows=True):
    """Low cabin sunk into a small hull: the loft is opened between z0 and z1 (pass both as Ship cuts), side decks are plated back,
    the casing rises to `top` and is entered through its after hatch."""
    L, d, t = S.L, S.dk(z0), .10
    i = next(n for n, l in enumerate(L.lofts) if l['n'].startswith('hull_') and l['sections'][0][0] <= z0 + 1e-6 and l['sections'][-1][0] >= z1 - 1e-6)
    lo = L.lofts[i]; secs = lo['sections']
    a = next(n for n, q in enumerate(secs) if abs(q[0] - z0) < 1e-6); b = next(n for n, q in enumerate(secs) if abs(q[0] - z1) < 1e-6)
    parts = [dict(lo, n=lo['n'] + f'_{k}_{L.n}', sections=q, **extra) for k, (q, extra) in enumerate(((secs[:a + 1], {}), (secs[a:b + 1], dict(deck=None)), (secs[b:], {}))) if len(q) > 1]
    L.lofts[i:i + 1] = parts
    for (za, pa), (zb, pb) in zip(secs[a:b], secs[a + 1:b + 1]):
        for s in (1, -1):
            L.n += 1
            L.polys.append(['hull', f'side_deck_{L.n}', lo['deck'], [[s * x, pa[-1][1], za], [s * pa[-1][0], pa[-1][1], za], [s * pb[-1][0], pb[-1][1], zb], [s * x, pb[-1][1], zb]][::s]])
    assert min(S.inner(z, y) for z in (z0, z1) for y in (fy, d - .05)) > x - .02, (L.id, name, 'cabin wider than the hull', [round(S.inner(z, y), 2) for z in (z0, z1) for y in (fy, d - .05)])
    old, L.solids = L.solids, []
    for A, B, C, D, E, F in old:
        if F <= z0 or C >= z1 or E > d + .3 or B >= d - .05: L.solids.append([A, B, C, D, E, F]); continue
        if C < z0: L.solid(A, B, C, D, E, z0)
        if F > z1: L.solid(A, B, z1, D, E, F)
        c, f = max(C, z0), min(F, z1)
        L.solid(A, B, c, D, fy, f); L.solid(x, fy, c, D, E, f); L.solid(-x, fy, c, A, E, f)
    L.box('below', name + '_floor', 'grating', -x + t, fy - .05, z0 + t, x - t, fy, z1 - t)
    for s in (-1, 1): L.box(g, name + '_side', wall, s * x, fy - .05, z0, s * (x - t), top - .06, z1, solid=True)
    L.box(g, name + '_aft', wall, -x + t, fy - .05, z0, x - t, top - .06, z0 + t, solid=True)
    L.box(g, name + '_fwd', wall, -x + t, fy - .05, z1 - t, x - t, top - .06, z1, solid=True)
    L.box(g, name + '_roof', roof, -x - .05, top - .08, z0 - .05, x + .05, top, z1 + .05, solid=True)
    L.box(g, name + '_door', 'door', -.36, d + .02, z0 - .05, .36, max(d + .5, top - .12), z0 + .01)
    wy = max(d + .12, fy + 1.22)
    if windows and top - .14 > wy + .15:
        for s in (-1, 1):
            L.box(g, 'fwd_window', 'window', s * x * .10, wy, z1 - .005, s * x * .84, min(wy + .5, top - .14), z1 + .03)
            z = z0 + .45
            while side_windows and z < z1 - .4:
                L.box(g, 'side_window', 'window', s * (x - .01), wy, z - .2, s * (x + .03), min(wy + .42, top - .14), z + .2); z += .75
    L.box('below', 'lamp', 'lamp', -.10, top - .13, (z0 + z1) / 2 - .15, .10, top - .07, (z0 + z1) / 2 + .15)
    if kind: furnish(L, 'below', kind, -x + t, fy, z0 + t, x - t, z1 - t)
    if helm: add_helm_console(L, g, 0, fy, z1 - .52)
    o = z0 - .62 if out is None else out
    L.station('ladder', (hatch_x, d + .9, z0 - .04), (hatch_x, fy + .02, z0 + .52))
    L.station('ladder', (hatch_x, fy + 1.1, z0 + .14), (hatch_x, d + .03, o))
    for k, px, py, pz in stations: L.station(k, (px, fy + py, pz))
    L.rooms.append([round(-x, 3), round(fy - .06, 3), round(z0, 3), round(x, 3), round(top - .02, 3), round(z1, 3)])
    return top
