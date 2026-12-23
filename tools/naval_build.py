"""HNA naval engine: one layout per vessel drives BOTH the Blockbench MCP model and the deck collision.

Usage (repository root):
  python -I tools/naval_build.py <hull_id>     writes build/naval/<id>.args.json for
                                               `node tools/bbmcp.mjs execute_script @build/naval/<id>.args.json`
                                               and updates src/main/resources/hna/naval/hulls.json (physics, solids, stations).
Units are blocks. Local frame: +Z bow, +X port, y = 0 waterline. Gameplay values are fictional.
"""
import json, math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HULLS = ROOT / 'src/main/resources/hna/naval/hulls.json'


class Layout:
    def __init__(self, id):
        self.id = id
        self.mats, self.cubes, self.lofts, self.polys, self.cyls = {}, [], [], [], []
        self.pivots, self.solids, self.stations, self.rooms, self.guns = {}, [], [], [], []
        self.n = 0

    def mat(self, name, color, pattern='paint', **kw):
        self.mats[name] = dict(c=color, p=pattern, **kw)

    def box(self, g, name, mat, x0, y0, z0, x1, y1, z1, rot=None, origin=None, solid=False):
        self.n += 1
        row = [g, f'{name}_{self.n}', mat, x0, y0, z0, x1, y1, z1]
        if rot or origin:
            row += list(rot or (0, 0, 0))
            if origin: row += list(origin)
        self.cubes.append(row)
        if solid: self.solid(x0, y0, z0, x1, y1, z1)

    def mirror(self, g, name, mat, x0, y0, z0, x1, y1, z1, solid=False, rot=None):
        """Port (+X) and starboard copy."""
        self.box(g, name + '_p', mat, x0, y0, z0, x1, y1, z1, rot=rot, solid=solid)
        r2 = None if rot is None else (rot[0], -rot[1], -rot[2])
        self.box(g, name + '_s', mat, -x0, y0, z0, -x1, y1, z1, rot=r2, solid=solid)

    def solid(self, x0, y0, z0, x1, y1, z1):
        self.solids.append([round(min(x0, x1), 4), round(min(y0, y1), 4), round(min(z0, z1), 4),
                            round(max(x0, x1), 4), round(max(y0, y1), 4), round(max(z0, z1), 4)])

    def cyl(self, g, name, mat, cx, cy, cz, r, length, axis='y', sides=12, r2=None, cap=None, rot=None):
        self.n += 1
        rx, ry, rz = rot or (0, 0, 0)
        self.cyls.append([g, f'{name}_{self.n}', mat, cx, cy, cz, r, length, axis, sides, r if r2 is None else r2, cap or mat, rx, ry, rz])

    def station(self, kind, at, to=None, ref=None):
        d = dict(kind=kind, at=[round(a, 3) for a in at])
        if to is not None: d['to'] = [round(a, 3) for a in to]
        if ref is not None: d['ref'] = int(ref)
        self.stations.append(d)

    def gun(self, kind, at, barrels=1, spacing=.45, length=2.4, axis=.48, arc=(-145, 145), elev=(-6, 32), seat_back=1.05, seat_y=0.02):
        idx = len(self.guns)
        gx, gy, gz = at
        self.guns.append(dict(kind=kind, at=[round(gx, 3), round(gy, 3), round(gz, 3)], barrels=barrels,
                              spacing=round(spacing, 3), length=round(length, 3), axis=round(axis, 3),
                              arc=[arc[0], arc[1]], elev=[elev[0], elev[1]]))
        half_arc = abs(arc[1] - arc[0]) * 0.5
        stow = 0.0 if half_arc >= 180 else ((arc[0] + arc[1]) * 0.5 + 180) % 360 - 180
        rad = math.radians(stow)
        sn, cs = math.sin(rad), math.cos(rad)
        self.station('gun', (gx - sn * .25, gy + axis + .15, gz - cs * .25),
                     (gx - sn * seat_back, gy + seat_y, gz - cs * seat_back), ref=idx)
        return idx, stow

    def args(self):
        code = (ROOT / 'tools/naval_blockbench.js').read_text(encoding='utf8')
        return dict(code=code, params=dict(id=self.id, mats=self.mats, cubes=self.cubes, lofts=self.lofts,
                                           polys=self.polys, cyls=self.cyls, pivots=self.pivots))


def ring(L, g, name, mat, cx, cy, cz, r, thick, axis='x', n=10):
    """Lifebuoy-style torus from short cubes around the axis."""
    for k in range(n):
        a = 2 * math.pi * k / n
        seg = 2 * math.pi * r / n * 1.08
        if axis == 'x':   # ring in the YZ plane (hung on a side wall)
            y, z = cy + r * math.sin(a), cz + r * math.cos(a)
            L.box(g, name, mat, cx - thick / 2, y - thick / 2, z - seg / 2, cx + thick / 2, y + thick / 2, z + seg / 2,
                  rot=(-math.degrees(a), 0, 0), origin=(cx, y, z))
        else:             # ring in the XY plane (hung on a fore/aft wall)
            x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            L.box(g, name, mat, x - seg / 2, y - thick / 2, cz - thick / 2, x + seg / 2, y + thick / 2, cz + thick / 2,
                  rot=(0, 0, math.degrees(a) + 90), origin=(x, y, cz))


# ---------------------------------------------------------------------------------------------- harbour tug
def harbour_tug():
    """German steam harbour tug of the late 1930s (representative Hamburg/Bremen type, no company livery).
    Gameplay scale 13 x 4.4 blocks: fits the 5-10 block wide river channels of the 1:500 map."""
    L = Layout('de_harbour_tug')
    L.mat('hull', '#25292c', 'plate'); L.mat('boot', '#7c2b22', 'boot'); L.mat('stripe', '#e4dfd1', 'waterline', c2='#e4dfd1')
    L.mat('deck', '#a7895d', 'deck'); L.mat('steeldeck', '#5d6367', 'steeldeck'); L.mat('super', '#e8e2d2', 'paint')
    L.mat('super2', '#c9c2b2', 'paint'); L.mat('window', '#e8e2d2', 'window'); L.mat('glass', '#b8dcee', 'glass')
    L.mat('porthole', '#e8e2d2', 'porthole'); L.mat('door', '#8a6a48', 'door'); L.mat('rope', '#b59a6a', 'rope')
    L.mat('rubber', '#1c1d1e', 'rubber'); L.mat('wood', '#7b5a3a', 'wood'); L.mat('funnel', '#c4963a', 'funnel')
    L.mat('metal', '#3f4447', 'metal'); L.mat('brass', '#b08d3c', 'metal'); L.mat('red', '#b0382c', 'paint')
    L.mat('green', '#2f8a42', 'paint'); L.mat('white', '#f1eee5', 'paint'); L.mat('canvas', '#8d8879', 'steeldeck')
    L.mat('bronze', '#a57c34', 'metal'); L.mat('engine', '#3b4d45', 'metal')

    half_len, keel, deck, fcle = 6.5, -1.5, 1.0, 1.5
    widths = [(-6.5, 1.55), (-6.2, 1.85), (-5.6, 2.05), (-4.8, 2.18), (-4.0, 2.2), (1.6, 2.2), (2.6, 2.1), (3.4, 1.88),
              (4.2, 1.5), (5.0, 1.02), (5.7, .55), (6.2, .22), (6.5, .05)]

    def width(z):
        for (z0, w0), (z1, w1) in zip(widths, widths[1:]):
            if z0 <= z <= z1: return w0 + (w1 - w0) * (z - z0) / (z1 - z0)
        return .05

    def keel_at(z):
        if z < -5.0: return keel + (-5.0 - z) / 1.5 * 1.0          # counter stern rises to -0.5 at the transom
        if z > 4.4: return keel + (z - 4.4) / 2.1 * .95             # forefoot sweeps up to the stem
        return keel

    def section(z, d):
        w, k = width(z), keel_at(z)
        bilge = min(.9, (d - k) * .4)
        return [z, [[0, k], [w * .42, k + .02], [w * .82, k + bilge * .45], [w * .97, k + bilge], [w, min(d, 0.2)], [w, d]]]

    secs = []
    for z in [-6.5, -6.2, -5.6, -5.0, -4.0, -2.5, -1.0, .5, 1.6, 2.6]: secs.append(section(z, deck))
    for z in [2.6, 3.4, 4.2, 5.0, 5.7, 6.2, 6.5]: secs.append(section(z, fcle))
    L.lofts.append(dict(g='hull', n='hull_shell', m='hull', mb='boot', ms='stripe', boot=-.05, stripe=.12, deck='deck', sections=secs, cap='hull'))

    # collision: hull body per segment (deck height is the floor), bulwark walls along the deck edge
    zs = [-6.5, -6.2, -5.6, -4.8, -4.0, 2.6, 3.4, 4.2, 5.0, 5.7, 6.2]
    for z0, z1 in zip(zs, zs[1:]):
        w = min(width(z0), width(z1)) if z1 > 3 else max(width(z0), width(z1))
        L.solid(-w, keel, z0, w, fcle if z0 >= 2.6 else deck, z1)
    bul_h = .85
    for z0, z1 in zip(zs, zs[1:]):
        d = fcle if z0 >= 2.6 else deck
        wa, wb = width(z0), width(z1)
        ang = math.degrees(math.atan2(wb - wa, z1 - z0))
        top_a, top_b = d + bul_h + max(0, z0 - 2.6) * .06, d + bul_h + max(0, z1 - 2.6) * .06
        zc, wc, ln = (z0 + z1) / 2, (wa + wb) / 2 - .08, math.hypot(z1 - z0, wb - wa) + .06
        for side in (1, -1):
            L.box('hull', 'bulwark', 'hull', side * wc - .08, d, zc - ln / 2, side * wc + .08, (top_a + top_b) / 2, zc + ln / 2,
                  rot=(0, side * ang, 0), origin=(side * wc, d, zc))
            L.box('hull', 'bulwark_rail', 'wood', side * wc - .12, (top_a + top_b) / 2, zc - ln / 2, side * wc + .12, (top_a + top_b) / 2 + .1, zc + ln / 2,
                  rot=(0, side * ang, 0), origin=(side * wc, d, zc))
            lo, hi = min(wa, wb), max(wa, wb)
            L.solid(side * (lo - .16), d, z0, side * hi, d + bul_h, z1)
    # transom bulwark, forecastle break, rubbing strake
    L.box('hull', 'transom_bulwark', 'hull', -1.5, deck, -6.5, 1.5, deck + bul_h, -6.34, solid=True)
    L.box('hull', 'transom_rail', 'wood', -1.55, deck + bul_h, -6.52, 1.55, deck + bul_h + .1, -6.3)
    L.box('hull', 'fcle_break', 'super2', -2.0, deck, 2.5, 2.0, fcle, 2.62)
    for z0, z1 in zip([-6.3, -5.6, -4.0, 1.6, 2.6, 3.4, 4.2, 5.0], [-5.6, -4.0, 1.6, 2.6, 3.4, 4.2, 5.0, 5.7]):
        wa, wb = width(z0) + .06, width(z1) + .06
        ang = math.degrees(math.atan2(wb - wa, z1 - z0))
        zc, wc, ln = (z0 + z1) / 2, (wa + wb) / 2, math.hypot(z1 - z0, wb - wa) + .04
        for side in (1, -1):
            L.box('hull', 'rubbing_strake', 'wood', side * wc - .07, .55, zc - ln / 2, side * wc + .07, .75, zc + ln / 2,
                  rot=(0, side * ang, 0), origin=(side * wc, .65, zc))
    # bow fender (rope pudding) and side tyre fenders
    L.box('hull', 'bow_fender', 'rope', -.32, .25, 6.25, .32, 1.55, 6.72, rot=(-14, 0, 0), origin=(0, .9, 6.45))
    L.box('hull', 'bow_fender_top', 'rope', -.55, 1.35, 5.95, .55, 1.75, 6.55)
    for z in (-4.4, -2.6, -.8, 1.0):
        for side in (1, -1):
            L.cyl('hull', 'tyre_fender', 'rubber', side * 2.32, .55, z, .3, .16, axis='x', sides=10)
            L.box('hull', 'fender_rope', 'rope', side * 2.27 - .02, .8, z - .02, side * 2.27 + .02, deck + bul_h, z + .02)

    # ---------------------------------------------------------------- deckhouse (engine room) with doors
    hx0, hx1, hz0, hz1, top = -1.6, 1.6, -2.4, 1.6, 3.4
    t = .2
    L.box('house', 'house_aft_p', 'super', .5, deck, hz0, hx1, top, hz0 + t, solid=True)
    L.box('house', 'house_aft_s', 'super', hx0, deck, hz0, -.5, top, hz0 + t, solid=True)
    L.box('house', 'house_aft_lintel', 'super', -.5, deck + 2.1, hz0, .5, top, hz0 + t, solid=True)
    L.box('house', 'house_front', 'super', hx0, deck, hz1 - t, hx1, top, hz1, solid=True)
    L.box('house', 'house_port', 'super', hx1 - t, deck, hz0, hx1, top, hz1, solid=True)
    L.box('house', 'house_stbd_a', 'super', hx0, deck, hz0, hx0 + t, top, -1.6, solid=True)
    L.box('house', 'house_stbd_b', 'super', hx0, deck, -.8, hx0 + t, top, hz1, solid=True)
    L.box('house', 'house_stbd_lintel', 'super', hx0, deck + 2.1, -1.6, hx0 + t, top, -.8, solid=True)
    L.box('house', 'house_coaming', 'super2', hx0 - .02, deck, hz0 - .02, hx1 + .02, deck + .18, hz1 + .02)
    L.box('house', 'door_aft_frame_top', 'metal', -.55, deck + 2.1, hz0 - .04, .55, deck + 2.2, hz0)
    L.box('house', 'door_stbd_open', 'door', hx0 - .9, deck + .02, -.82, hx0 - .06, deck + 2.08, -.76, rot=(0, -8, 0), origin=(hx0 - .06, deck, -.8))
    L.box('house', 'door_aft_open', 'door', .5, deck + .02, hz0 - .9, .56, deck + 2.08, hz0 - .04, rot=(0, -10, 0), origin=(.53, deck, hz0))
    for z in (-1.9, -.1, .9):     # portholes on the port side, and to starboard outside the door
        L.box('house', 'porthole', 'porthole', hx1, 2.2, z - .25, hx1 + .03, 2.7, z + .25)
        if z > -1: L.box('house', 'porthole', 'porthole', hx0 - .03, 2.2, z - .25, hx0, 2.7, z + .25)
    for x in (-.9, .9): L.box('house', 'porthole_front', 'porthole', x - .25, 2.25, hz1, x + .25, 2.75, hz1 + .03)
    # boat deck (roof) and railings, ladder gap aft starboard
    L.box('house', 'boat_deck', 'canvas', -1.8, top, -2.6, 1.8, top + .2, 1.8, solid=True)
    rail_top = top + .2 + .8
    posts = []
    for z in [-2.55 + i * .62 for i in range(8)]:
        posts += [(1.75, z)] + ([(-1.75, z)] if z > -1.9 else [])
    for x in (-.85, -.2, .5, 1.2): posts.append((x, -2.55))
    for x, z in posts: L.box('house', 'rail_post', 'white', x - .03, top + .2, z - .03, x + .03, rail_top, z + .03)
    for y in (rail_top - .04, top + .6):
        L.box('house', 'rail_port', 'white', 1.72, y - .03, -2.58, 1.78, y + .03, 1.75)
        L.box('house', 'rail_stbd', 'white', -1.78, y - .03, -1.9, -1.72, y + .03, 1.75)
        L.box('house', 'rail_aft', 'white', -.9, y - .03, -2.58, 1.78, y + .03, -2.52)
    L.solid(1.72, top + .2, -2.6, 1.8, rail_top, 1.8)
    L.solid(-1.8, top + .2, -1.9, -1.72, rail_top, 1.8)
    L.solid(-.9, top + .2, -2.6, 1.8, rail_top, -2.52)
    # aft ladder on the deckhouse, starboard side
    for y in [deck + .25 + i * .3 for i in range(9)]:
        L.box('house', 'ladder_rung', 'metal', -1.48, y, -2.56, -1.02, y + .05, -2.5)
    for x in (-1.5, -1.02): L.box('house', 'ladder_rail', 'metal', x - .03, deck, -2.58, x + .03, top + 1.0, -2.5)

    # ---------------------------------------------------------------- engine room fittings
    L.box('engine', 'engine_bed', 'metal', -.55, deck, -1.45, .55, deck + .3, .65, solid=True)
    L.box('engine', 'engine_frame', 'engine', -.45, deck + .3, -1.35, .45, deck + 1.1, .55, solid=True)
    for z in (-.95, -.15):
        L.cyl('engine', 'cylinder', 'engine', 0, deck + 1.35, z, .33, .5, axis='y', sides=12, cap='metal')
        L.cyl('engine', 'cylinder_cover', 'brass', 0, deck + 1.65, z, .27, .1, axis='y', sides=12)
    L.solid(-.45, deck + 1.1, -1.35, .45, deck + 1.7, .55)
    L.cyl('engine','pipe_elbow','brass',.3,deck+1.64,-.45,.055,.55)
    L.cyl('engine', 'steam_pipe', 'brass', .3, deck + 1.9, -.5, .07, 1.0, axis='z', sides=8)
    L.box('engine', 'gauge_board', 'wood', 1.35, deck + 1.3, -.4, 1.4, deck + 1.9, .5)
    for z in (-.2, .25): L.cyl('engine', 'gauge', 'white', 1.33, deck + 1.65, z, .11, .04, axis='x', sides=10)
    L.box('engine', 'locker', 'wood', -1.4, deck, .9, -.5, deck + .9, 1.4, solid=True)
    L.box('engine', 'locker_lid', 'metal', -1.42, deck + .9, .88, -.48, deck + .96, 1.42)
    L.box('engine', 'bench', 'wood', .8, deck, .7, 1.4, deck + .45, 1.38, solid=True)
    L.box('engine', 'lamp', 'brass', -.1, top - .2, -.5, .1, top, -.3)

    # ---------------------------------------------------------------- wheelhouse
    wy0, wy1 = top + .2, top + .2 + 2.1
    L.box('bridge', 'wh_aft_p', 'super', .45, wy0, 0, 1.25, wy1, .2, solid=True)
    L.box('bridge', 'wh_aft_s', 'super', -1.25, wy0, 0, -.45, wy1, .2, solid=True)
    L.box('bridge', 'wh_aft_lintel', 'super', -.45, wy0 + 2.0, 0, .45, wy1, .2, solid=True)
    L.box('bridge', 'wh_front_low', 'super', -1.25, wy0, 1.6, 1.25, wy0 + 1.0, 1.8, solid=True)
    L.box('bridge', 'wh_front_high', 'super', -1.25, wy0 + 1.75, 1.6, 1.25, wy1, 1.8, solid=True)
    L.box('bridge', 'wh_side_low', 'super', 1.05, wy0, 0, 1.25, wy0 + 1.0, 1.8, solid=True)
    L.box('bridge', 'wh_side_low', 'super', -1.25, wy0, 0, -1.05, wy0 + 1.0, 1.8, solid=True)
    L.box('bridge', 'wh_side_high', 'super', 1.05, wy0 + 1.75, 0, 1.25, wy1, 1.8, solid=True)
    L.box('bridge', 'wh_side_high', 'super', -1.25, wy0 + 1.75, 0, -1.05, wy1, 1.8, solid=True)
    for x in (-1.25, -.42, .38, 1.17): L.box('bridge', 'wh_mullion', 'super', x, wy0 + 1.0, 1.6, x + .08, wy0 + 1.75, 1.8)
    for z in (0, .86, 1.72):
        for side in (1, -1): L.box('bridge', 'wh_mullion_side', 'super', side * 1.05, wy0 + 1.0, z, side * 1.25, wy0 + 1.75, z + .08)
    L.solid(-1.25, wy0 + 1.0, 1.6, 1.25, wy0 + 1.75, 1.8)
    L.solid(1.05, wy0 + 1.0, 0, 1.25, wy0 + 1.75, 1.8)
    L.solid(-1.25, wy0 + 1.0, 0, -1.05, wy0 + 1.75, 1.8)
    L.box('glass', 'glass_front', 'glass', -1.2, wy0 + 1.0, 1.66, 1.2, wy0 + 1.75, 1.72)
    for side in (1, -1): L.box('glass', 'glass_side', 'glass', side * 1.12, wy0 + 1.0, .05, side * 1.18, wy0 + 1.75, 1.75)
    L.box('bridge', 'wh_roof', 'super2', -1.45, wy1, -.2, 1.45, wy1 + .15, 2.0, solid=True)
    L.box('bridge', 'wh_visor', 'super2', -1.45, wy1 - .12, 1.8, 1.45, wy1, 2.15, rot=(12, 0, 0), origin=(0, wy1, 1.8))
    L.box('bridge', 'wh_floor', 'wood', -1.05, wy0, .2, 1.05, wy0 + .02, 1.6)
    L.box('bridge', 'wh_door_open', 'door', .45, wy0 + .02, -.82, .5, wy0 + 1.98, -.02, rot=(0, -12, 0), origin=(.47, wy0, 0))
    # wheel, binnacle, engine telegraph
    L.box('bridge', 'wheel_pedestal', 'wood', -.15, wy0, 1.25, .15, wy0 + .8, 1.45, solid=True)
    L.cyl('bridge', 'wheel_hub', 'brass', 0, wy0 + 1.05, 1.2, .07, .14, axis='z', sides=8)
    for k in range(8):
        a = k * 45
        L.box("bridge", "wheel_spoke", "wood", -.02, wy0 + 1.05 + .08, 1.17, .02, wy0 + 1.05 + .42, 1.23, rot=(0, 0, a), origin=(0, wy0 + 1.05, 1.2))
    ring(L, 'bridge', 'wheel_rim', 'wood', 0, wy0 + 1.05, 1.2, .33, .05, axis='z', n=12)
    L.cyl('bridge', 'binnacle', 'brass', -.7, wy0 + .55, 1.3, .14, 1.1, axis='y', sides=10)
    L.cyl('bridge', 'telegraph', 'brass', .7, wy0 + .6, 1.3, .1, 1.2, axis='y', sides=8)
    L.cyl('bridge', 'telegraph_dial', 'white', .7, wy0 + 1.25, 1.3, .2, .12, axis='z', sides=12)
    # mast, lamps, searchlight, whistle line
    L.cyl('bridge', 'mast', 'wood', 0, wy1 + 1.35, 1.4, .07, 2.4, axis='y', sides=8, r2=.05)
    L.box('bridge', 'mast_yard', 'wood', -.7, wy1 + 1.9, 1.37, .7, wy1 + 1.96, 1.43)
    L.box('bridge', 'masthead_lamp', 'white', -.07, wy1 + 2.2, 1.45, .07, wy1 + 2.38, 1.6)
    for side in (-1,1):
        L.box('bridge','lamp_arm','metal',side*.96,wy0+1.21,1.29,side*1.3,wy0+1.33,1.39)
    L.box('bridge', 'lamp_port', 'red', 1.25, wy0 + 1.2, 1.2, 1.4, wy0 + 1.45, 1.5)
    L.box('bridge', 'lamp_stbd', 'green', -1.4, wy0 + 1.2, 1.2, -1.25, wy0 + 1.45, 1.5)
    L.cyl('bridge', 'searchlight', 'metal', .6, wy1 + .35, 1.2, .18, .38, axis='z', sides=10, cap='white')
    L.box('bridge', 'searchlight_stand', 'metal', .55, wy1 + .15, 1.15, .65, wy1 + .2, 1.25)
    for side in (1, -1): ring(L, 'bridge', 'lifebuoy', 'red', side * 1.27, wy0 + .5, .9, .25, .07, axis='x', n=10)

    # ---------------------------------------------------------------- funnel, vents, dinghy
    L.cyl('funnel', 'funnel', 'funnel', 0, top + .2 + 1.6, -1.0, .6, 3.2, axis='y', sides=14, r2=.58)
    L.cyl('funnel', 'funnel_rim', 'metal', 0, top + .2 + 3.18, -1.0, .64, .1, axis='y', sides=14)
    L.cyl('funnel', 'funnel_base', 'super2', 0, top + .3, -1.0, .66, .2, axis='y', sides=14)
    L.cyl('funnel', 'steam_pipe', 'brass', 0, top + .2 + 2.0, -1.62, .05, 3.0, axis='y', sides=6)
    L.cyl('funnel', 'whistle', 'brass', 0, top + .2 + 3.55, -1.62, .08, .3, axis='y', sides=8)
    L.solid(-.6, top + .2, -1.6, .6, top + 3.4, -.4)
    for x in (-1.25, 1.25):
        L.cyl('funnel', 'vent', 'super', x, top + .65, -2.05, .14, .9, axis='y', sides=10)
        L.cyl('funnel', 'vent_cowl', 'red', x, top + 1.18, -2.0, .24, .32, axis='z', sides=10, r2=.18)
    L.box('dinghy', 'dinghy_chock', 'wood', .75, top + .2, -2.3, 1.65, top + .35, -2.15)
    L.box('dinghy', 'dinghy_chock', 'wood', .75, top + .2, -.75, 1.65, top + .35, -.6)
    dsec = []
    for z, w in [(-2.5, .3), (-2.3, .42), (-1.6, .46), (-.9, .44), (-.5, .3), (-.3, .05)]:
        dsec.append([z, [[0, top + .35], [w * .7, top + .37], [w, top + .55], [w, top + .82]]])
    L.lofts.append(dict(g='dinghy', n='dinghy_hull', m='white', mb='white', ms='white', boot=-99, stripe=-99, deck='wood', sections=dsec, cap='white', ox=1.2))
    L.solid(.75, top + .2, -2.5, 1.65, top + .85, -.3)

    # ---------------------------------------------------------------- forecastle and aft deck gear
    L.cyl('deckgear', 'windlass_drum', 'metal', 0, fcle + .32, 4.2, .26, 1.0, axis='x', sides=12)
    L.box('deckgear', 'windlass_frame', 'metal', -.55, fcle, 3.95, -.42, fcle + .62, 4.45, solid=True)
    L.box('deckgear', 'windlass_frame', 'metal', .42, fcle, 3.95, .55, fcle + .62, 4.45, solid=True)
    L.solid(-.45, fcle, 3.95, .45, fcle + .6, 4.45)
    for side in (1, -1):
        L.cyl('deckgear', 'gypsy', 'metal', side * .62, fcle + .32, 4.2, .2, .14, axis='x', sides=10)
        L.box('deckgear', 'hawse_pipe', 'metal', side * 1.05 - .1, fcle - .02, 5.0, side * 1.05 + .1, fcle + .03, 5.2)
        for z in (-5.8, -.9 if side > 0 else 2.0, 3.3):
            d = fcle if z > 2.6 else deck
            L.cyl('deckgear', 'bollard', 'metal', side * 1.6, d + .25, z, .12, .5, axis='y', sides=10)
            L.cyl('deckgear', 'bollard', 'metal', side * 1.6, d + .25, z + .36, .12, .5, axis='y', sides=10)
            L.box('deckgear', 'bollard_plate', 'metal', side * 1.6 - .16, d, z - .16, side * 1.6 + .16, d + .04, z + .52)
    L.box('deckgear', 'chain_run', 'metal', -.08, fcle, 4.4, .08, fcle + .04, 5.1)
    L.box('deckgear', 'chain_run', 'metal', -1.0, fcle, 4.9, .08, fcle + .04, 5.05, rot=(0, 25, 0), origin=(-.46, fcle, 4.98))
    # towing hook post with hook, tow rope coil, coal bunker plate
    L.box('deckgear', 'tow_post', 'metal', -.2, deck, -3.4, .2, deck + 1.2, -3.0, solid=True)
    L.box('deckgear', 'tow_beam', 'metal', -.12, deck + 1.0, -3.95, .12, deck + 1.18, -3.0)
    L.box('deckgear', 'tow_hook', 'metal', -.05, deck + .7, -4.0, .05, deck + 1.0, -3.9)
    L.cyl('deckgear', 'rope_coil', 'rope', -.9, deck + .12, -4.8, .45, .24, axis='y', sides=14, cap='rope')
    L.cyl('deckgear', 'rope_coil', 'rope', .9, deck + .12, -4.8, .45, .24, axis='y', sides=14, cap='rope')
    L.cyl('deckgear', 'bunker_plate', 'brass', 1.0, deck + .02, -2.9, .2, .04, axis='y', sides=12)
    L.cyl('deckgear', 'flagstaff', 'wood', 0, deck + 1.3, -6.35, .04, 2.6, axis='y', sides=6)
    L.box('deckgear', 'flag', 'white', -.02, deck + 2.0, -7.1, .02, deck + 2.5, -6.37)
    L.box('deckgear', 'nameboard', 'wood', -.6, top - .65, hz1, .6, top - .35, hz1 + .05)

    # ---------------------------------------------------------------- moving parts: anchor, rudder, propeller
    L.pivots['anchor'] = [-1.12, 1.2, 5.2]
    L.box('anchor', 'anchor_shank', 'metal', -1.2, .45, 5.12, -1.04, 1.25, 5.28)
    L.box('anchor', 'anchor_crown', 'metal', -1.48, .35, 5.12, -.76, .5, 5.28)
    for side in (1, -1):
        L.box('anchor', 'anchor_fluke', 'metal', -1.12 + side * .3 - .1, .4, 5.1, -1.12 + side * .3 + .1, .68, 5.3,
              rot=(0, 0, side * 25), origin=(-1.12 + side * .3, .5, 5.2))
    L.box('anchor', 'anchor_stock', 'metal', -1.14, 1.15, 4.95, -1.1, 1.2, 5.45)
    L.pivots['rudder'] = [0, -.6, -5.9]
    L.box('rudder', 'rudder_blade', 'hull', -.07, -1.35, -6.55, .07, .05, -5.9)
    L.box('rudder', 'rudder_stock', 'metal', -.05, .05, -5.97, .05, .55, -5.87)
    L.box('hull', 'rudder_shoe', 'hull', -.08, -1.45, -6.55, .08, -1.35, -5.1)
    L.box('hull', 'stern_post', 'hull', -.1, -1.45, -5.15, .1, -.4, -4.95)
    L.pivots['prop'] = [0, -.82, -5.45]
    L.cyl('prop', 'prop_hub', 'bronze', 0, -.82, -5.45, .14, .34, axis='z', sides=10)
    for k in range(4):
        a = k * 90 + 45
        L.box('prop', 'prop_blade', 'bronze', -.07, -.82, -5.5, .07, -.82 + .6, -5.4, rot=(0, 25, a), origin=(0, -.82, -5.45))
    L.cyl('hull', 'shaft', 'metal', 0, -.82, -5.1, .06, .5, axis='z', sides=8)

    # ---------------------------------------------------------------- stations and rooms (interaction + docs)
    L.station('helm', (0, wy0 + 1.1, 1.25), (0, wy0 + .02, .75))
    L.station('ladder', (-1.25, 2.4, -2.62), (-1.25, top + .22, -2.15))
    L.station('ladder', (-1.25, top + .8, -2.55), (-1.25, deck + .01, -3.0))
    L.station('ladder', (2.35, .75, -3.6), (1.45, deck + .01, -3.6))
    L.station('ladder', (-2.35, .75, -3.6), (-1.45, deck + .01, -3.6))
    L.station('cargo', (-.95, deck + 1.0, 1.15))
    L.station('fuel', (1.0, deck + .1, -2.9))
    L.station('anchor', (0, fcle + .4, 4.2))
    L.station('repair', (0, deck + 1.5, -.55))
    L.station('info', (0, top - .5, hz1 + .1))
    L.rooms += [[hx0, deck, hz0, hx1, top, hz1], [-1.25, wy0, 0, 1.25, wy1, 1.8]]
    physics = dict(id=L.id, category='civilian', year=1936, length=13.0, beam=4.4, draft=1.5, height=wy1 + 2.6,
                   mass=180, maxSpeed=.22, reverseSpeed=.1, accel=.0022, turnRate=.6, fuel=24000, burn=1.0, fuelKind='coal',
                   health=180, cargoRows=1, wake=1.0)
    return L, physics


# ---------------------------------------------------------------------------------------------- naval turret & fitting builders
def _turn_pt(gx, gy, gz, stow, lx, ly, lz):
    rad = math.radians(stow)
    sn, cs = round(math.sin(rad), 6), round(math.cos(rad), 6)
    return gx + lx * cs + lz * sn, gy + ly, gz - lx * sn + lz * cs


def tbox(L, g, name, mat, gx, gy, gz, stow, x0, y0, z0, x1, y1, z1, rx=0):
    """Box in turret-local coordinates (+Z = firing direction, +X = turret port), turned to stowed heading (0/90/-90/180)."""
    cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    hx, hy, hz = abs(x1 - x0) / 2, abs(y1 - y0) / 2, abs(z1 - z0) / 2
    wx, wy, wz = _turn_pt(gx, gy, gz, stow, cx, cy, cz)
    s = round(((stow + 180) % 360) - 180)
    if abs(s) == 90:
        rot = (0, 0, -rx if s > 0 else rx) if rx else None
        L.box(g, name, mat, wx - hz, wy - hy, wz - hx, wx + hz, wy + hy, wz + hx, rot=rot, origin=(wx, wy, wz) if rot else None)
    else:
        rot = (rx if s == 0 else -rx, 0, 0) if rx else None
        L.box(g, name, mat, wx - hx, wy - hy, wz - hz, wx + hx, wy + hy, wz + hz, rot=rot, origin=(wx, wy, wz) if rot else None)


def tcyl(L, g, name, mat, gx, gy, gz, stow, lx, ly, lz, r, length, axis='z', sides=10, r2=None, cap=None):
    """Cylinder in turret-local coordinates (+Z = firing direction), turned to stowed heading."""
    wx, wy, wz = _turn_pt(gx, gy, gz, stow, lx, ly, lz)
    s = round(((stow + 180) % 360) - 180)
    if axis == 'y':
        L.cyl(g, name, mat, wx, wy, wz, r, length, axis='y', sides=sides, r2=r2, cap=cap)
    elif axis == 'z':
        if s == 0:
            L.cyl(g, name, mat, wx, wy, wz, r, length, axis='z', sides=sides, r2=r2, cap=cap)
        elif abs(s) == 180:
            L.cyl(g, name, mat, wx, wy, wz, r if r2 is None else r2, length, axis='z', sides=sides, r2=r, cap=cap)
        elif s == 90:
            L.cyl(g, name, mat, wx, wy, wz, r, length, axis='x', sides=sides, r2=r2, cap=cap)
        else:
            L.cyl(g, name, mat, wx, wy, wz, r if r2 is None else r2, length, axis='x', sides=sides, r2=r, cap=cap)
    else:  # axis == 'x'
        waxis = 'z' if abs(s) == 90 else 'x'
        L.cyl(g, name, mat, wx, wy, wz, r, length, axis=waxis, sides=sides, r2=r2, cap=cap)


def build_naval_turret(L, kind, at, barrels=1, spacing=.42, length=2.4, axis=.48, arc=(-145, 145), elev=(-7, 32),
                       style='shield', mat='turret', dark='metal', seat_back=1.05, seat_y=0.02):
    """Constructs a detailed German naval gun mount (turret_<i> + barrel_<i>) matching NavalGunnery.muzzleLocal."""
    idx, stow = L.gun(kind, at, barrels=barrels, spacing=spacing, length=length, axis=axis, arc=arc, elev=elev,
                      seat_back=seat_back, seat_y=seat_y)
    gx, gy, gz = at
    tg, bg = f'turret_{idx}', f'barrel_{idx}'
    L.pivots[tg] = [gx, gy, gz]
    L.pivots[bg] = [gx, gy + axis, gz]

    if style == 'aa':
        # Pedestal AA mount (3.7 cm SK C/30 or 2 cm Flakvierling/Zwilling)
        tcyl(L, tg, 'aa_base', dark, gx, gy, gz, stow, 0, .06, 0, .34, .12, axis='y', sides=10)
        tcyl(L, tg, 'aa_pedestal', mat, gx, gy, gz, stow, 0, axis * .55, 0, .16, axis * .95, axis='y', sides=8, r2=.13)
        tbox(L, tg, 'aa_pintle', dark, gx, gy, gz, stow, -.10, 0, -.10, .10, axis, .10)
        tbox(L, tg, 'aa_yoke_a', dark, gx, gy, gz, stow, .14, axis - .12, -.12, .22, axis + .16, .14)
        tbox(L, tg, 'aa_yoke_b', dark, gx, gy, gz, stow, -.22, axis - .12, -.12, -.14, axis + .16, .14)
        tbox(L, tg, 'aa_shield', mat, gx, gy, gz, stow, -.42, axis - .22, .16, .42, axis + .36, .22, rx=16)
        tbox(L, tg, 'aa_seat', dark, gx, gy, gz, stow, -.22, .24, -.52, .22, .30, -.24)
        tbox(L, tg, 'aa_seat_arm', dark, gx, gy, gz, stow, -.05, .20, -.32, .05, .36, -.08)
        b_rad = .045
    elif style == 'shield':
        # Destroyer / minesweeper open-back sloped gun shield (12.7 cm SK C/34 / 10.5 cm SK C/32)
        hw = max(.58, (barrels - 1) * spacing * .5 + .48)
        tcyl(L, tg, 'barbette', dark, gx, gy, gz, stow, 0, .10, 0, hw * .78, .20, axis='y', sides=12)
        tbox(L, tg, 'turret_pintle', dark, gx, gy, gz, stow, -.24, 0, -.24, .24, .20, .24)
        tbox(L, tg, 'turret_floor', dark, gx, gy, gz, stow, -hw * .88, .16, -.78, hw * .88, .24, .68)
        # Sloped front armour face, side cheeks, roof and open rear fighting compartment
        tbox(L, tg, 'shield_front_low', mat, gx, gy, gz, stow, -hw + .02, .20, .54, hw - .02, axis + .08, .76)
        tbox(L, tg, 'shield_glacis', mat, gx, gy, gz, stow, -hw + .02, axis + .02, .42, hw - .02, axis + .46, .72, rx=24)
        tbox(L, tg, 'shield_side_a', mat, gx, gy, gz, stow, hw - .12, .20, -.68, hw, axis + .44, .66)
        tbox(L, tg, 'shield_side_b', mat, gx, gy, gz, stow, -hw, .20, -.68, -hw + .12, axis + .44, .66)
        tbox(L, tg, 'shield_roof', mat, gx, gy, gz, stow, -hw - .01, axis + .42, -.52, hw + .01, axis + .52, .52)
        tbox(L, tg, 'sight_hood_a', mat, gx, gy, gz, stow, hw - .36, axis + .50, .05, hw - .14, axis + .64, .36)
        tbox(L, tg, 'sight_hood_b', mat, gx, gy, gz, stow, -hw + .14, axis + .50, .05, -hw + .36, axis + .64, .36)
        b_rad = .085
    else:
        # Enclosed armoured Kriegsmarine gunhouse (15 cm, 20.3 cm, 28 cm, 38 cm twin/triple turrets with rangefinder ears)
        hw = max(.85, (barrels - 1) * spacing * .5 + .62)
        hl = max(1.15, length * .42)
        top_y = axis + (.62 if kind == 'SECONDARY' else .82 if kind == 'MEDIUM' else 1.05)
        tcyl(L, tg, 'barbette', mat, gx, gy, gz, stow, 0, .14, 0, hw * .86, .28, axis='y', sides=16)
        tbox(L, tg, 'turret_pintle', dark, gx, gy, gz, stow, -.35, 0, -.35, .35, .26, .35)
        tbox(L, tg, 'gunhouse_core', mat, gx, gy, gz, stow, -hw, .22, -hl * .92, hw, top_y - .12, hl * .68)
        tbox(L, tg, 'gunhouse_glacis', mat, gx, gy, gz, stow, -hw * .96, .24, hl * .56, hw * .96, top_y - .08, hl * .98, rx=28)
        tbox(L, tg, 'gunhouse_rear', mat, gx, gy, gz, stow, -hw * .88, .26, -hl * 1.12, hw * .88, top_y - .12, -hl * .86)
        tbox(L, tg, 'gunhouse_roof', mat, gx, gy, gz, stow, -hw * .98, top_y - .14, -hl * .95, hw * .98, top_y, hl * .66)
        if kind in ('HEAVY', 'MEDIUM'):
            rf_w = hw + .38
            tcyl(L, tg, 'rangefinder_tube', mat, gx, gy, gz, stow, 0, top_y - .26, -hl * .55, .16, rf_w * 2, axis='x', sides=10, cap='white')
            tbox(L, tg, 'rf_hood_a', mat, gx, gy, gz, stow, hw - .05, top_y - .42, -hl * .75, rf_w + .04, top_y - .08, -hl * .35)
            tbox(L, tg, 'rf_hood_b', mat, gx, gy, gz, stow, -rf_w - .04, top_y - .42, -hl * .75, -hw + .05, top_y - .08, -hl * .35)
        L.solid(gx - hw * .9, gy, gz - hl * .9, gx + hw * .9, gy + top_y, gz + hl * .9)
        b_rad = .10 if kind == 'SECONDARY' else .14 if kind == 'MEDIUM' else .20

    # Elevating & recoiling cradle + barrels (tips land exactly at z = +length in turret-local coordinates)
    for b in range(barrels):
        off = (b - (barrels - 1) / 2.0) * spacing
        # Blast bag / trunnion sleeve
        tbox(L, bg, 'breech_sleeve', dark, gx, gy, gz, stow,
             off - b_rad * 1.7, axis - b_rad * 1.6, -.28, off + b_rad * 1.7, axis + b_rad * 1.6, length * .26)
        # Main tapered steel barrel from z = 0.16 to z = length
        blen = length - .16
        tcyl(L, bg, 'gun_barrel', dark, gx, gy, gz, stow,
             off, axis, .16 + blen / 2, b_rad * 1.18, blen, axis='z', sides=10, r2=b_rad * .86, cap='metal')
        # Muzzle ring at z = length - 0.06
        tcyl(L, bg, 'muzzle_collar', dark, gx, gy, gz, stow,
             off, axis, length - .06, b_rad * .98, .12, axis='z', sides=10, cap='rubber')
    return idx


# ---------------------------------------------------------------------------------------------- Type 1934 destroyer
def z1_1934():
    """German Type 1934 destroyer (Z1 Leberecht Maass class, commissioned 1937).
    Gameplay scale 38.0 x 4.4 blocks: five single 12.7 cm SK C/34 gun mounts (Anton, Bruno, Caesar, Dora, Emil),
    two light AA mounts, two quadruple 53.3 cm torpedo banks, two capped raked funnels, walkable bridge,
    walkable forward chartroom/crew quarters and walkable aft turbine control room."""
    L = Layout('de_z1_1934')
    L.mat('hull', '#8c949c', 'plate'); L.mat('boot', '#782a22', 'boot'); L.mat('stripe', '#25292d', 'waterline', c2='#25292d')
    L.mat('steeldeck', '#4c5258', 'steeldeck'); L.mat('wooddeck', '#9d8258', 'deck'); L.mat('grating', '#5a6066', 'grating')
    L.mat('super', '#9ba3ab', 'paint'); L.mat('super_dark', '#6f777f', 'paint'); L.mat('turret', '#838c94', 'turret')
    L.mat('bulkhead', '#c9c6ba', 'bulkhead', c2='#697176'); L.mat('funnel', '#969ea6', 'funnel')
    L.mat('window', '#9ba3ab', 'window'); L.mat('glass', '#b8dcee', 'glass'); L.mat('porthole', '#9ba3ab', 'porthole')
    L.mat('door', '#747c84', 'door'); L.mat('metal', '#3c4146', 'metal'); L.mat('brass', '#b28f3e', 'metal')
    L.mat('bronze', '#a57c34', 'metal'); L.mat('wood', '#765638', 'wood'); L.mat('white', '#f0ede4', 'paint')
    L.mat('red', '#b2362a', 'paint'); L.mat('green', '#2d8842', 'paint'); L.mat('rubber', '#1b1d1f', 'rubber')
    L.mat('canvas', '#7c7a6e', 'steeldeck'); L.mat('engine', '#3a4a44', 'metal'); L.mat('rope', '#b29868', 'rope')

    keel, mdeck, fdeck = -1.60, 1.10, 1.72
    fbreak = 4.6  # forecastle break z
    widths = [(-19.0, .65), (-18.3, 1.18), (-17.0, 1.58), (-14.8, 1.90), (-11.5, 2.12), (-7.0, 2.20),
              (4.6, 2.20), (8.0, 2.10), (11.2, 1.82), (14.0, 1.38), (16.4, .84), (18.0, .34), (19.0, .05)]

    def width(z):
        for (z0, w0), (z1, w1) in zip(widths, widths[1:]):
            if z0 <= z <= z1: return w0 + (w1 - w0) * (z - z0) / (z1 - z0)
        return .05

    def keel_at(z):
        if z < -15.5: return keel + (-15.5 - z) / 3.5 * 1.15   # destroyer stern sweep above twin screws
        if z > 15.2: return keel + (z - 15.2) / 3.8 * 1.05     # forefoot cut-up to stem
        return keel

    def section(z, d):
        w, k = width(z), keel_at(z)
        flare = 1.06 if z > 8.0 else 1.0
        wl_w = w / flare
        bilge = min(.85, (d - k) * .36)
        return [z, [[0, k], [wl_w * .45, k + .03], [wl_w * .86, k + bilge * .45], [wl_w * .98, k + bilge],
                    [wl_w, 0.05], [w, d]]]

    secs = []
    for z in [-19.0, -18.3, -17.0, -15.5, -13.5, -10.5, -7.0, -3.0, 1.0, fbreak]: secs.append(section(z, mdeck))
    for z in [fbreak, 6.5, 8.8, 11.2, 13.6, 15.8, 17.5, 18.5, 19.0]: secs.append(section(z, fdeck))
    L.lofts.append(dict(g='hull', n='hull_shell', m='hull', mb='boot', ms='stripe', boot=-.12, stripe=.18,
                        deck='steeldeck', sections=secs, cap='hull'))

    # Forecastle break bulkhead + steps port & starboard from main deck (1.10) up to forecastle (1.72)
    fw = width(fbreak) - .04
    L.box('hull', 'fcle_break_wall', 'hull', -fw, mdeck, fbreak - .12, fw, fdeck, fbreak + .04, solid=True)
    for side in (1, -1):
        sx0, sx1 = (1.62, 2.08) if side > 0 else (-2.08, -1.62)
        L.box('hull', 'fcle_step_1', 'grating', sx0, mdeck, fbreak - .68, sx1, mdeck + .31, fbreak - .34, solid=True)
        L.box('hull', 'fcle_step_2', 'grating', sx0, mdeck + .31, fbreak - .34, sx1, fdeck, fbreak, solid=True)

    # Hull deck collision segments + low destroyer safety stanchions/guardrails & bow spray knuckle
    zs = [-18.8, -17.0, -14.8, -11.5, -7.0, fbreak, 8.0, 11.2, 14.0, 16.4, 18.4]
    for z0, z1 in zip(zs, zs[1:]):
        w = min(width(z0), width(z1)) if z1 > 8 else max(width(z0), width(z1))
        L.solid(-w, keel, z0, w, fdeck if z0 >= fbreak else mdeck, z1)

    rail_h = .78
    for z0, z1 in zip(zs, zs[1:]):
        d = fdeck if z0 >= fbreak else mdeck
        wa, wb = width(z0) - .06, width(z1) - .06
        ang = math.degrees(math.atan2(wb - wa, z1 - z0))
        zc, wc, ln = (z0 + z1) / 2, (wa + wb) / 2, math.hypot(z1 - z0, wb - wa)
        for side in (1, -1):
            # Leave boarding gangway gap at z = -14.8..-11.5? Keep stanchions, add boarding ladder station outside
            for y_off in (.38, rail_h):
                L.box('hull', 'guardrail', 'metal', side * wc - .025, d + y_off - .025, zc - ln / 2,
                      side * wc + .025, d + y_off + .025, zc + ln / 2, rot=(0, side * ang, 0), origin=(side * wc, d, zc))
            L.box('hull', 'stanchion', 'metal', side * wc - .03, d, z0 - .03, side * wc + .03, d + rail_h + .04, z0 + .03)
            lo, hi = min(wa, wb), max(wa, wb)
            # Boarding gap at z in [-14.8, -11.5] has lower step-over threshold, rest full rail collision
            if not (-15.0 <= z0 <= -12.0):
                L.solid(side * (lo - .06), d, z0, side * (hi + .04), d + rail_h, z1)
    # Stern rail
    L.box('hull', 'stern_rail_top', 'metal', -.62, mdeck + rail_h - .03, -18.95, .62, mdeck + rail_h + .03, -18.89, solid=True)
    for x in (-.6, 0, .6): L.box('hull', 'stern_stanchion', 'metal', x - .03, mdeck, -18.95, x + .03, mdeck + rail_h + .04, -18.89)

    # Prop guards / rubbing strake along parallel midbody (width == 2.20 across -7.0 .. +4.5)
    for side in (1, -1):
        L.box('hull', 'prop_guard', 'metal', side * 2.13, .35, -7.0, side * 2.30, .48, 4.5)

    # ---------------------------------------------------------------- forward deckhouse (walkable chartroom & crew mess)
    # Spans z = 4.6 .. 9.4 on forecastle (y = 1.72 .. 3.88), width x = -1.56 .. +1.56 (clear inside 2.76 x 2.02 blocks!)
    fx0, fx1, fz0, fz1, ftop = -1.56, 1.56, 4.65, 9.45, 3.88
    wt = .18
    # Aft wall at z = 4.65? Wait: forecastle drops to mdeck at z = 4.6! So let's put the doorway on the PORT and STARBOARD
    # side walkways or forward/aft! Even better: side walkways on forecastle at x = ±1.56..±2.15 AND an aft doorway opening
    # straight onto the main deck via a short companionway step, OR starboard/port forecastle doors + forward passage!
    # Look: at z = 4.65, outside is mdeck (1.10), difference is 0.62 blocks (two clean 0.31 steps right at the door!).
    L.box('super', 'fwd_house_step', 'grating', -.62, mdeck, fz0 - .52, .62, mdeck + .32, fz0 + .05, solid=True)
    L.box('super', 'fwd_house_floor', 'wooddeck', fx0 + wt, fdeck - .02, fz0, fx1 - wt, fdeck + .02, fz1 - .6 - wt)
    L.box('super', 'fwd_aft_p', 'super', .52, fdeck, fz0, fx1, ftop + .02, fz0 + wt, solid=True)
    L.box('super', 'fwd_aft_s', 'super', fx0, fdeck, fz0, -.52, ftop + .02, fz0 + wt, solid=True)
    L.box('super', 'fwd_aft_lintel', 'super', -.52, fdeck + 2.0, fz0, .52, ftop + .02, fz0 + wt, solid=True)
    L.box('super', 'fwd_door_open', 'door', .52, fdeck + .02, fz0 - .78, .58, fdeck + 1.98, fz0 + .02, rot=(0, -14, 0), origin=(.55, fdeck, fz0))
    L.box('super', 'fwd_wall_p', 'super', fx1 - wt, fdeck, fz0 + wt, fx1, ftop + .02, fz1 - .6 - wt, solid=True)
    L.box('super', 'fwd_wall_s', 'super', fx0, fdeck, fz0 + wt, fx0 + wt, ftop + .02, fz1 - .6 - wt, solid=True)
    # Rounded / faceted forward face supporting Bruno gun platform (z = 8.85 .. 11.35)
    L.box('super', 'fwd_front', 'super', fx0, fdeck, fz1 - .6 - wt, fx1, ftop + .02, fz1 - .6, solid=True)
    L.box('super', 'bruno_pedestal', 'super', -1.25, fdeck, fz1 - .62, 1.25, 2.94, 11.35, solid=True)
    L.box('super', 'bruno_nose', 'super', -.92, fdeck, 11.33, .92, 2.94, 11.75, solid=True)
    L.box('super', 'bruno_deck', 'steeldeck', -1.32, 2.92, 8.83, 1.32, 2.98, 11.40, solid=True)
    L.box('super', 'bruno_splinter_p', 'super_dark', 1.24, 2.98, 9.0, 1.32, 3.52, 11.1)
    L.box('super', 'bruno_splinter_s', 'super_dark', -1.32, 2.98, 9.0, -1.24, 3.52, 11.1)
    # Interior fittings of forward chartroom & crew quarters
    L.box('super', 'chart_table', 'wood', -1.34, fdeck, 7.3, -.45, fdeck + .82, 8.5, solid=True)
    L.box('super', 'chart_map', 'white', -1.24, fdeck + .82, 7.45, -.55, fdeck + .85, 8.35)
    L.box('super', 'crew_bunk_low', 'canvas', .58, fdeck + .35, 6.2, 1.34, fdeck + .48, 8.4, solid=True)
    L.box('super', 'crew_bunk_hi', 'canvas', .58, fdeck + 1.18, 6.2, 1.34, fdeck + 1.30, 8.4)
    for z in (6.25, 8.35): L.box('super', 'bunk_post', 'metal', .58, fdeck, z - .04, .66, fdeck + 1.45, z + .04)
    L.box('super', 'ammo_locker', 'metal', -1.34, fdeck, 5.2, -.68, fdeck + 1.05, 6.2, solid=True)
    for z in (5.6, 6.8, 8.0):
        for side in (1, -1):
            L.box('super', 'fwd_porthole', 'porthole', side * (fx1 + .01) - .02, fdeck + 1.05, z - .22,
                  side * (fx1 + .01) + .02, fdeck + 1.49, z + .22)
    # Roof of forward deckhouse = walkable bridge deck (y = 3.88 .. 4.04)
    L.box('bridge', 'bridge_deck', 'wooddeck', -1.85, ftop, 4.5, 1.85, ftop + .16, 8.95, solid=True)

    # ---------------------------------------------------------------- Type 1934 rounded wheelhouse & open bridge wings
    by0, by1 = ftop + .16, ftop + .16 + 2.12
    # Enclosed wheelhouse with open aft doorway onto bridge wing/signal platform
    L.box('bridge', 'wh_aft_p', 'super', .48, by0, 5.55, 1.35, by1, 5.73, solid=True)
    L.box('bridge', 'wh_aft_s', 'super', -1.35, by0, 5.55, -.48, by1, 5.73, solid=True)
    L.box('bridge', 'wh_aft_lintel', 'super', -.48, by0 + 1.96, 5.55, .48, by1, 5.73, solid=True)
    L.box('bridge', 'wh_side_p_low', 'super', 1.17, by0, 5.55, 1.35, by0 + 1.05, 8.25, solid=True)
    L.box('bridge', 'wh_side_s_low', 'super', -1.35, by0, 5.55, -1.17, by0 + 1.05, 8.25, solid=True)
    L.box('bridge', 'wh_side_p_hi', 'super', 1.17, by0 + 1.72, 5.55, 1.35, by1, 8.25, solid=True)
    L.box('bridge', 'wh_side_s_hi', 'super', -1.35, by0 + 1.72, 5.55, -1.17, by1, 8.25, solid=True)
    L.box('bridge', 'wh_front_low', 'super', -1.25, by0, 8.15, 1.25, by0 + 1.05, 8.65, solid=True)
    L.box('bridge', 'wh_front_nose', 'super', -.82, by0, 8.65, .82, by0 + 1.05, 8.88, solid=True)
    L.box('bridge', 'wh_front_hi', 'super', -1.25, by0 + 1.72, 8.15, 1.25, by1, 8.70, solid=True)
    for x in (-1.20, -.45, .45, 1.12):
        L.box('bridge', 'wh_mullion', 'super_dark', x, by0 + 1.05, 8.42, x + .08, by0 + 1.72, 8.66)
    L.box('glass', 'bridge_glass_f', 'glass', -1.18, by0 + 1.05, 8.50, 1.18, by0 + 1.72, 8.56)
    for side in (1, -1):
        L.box('glass', 'bridge_glass_side', 'glass', side * 1.24, by0 + 1.05, 5.75, side * 1.29, by0 + 1.72, 8.20)
        # Bridge wings with splinter shields and navigation lamps
        L.box('bridge', 'wing_floor', 'grating', side * 1.35, ftop, 6.3, side * 2.18, by0, 7.9, solid=True)
        L.box('bridge', 'wing_shield_f', 'super', side * 1.35, by0, 7.76, side * 2.18, by0 + .95, 7.9, solid=True)
        L.box('bridge', 'wing_shield_o', 'super', side * 2.04, by0, 6.3, side * 2.18, by0 + .95, 7.9, solid=True)
        L.box('bridge', 'wing_shield_a', 'super', side * 1.35, by0, 6.3, side * 2.18, by0 + .95, 6.44, solid=True)
        L.box('bridge', 'nav_lamp', 'red' if side > 0 else 'green', side * 2.18, by0 + .55, 7.2, side * 2.28, by0 + .82, 7.55)
        L.cyl('bridge', 'pelorus', 'brass', side * 1.76, by0 + .52, 7.25, .10, 1.0, axis='y', sides=8)
    # Bridge roof & main optical fire-control director (Kommandogerät)
    L.box('bridge', 'wh_roof', 'steeldeck', -1.42, by1, 5.4, 1.42, by1 + .14, 8.75, solid=True)
    L.cyl('bridge', 'director_pedestal', 'super', 0, by1 + .52, 7.2, .52, .76, axis='y', sides=12)
    L.cyl('bridge', 'director_cupola', 'turret', 0, by1 + 1.02, 7.2, .58, .42, axis='y', sides=12)
    L.cyl('bridge', 'director_rf', 'super_dark', 0, by1 + 1.08, 7.25, .12, 2.3, axis='x', sides=8, cap='white')
    # Wheelhouse controls: helm wheel, spokes, binnacle, engine telegraph
    L.box('bridge', 'wheel_stand', 'wood', -.14, by0, 7.66, .14, by0 + 1.08, 7.95, solid=True)
    L.cyl('bridge', 'wheel_hub', 'brass', 0, by0 + 1.02, 7.68, .07, .12, axis='z', sides=8)
    for k in range(8):
        L.box('bridge', 'wheel_spoke', 'wood', -.02, by0 + 1.02, 7.66, .02, by0 + 1.02 + .33, 7.71,
              rot=(0, 0, k * 45), origin=(0, by0 + 1.02, 7.68))
    ring(L, 'bridge', 'wheel_rim', 'wood', 0, by0 + 1.02, 7.68, .30, .045, axis='z', n=12)
    L.cyl('bridge', 'telegraph', 'brass', .62, by0 + .55, 7.75, .09, 1.1, axis='y', sides=8)
    L.cyl('bridge', 'telegraph_dial', 'white', .62, by0 + 1.14, 7.75, .17, .10, axis='z', sides=10)
    L.cyl('bridge', 'binnacle', 'brass', -.62, by0 + .52, 7.75, .12, 1.04, axis='y', sides=10)
    # Exterior ladder from main deck (z = 4.5, stbd) up to bridge deck (y = 4.04)
    for k in range(10):
        L.box('bridge', 'bridge_rung', 'metal', -1.52, mdeck + .28 + k * .29, 4.44, -1.06, mdeck + .33 + k * .29, 4.52)
    for x in (-1.52, -1.06): L.box('bridge', 'bridge_rail', 'metal', x - .03, mdeck, 4.42, x + .03, by0 + .85, 4.53)

    # Fore tripod mast (stepped right behind bridge at z = 5.15, tripod legs anchored into bridge deck!)
    L.cyl('masts', 'foremast', 'super_dark', 0, by1 + 2.45, 5.20, .14, 5.6, axis='y', sides=10, r2=.07, rot=(-5, 0, 0))
    for side in (1, -1):
        L.cyl('masts', 'foremast_strut', 'super_dark', side * .42, by0 + 2.55, 4.92, .08, 5.35, axis='y', sides=8, r2=.055,
              rot=(6, 0, side * 9))
    L.box('masts', 'spotting_top', 'super', -.52, by1 + 3.05, 4.85, .52, by1 + 3.45, 5.38)
    L.box('masts', 'fore_yard_hi', 'metal', -1.55, by1 + 4.35, 4.94, 1.55, by1 + 4.43, 5.02)
    L.box('masts', 'fore_yard_lo', 'metal', -1.95, by1 + 2.65, 5.05, 1.95, by1 + 2.73, 5.13)

    # ---------------------------------------------------------------- funnels, boiler casings, AA deck & torpedo banks
    # Boiler room deckhouse & twin capped raked funnels (z = 4.5 down to -4.6)
    L.box('amid', 'boiler_casing_f', 'super', -1.18, mdeck, .55, 1.18, 2.45, 4.55, solid=True)
    L.cyl('amid', 'funnel_fore', 'funnel', 0, 4.05, 2.35, .74, 3.55, axis='y', sides=14, r2=.68, rot=(-8, 0, 0))
    L.cyl('amid', 'funnel_fore_cap', 'rubber', 0, 5.76, 2.11, .72, .22, axis='y', sides=14, rot=(-8, 0, 0))
    L.cyl('amid', 'funnel_fore_pipe', 'metal', 0, 3.95, 1.58, .08, 3.2, axis='y', sides=8, rot=(-8, 0, 0))
    L.solid(-.82, 2.45, 1.45, .82, 5.85, 3.15)

    # Forward quadruple 53.3 cm torpedo tube bank (z = -0.55)
    L.cyl('amid', 'torp_plinth_f', 'super_dark', 0, mdeck + .22, -.55, .78, .44, axis='y', sides=14)
    for k in range(4):
        tx = (k - 1.5) * .28
        L.cyl('amid', 'torp_tube_f', 'metal', tx, mdeck + .56, -.55, .125, 3.15, axis='z', sides=10, cap='rubber')
    L.box('amid', 'torp_cupola_f', 'super', -.32, mdeck + .68, -.95, .32, mdeck + 1.12, -.35)
    L.solid(-.72, mdeck, -2.05, .72, mdeck + 1.1, .95)

    # Aft boiler casing, AA gallery & second raked funnel (z = -2.2 .. -4.6)
    L.box('amid', 'boiler_casing_a', 'super', -1.25, mdeck, -4.45, 1.25, 2.45, -1.95, solid=True)
    L.box('amid', 'aa_gallery', 'grating', -1.92, 2.33, -3.05, 1.92, 2.45, -1.25, solid=True)
    L.cyl('amid', 'funnel_aft', 'funnel', 0, 3.82, -3.35, .64, 3.10, axis='y', sides=14, r2=.58, rot=(-8, 0, 0))
    L.cyl('amid', 'funnel_aft_cap', 'rubber', 0, 5.31, -3.56, .62, .20, axis='y', sides=14, rot=(-8, 0, 0))
    L.solid(-.72, 2.45, -4.15, .72, 5.4, -2.55)
    # Searchlight tower behind second funnel
    L.cyl('amid', 'searchlight_drum', 'super', 0, 2.75, -4.25, .44, .65, axis='y', sides=12)
    L.cyl('amid', 'searchlight', 'metal', 0, 3.30, -4.25, .24, .46, axis='z', sides=10, cap='white')

    # Ship's motor launches / cutters on davits port & starboard beside forward funnel (z = 1.2 .. 3.8)
    for side in (1, -1):
        bx = side * 1.66
        bsec = []
        for bz, bw in [(1.1, .05), (1.5, .24), (2.4, .34), (3.3, .26), (3.7, .05)]:
            bsec.append([bz, [[0, 2.55], [bw * .75, 2.58], [bw, 2.76], [bw, 2.98]]])
        L.lofts.append(dict(g='amid', n=f'cutter_{"p" if side > 0 else "s"}', m='white', mb='white', ms='white',
                            boot=-99, stripe=-99, deck='wood', sections=bsec, cap='white', ox=bx))
        for dz in (1.45, 3.35):
            L.box('amid', 'davit_post', 'metal', bx - .04, mdeck, dz - .04, bx + .04, 3.25, dz + .04)
            L.box('amid', 'davit_arm', 'metal', min(bx, side * 1.35), 3.18, dz - .04, max(bx, side * 1.35), 3.26, dz + .04)

    # Aft quadruple 53.3 cm torpedo tube bank (z = -5.65)
    L.cyl('amid', 'torp_plinth_a', 'super_dark', 0, mdeck + .22, -5.65, .78, .44, axis='y', sides=14)
    for k in range(4):
        tx = (k - 1.5) * .28
        L.cyl('amid', 'torp_tube_a', 'metal', tx, mdeck + .56, -5.65, .125, 3.15, axis='z', sides=10, cap='rubber')
    L.box('amid', 'torp_cupola_a', 'super', -.32, mdeck + .68, -6.05, .32, mdeck + 1.12, -5.45)
    L.solid(-.72, mdeck, -7.10, .72, mdeck + 1.1, -4.15)

    # ---------------------------------------------------------------- aft shelter deckhouse (walkable engine control room!)
    # Spans z = -13.2 .. -7.15 on main deck (y = 1.10 .. 3.28), width x = -1.48 .. +1.48 (clear inside 2.60 x 2.02 blocks!)
    ax0, ax1, az0, az1, atop = -1.48, 1.48, -13.20, -7.15, 3.28
    # Note: Caesar & Dora sit on roof y = 3.28? Wait: keep profile sleek! Let's make roof y = 2.38 on deck, or y = 3.22
    # so player (1.8 blocks tall) walks upright inside y = 1.10 .. 3.14 (2.04 blocks headroom!), roof is y = 3.14..3.28!
    # Walls stop at atop - .12 inside the roof slab (atop - .14 .. atop) so top of roof stays clean dark steeldeck
    wtop = atop - .12
    L.box('aft', 'eng_floor', 'grating', ax0 + wt, mdeck - .01, az0 + wt, ax1 - wt, mdeck + .02, az1 - wt)
    L.box('aft', 'eng_front', 'super', ax0, mdeck, az1 - wt, ax1, wtop, az1, solid=True)
    L.box('aft', 'eng_aft_p', 'super', .48, mdeck, az0, ax1, wtop, az0 + wt, solid=True)
    L.box('aft', 'eng_aft_s', 'super', ax0, mdeck, az0, -.48, wtop, az0 + wt, solid=True)
    L.box('aft', 'eng_aft_lintel', 'super', -.48, mdeck + 1.98, az0, .48, wtop, az0 + wt, solid=True)
    L.box('aft', 'eng_aft_door', 'door', .48, mdeck + .02, az0 - .76, .54, mdeck + 1.96, az0 + .02, rot=(0, 12, 0), origin=(.51, mdeck, az0))
    L.box('aft', 'eng_wall_p', 'super', ax1 - wt, mdeck, az0 + wt, ax1, wtop, az1 - wt, solid=True)
    L.box('aft', 'eng_wall_s_a', 'super', ax0, mdeck, az0 + wt, ax0 + wt, wtop, -9.6, solid=True)
    L.box('aft', 'eng_wall_s_b', 'super', ax0, mdeck, -8.6, ax0 + wt, wtop, az1 - wt, solid=True)
    L.box('aft', 'eng_wall_s_lintel', 'super', ax0, mdeck + 1.98, -9.6, ax0 + wt, wtop, -8.6, solid=True)
    L.box('aft', 'eng_roof', 'steeldeck', ax0 - .06, atop - .14, az0 - .06, ax1 + .06, atop, az1 + .06, solid=True)
    for z in (-12.0, -10.6, -8.1):
        L.box('aft', 'eng_porthole_p', 'porthole', ax1, mdeck + 1.15, z - .2, ax1 + .03, mdeck + 1.55, z + .2)
    # Turbine machinery inside aft engine room (leaves generous 0.95-block walkways on port/starboard)
    L.box('aft', 'turbine_bed', 'metal', -.44, mdeck, -11.6, .44, mdeck + .32, -8.4, solid=True)
    L.cyl('aft', 'hp_turbine', 'engine', 0, mdeck + .68, -9.3, .36, 1.5, axis='z', sides=12, cap='metal')
    L.cyl('aft', 'lp_turbine', 'engine', 0, mdeck + .74, -10.8, .42, 1.3, axis='z', sides=12, cap='brass')
    L.solid(-.42, mdeck + .32, -11.5, .42, mdeck + 1.18, -8.5)
    L.box('aft','turbine_bed','metal',-.34,mdeck,-11.39,.34,mdeck+.41,-8.61)
    for z in (-10.8,-9.3): L.cyl('aft','pipe_drop','brass',.26,mdeck+1.13,z,.055,.66)
    L.cyl('aft', 'main_steam_pipe', 'brass', .26, mdeck + 1.45, -10.0, .07, 2.8, axis='z', sides=8)
    L.box('aft', 'gauge_panel', 'wood', 1.24, mdeck + 1.05, -10.6, 1.30, mdeck + 1.75, -9.4)
    for z in (-10.3, -9.7): L.cyl('aft', 'eng_gauge', 'white', 1.22, mdeck + 1.45, z, .11, .04, axis='x', sides=10)
    # Ladder up to aft shelter deck (starboard aft corner z = -13.26, rails anchored to wall)
    for k in range(7):
        L.box('aft', 'aft_rung', 'metal', -1.28, mdeck + .28 + k * .28, az0 - .07, -.86, mdeck + .33 + k * .28, az0 + .02)
    for x in (-1.28, -.86):
        L.box('aft', 'aft_rail', 'metal', x - .03, mdeck, az0 - .08, x + .03, atop + .65, az0 + .02)
    # Aft pole mainmast at z = -7.55
    L.cyl('masts', 'mainmast', 'super_dark', 0, atop + 2.4, -7.55, .11, 4.8, axis='y', sides=10, r2=.06, rot=(-4, 0, 0))
    L.box('masts', 'main_yard', 'metal', -1.25, atop + 3.6, -7.68, 1.25, atop + 3.67, -7.61)

    # ---------------------------------------------------------------- forecastle & quarterdeck fittings
    # Anchor windlass, chains, hawse pipes, breakwater on forecastle
    L.box('deckgear', 'breakwater', 'super', -1.35, fdeck, 15.1, 0, fdeck + .48, 15.22, rot=(0, 22, 0), origin=(0, fdeck, 15.16))
    L.box('deckgear', 'breakwater', 'super', 0, fdeck, 15.1, 1.35, fdeck + .48, 15.22, rot=(0, -22, 0), origin=(0, fdeck, 15.16))
    L.cyl('deckgear', 'capstan_f', 'metal', 0, fdeck + .28, 16.0, .26, .56, axis='y', sides=12)
    L.solid(-.30, fdeck, 15.7, .30, fdeck + .58, 16.3)
    for side in (1, -1):
        L.box('deckgear', 'chain_run', 'metal', side * .32 - .06, fdeck, 16.0, side * .32 + .06, fdeck + .05, 17.3)
        for z in (-17.2, -13.8, -5.0, 2.0, 9.5, 15.4):
            d = fdeck if z >= fbreak else mdeck
            bx = side * (width(z) - .32)
            L.cyl('deckgear', 'bollard', 'metal', bx, d + .20, z, .09, .40, axis='y', sides=8)
            L.cyl('deckgear', 'bollard', 'metal', bx, d + .20, z + .28, .09, .40, axis='y', sides=8)
    # Stern depth-charge racks & ensign staff
    for side in (1, -1):
        L.box('deckgear', 'dc_rack', 'metal', side * .38 - .16, mdeck, -18.55, side * .38 + .16, mdeck + .38, -17.35)
        for kz in (-18.3, -17.95, -17.6):
            L.cyl('deckgear', 'depth_charge', 'super_dark', side * .38, mdeck + .24, kz, .14, .28, axis='x', sides=10)
    L.cyl('deckgear', 'flagstaff', 'wood', 0, mdeck + 1.15, -18.85, .035, 2.3, axis='y', sides=6)

    # ---------------------------------------------------------------- moving underwater gear & anchor
    L.pivots['anchor'] = [-.52, 1.15, 17.35]
    L.box('anchor', 'anchor_shank', 'metal', -.58, .35, 17.28, -.46, 1.22, 17.42)
    L.box('anchor', 'anchor_flukes', 'metal', -.82, .28, 17.26, -.22, .46, 17.44)
    L.pivots['rudder'] = [0, -.75, -17.85]
    L.box('rudder', 'rudder_blade', 'hull', -.08, -1.52, -18.65, .08, -.05, -17.80)
    L.box('rudder', 'rudder_stock', 'metal', -.06, -.05, -17.92, .06, .45, -17.78)
    for side, grp in ((-1, 'propL'), (1, 'propR')):
        px, py, pz = side * .86, -1.05, -16.65
        L.pivots[grp] = [px, py, pz]
        L.cyl(grp, 'prop_hub', 'bronze', px, py, pz, .15, .38, axis='z', sides=10)
        for k in range(3):
            a = k * 120 + (20 if side > 0 else -20)
            L.box(grp, 'prop_blade', 'bronze', px - .07, py, pz - .05, px + .07, py + .58, pz + .05,
                  rot=(0, side * 24, a), origin=(px, py, pz))
        L.cyl('hull', 'prop_shaft', 'metal', px * .72, py + .16, pz + 1.55, .065, 3.2, axis='z', sides=8,
              rot=(6, -side * 5, 0))
        L.box('hull', 'shaft_strut', 'metal', px - .04, py, pz + .22, px + .04, -.22, pz + .36)

    # ---------------------------------------------------------------- 5 x 12.7 cm SK C/34 + 2 x 3.7 cm AA mounts
    # 0: Anton (forecastle), 1: Bruno (superfiring forward), 2: Caesar (aft roof fwd), 3: Dora (aft roof aft), 4: Emil (quarterdeck)
    build_naval_turret(L, 'SECONDARY', (0, fdeck, 13.35), barrels=1, length=2.45, axis=.48, arc=(-145, 145), elev=(-7, 32), style='shield')
    build_naval_turret(L, 'SECONDARY', (0, 2.98, 10.15), barrels=1, length=2.45, axis=.48, arc=(-145, 145), elev=(-7, 32), style='shield')
    build_naval_turret(L, 'SECONDARY', (0, atop, -8.35), barrels=1, length=2.45, axis=.48, arc=(38, 322), elev=(-7, 32), style='shield')
    build_naval_turret(L, 'SECONDARY', (0, atop, -11.85), barrels=1, length=2.45, axis=.48, arc=(35, 325), elev=(-7, 32), style='shield')
    build_naval_turret(L, 'SECONDARY', (0, mdeck, -15.35), barrels=1, length=2.45, axis=.48, arc=(32, 328), elev=(-7, 32), style='shield')
    # 5 & 6: Port and starboard amidships AA mounts
    build_naval_turret(L, 'LIGHT', (1.46, 2.45, -2.15), barrels=2, spacing=.18, length=1.35, axis=.52, arc=(12, 168), elev=(-5, 75),
                       style='aa', seat_back=.62)
    build_naval_turret(L, 'LIGHT', (-1.46, 2.45, -2.15), barrels=2, spacing=.18, length=1.35, axis=.52, arc=(-168, -12), elev=(-5, 75),
                       style='aa', seat_back=.62)

    # ---------------------------------------------------------------- crew & operational stations + rooms
    L.station('helm', (0, by0 + 1.05, 7.68), (0, by0 + .02, 7.10))
    # Ladders: sea -> main deck (port/stbd boarding), main deck -> bridge, bridge -> main deck, main deck -> aft shelter deck (Caesar/Dora), forecastle -> Bruno
    L.station('ladder', (2.25, .65, -13.4), (1.72, mdeck + .02, -13.4))
    L.station('ladder', (-2.25, .65, -13.4), (-1.72, mdeck + .02, -13.4))
    L.station('ladder', (-1.28, mdeck + 1.2, 4.42), (-1.28, by0 + .02, 4.95))
    L.station('ladder', (-1.28, by0 + .6, 4.55), (-1.28, mdeck + .02, 3.95))
    L.station('ladder', (1.35, fdeck + .9, 8.80), (.95, 3.00, 9.25))
    L.station('ladder', (-1.06, mdeck + 1.1, az0 - .10), (-1.06, atop + .02, az0 + .45))
    L.station('ladder', (-1.06, atop + .55, az0 + .05), (-1.06, mdeck + .02, az0 - .65))
    L.station('cargo', (-1.0, fdeck + .9, 5.7))
    L.station('fuel', (.95, mdeck + 1.1, -9.8))
    L.station('repair', (-.4, mdeck + .95, -10.2))
    L.station('anchor', (0, fdeck + .45, 16.0))
    L.station('info', (0, fdeck + 1.2, fz0 - .05))
    L.station('seat_lookout_p', (1.75, by0 + .5, 7.05), (1.70, by0 + .02, 7.05))
    L.station('seat_lookout_s', (-1.75, by0 + .5, 7.05), (-1.70, by0 + .02, 7.05))
    L.rooms += [[fx0, fdeck, fz0, fx1, ftop, fz1 - .6], [-1.35, by0, 5.55, 1.35, by1, 8.65], [ax0, mdeck, az0, ax1, atop, az1]]

    physics = dict(id=L.id, category='military', year=1937, length=38.0, beam=4.4, draft=1.6, height=by1 + 5.5,
                   mass=680, maxSpeed=.38, reverseSpeed=.15, accel=.0026, turnRate=.52, fuel=64000, burn=2.4, fuelKind='oil',
                   health=560, cargoRows=2, wake=1.35)
    return L, physics


VESSELS = {'de_harbour_tug': harbour_tug, 'de_z1_1934': z1_1934}


def main():
    sys.path.insert(0, str(ROOT / 'tools'))
    from fleet.cruisers import CRUISERS
    from fleet.destroyers_patrol import DESTROYERS_PATROL
    from fleet.submarines import SUBMARINES
    from fleet.capital import CAPITAL
    from fleet.civilian import CIVILIANS
    from fleet.soviet import SOVIET
    VESSELS.update(CIVILIANS | CAPITAL | CRUISERS | DESTROYERS_PATROL | SUBMARINES | SOVIET)
    for id in (VESSELS if sys.argv[1] == 'all' else SOVIET if sys.argv[1] == 'soviet' else sys.argv[1:]):
        prepare(id)


def prepare(id):
    L, physics = VESSELS[id]()
    assert L.id == id
    assert {'helm','cargo','fuel','repair','info','anchor','ladder'} <= {s['kind'] for s in L.stations}
    assert all(x in L.mats for x in [c[2] for c in L.cubes+L.cyls] if isinstance(x,str))
    if id.startswith('su_'): L.cubes = [c for c in L.cubes if min(abs(c[6]-c[3]), abs(c[7]-c[4]), abs(c[8]-c[5])) > .004]
    physics['year'] = max(1936, physics['year'])
    if id == 'de_trawler': physics['fishing'] = True
    out = ROOT / 'build/naval'
    out.mkdir(parents=True, exist_ok=True)
    (out / f'{id}.args.json').write_text(json.dumps(L.args()), encoding='utf8')
    data = json.loads(HULLS.read_text(encoding='utf8')) if HULLS.exists() else {'hulls': []}
    keep_pivots = {k: v for k, v in L.pivots.items()
                   if k.startswith(('prop', 'rudder', 'anchor'))}
    entry = dict(physics, solids=[b for b in L.solids if all(a < c for a, c in zip(b, b[3:]))], stations=L.stations, pivots=keep_pivots, rooms=L.rooms,
                 **({'guns': L.guns} if L.guns else {}))
    data['hulls'] = [h for h in data['hulls'] if h['id'] != id] + [entry]
    HULLS.parent.mkdir(parents=True, exist_ok=True)
    HULLS.write_text(json.dumps(data, indent=1) + '\n', encoding='utf8')
    print(f'{id}: {len(L.cubes)} cubes, {len(L.cyls)} cylinders, {len(L.lofts)} lofts, {len(L.guns)} guns, {len(L.solids)} solids, {len(L.stations)} stations')


if __name__ == '__main__':
    main()
