"""Soviet merchant, passenger, river, fishing, rescue and icebreaking vessels."""
from functools import partial
from fleet.soviet_kit import *


def merch(S, year, speed, rows=6, height=10, oil=True, k=4.8, **kw):
    ln = S.h * 2; m = ln * S.hw * k
    return finish(S, 'civilian', year, m, speed, round(ln * 18), rows, height, round(ln * 1500), round(ln * .066, 2), oil, **kw)


def pal(hull, sup='#e9e5d8', funnel='#2a2c2e', boot='#8b3226', deck='#a98d61', steel='#6b5a4c'):
    return dict(hull_col=hull, super_col=sup, funnel_col=funnel, boot_col=boot, deck_col=deck, steel_col=steel)


def soviet_funnel(L, z, y, ht, r, rake=0, x=0., cap='flat', pipes=2):
    """Black funnel with the red band and yellow hammer-and-sickle badge of the Soviet merchant marine."""
    top = funnel(L, z, y, ht, r, rake, r * .96, cap=cap, band='red', x=x, pipes=pipes)
    if 'badge' not in L.mats: L.mat('badge', '#b3261c', 'flag', f='merchant')
    t = math.radians(rake); c = (x, y + ht * .80 * math.cos(t), z - ht * .80 * math.sin(t))
    for s in (-1, 1): L.box('amid', 'funnel_badge', 'badge', c[0] + s * r * .93, c[1] - .24, c[2] - .30, c[0] + s * (r * 1.045 + .03), c[1] + .24, c[2] + .30)
    return top


def hold(S, name, z, w, l, h=.62, kind='cargo', below_deck=True, **kw):
    """Coaming with battens, wedges and tarpaulin; beneath it an accessible cargo compartment."""
    L, d = S.L, S.dk(z)
    if below_deck: below(S, name, S.hw - .3, z - l / 2 - 1.1, z + l / 2 + .3, kind, depth=2.4 if d > 1.4 else 2.28, hatch_z=z - l / 2 - .62, **kw)
    L.box('deckgear', 'coaming', 'super_dark', -w / 2, d - .03, z - l / 2, w / 2, d + h, z + l / 2, solid=True)
    L.box('deckgear', 'tarpaulin', 'tarp', -w / 2 - .04, d + h - .02, z - l / 2 - .04, w / 2 + .04, d + h + .07, z + l / 2 + .04)
    n = max(2, int(l / .8))
    for k in range(n + 1): zz = z - l / 2 + l * k / n; L.box('deckgear', 'hatch_batten', 'metal', -w / 2 - .07, d + h - .14, zz - .035, w / 2 + .07, d + h + .10, zz + .035)
    for s in (-1, 1): L.box('deckgear', 'coaming_stiffener', 'metal', s * w / 2, d + h * .55, z - l / 2, s * (w / 2 + .06), d + h * .66, z + l / 2)


def goal_mast(L, z, y, ht, w, booms, top=2.2):
    """Twin derrick posts with crosstree and cargo booms; booms = (side, aim, reach)."""
    for s in (-1, 1): L.cyl('masts', 'samson_post', 'super_dark', s * w, y + ht / 2 - .03, z, .15, ht + .06, axis='y', sides=10, r2=.11); L.solid(s * w - .14, y, z - .14, s * w + .14, y + 3, z + .14)
    L.box('masts', 'crosstree', 'super_dark', -w - .25, y + ht - .30, z - .10, w + .25, y + ht - .08, z + .10); strut(L, 'masts', 'topmast', 'super_dark', (0, y + ht - .2, z), (0, y + ht + top, z), .08, .04)
    L.box('masts', 'mast_light', 'lamp', -.08, y + ht + top * .5, z + .05, .08, y + ht + top * .5 + .16, z + .18)
    for s, aim, reach in booms: _boom(L, s * w, y, z, ht, reach, aim)


def _boom(L, x, y, z, ht, reach, aim):
    a = math.radians(aim); tip = (x + math.sin(a) * reach, y + ht * .62, z + math.cos(a) * reach)
    L.box('masts', 'gooseneck', 'metal', x - .18, y + .9, z - .18, x + .18, y + 1.06, z + .18)
    strut(L, 'masts', 'cargo_boom', 'wood', (x, y + 1.0, z), tip, .085, .06); strut(L, 'masts', 'topping_lift', 'metal', (x, y + ht - .3, z), tip, .018, sides=5); strut(L, 'masts', 'cargo_fall', 'metal', tip, (tip[0], y + ht * .34, tip[2]), .016, sides=5)
    L.box('masts', 'cargo_hook', 'metal', tip[0] - .06, y + ht * .34 - .16, tip[2] - .06, tip[0] + .06, y + ht * .34 + .02, tip[2] + .06)


def winch(L, x, y, z, g='deckgear'):
    L.box(g, 'winch_bed', 'metal', x - .42, y - .03, z - .28, x + .42, y + .12, z + .28); L.cyl(g, 'winch_drum', 'rope', x, y + .36, z, .20, .44, axis='x', sides=12)
    for s in (-1, 1): L.cyl(g, 'winch_gear', 'engine', x + s * .27, y + .36, z, .30, .07, axis='x', sides=14); L.cyl(g, 'winch_end', 'metal', x + s * .42, y + .36, z, .13, .20, axis='x', sides=10)
    L.solid(x - .42, y, z - .28, x + .42, y + .6, z + .28)


def panel_windows(L, x, y, z0, z1, step=.85, g='super', h=.55, w=.52):
    z = z0 + .5
    while z < z1 - .3:
        for s in (-1, 1): L.box(g, 'saloon_window', 'window', s * (x - .005), y + 1.0, z - w / 2, s * (x + .032), y + 1.0 + h, z + w / 2)
        z += step


def freighter(id, text, year, half, hw, form, hull, origin='three_island', oil=False, holds=(), speed=.225, d=2.1, funnel_h=3.6, guns=False, logs=False, sup='#d9d2c0'):
    """Steam cargo ships: bridge and engine amidships, holds fore and aft."""
    S = Ship('su_' + id, half, hw, -2.9, d, form, pal(hull, sup), sheer=.7, fb=half * .55, stern_cut=half * .13, bow_cut=half * .15, boarding=(-half * .30, -half * .30 + 2.4))
    L, h = S.L, half
    m0, m1 = -4.4, 4.4
    for n, (z, l) in enumerate(holds): hold(S, f'hold_{n + 1}', z, hw * 1.15, l)
    x = hw - .95
    r = cabin(S, 'super', 'midship_house', x, d, m0, m1, 'engine', door_aft=True, door_fwd=True, ports=1.5); L.station('repair', (1.2, d + 1.0, m0 + 1.2)); L.station('fuel', (-1.4, d + 1.0, m0 + 1.2)); L.station('info', (0, d + 1.2, m1 + .15)); add_ladder(L, 'super', x - .5, d, r, m0)
    r2 = cabin(S, 'super', 'officers_house', x - .5, r, .4, m1 - .2, 'quarters', door_aft=True, seats=2); add_ladder(L, 'super', x - .95, r, r2, .4)
    b = bridge_room(S, 'wheelhouse', 1.7, r2, 1.6, m1 - .5, wings=hw + .02); add_ladder(L, 'bridge', 1.3, r2, b, 1.6); rails(L, b, -1.7, 1.7, 1.6, m1 - .5, gaps=('aft',)); L.cyl('bridge', 'standard_compass', 'brass', 0, b + .45, m1 - 1.4, .14, .9, axis='y', sides=10)
    rails(L, r, -x, x, m0, .4, gaps=('aft', 'fwd'))
    soviet_funnel(L, -1.6, r, funnel_h, .82, 0 if not oil else 4)
    for s in (-1, 1):
        for z in (-3.0, -.2): boat(S, s * (x + .05), r + .45, z, 2.6, .36, deck=r)
        cowl(L, s * 1.35, r, -2.9 + .1, 1.3, .18); cowl(L, s * 1.35, r, -.3, 1.3, .18); lifebuoy(L, s * x, d + 1.3, 2.6, s); winch(L, s * 1.0, d, holds[0][0] + holds[0][1] / 2 + 1.2) if False else None
    for z, l in holds:                                       # cargo gear between the hatches
        pass
    zs = sorted(z for z, _ in holds)
    fore, aft = [q for q in holds if q[0] > 0], [q for q in holds if q[0] < 0]
    for grp in (fore, aft):
        if len(grp) == 2:
            (za, la), (zb, lb) = sorted(grp); zm = ((za + la / 2) + (zb - lb / 2 - 1.1)) / 2
            goal_mast(L, zm, S.dk(zm), 6.2, 1.35, [(1, 14, lb * .5 + 1.4), (-1, 194, la * .5 + 1.0)])
            for s in (-1, 1): winch(L, s * (hw - 1.0) if hw > 3.4 else s * 2.0, S.dk(zm), zm + .0)
        else:
            z, l = grp[0]; zm = z + (l / 2 + .7) * (1 if z > 0 else -1); zm = z - l / 2 - 1.5 if z > 0 else z + l / 2 + .8
            goal_mast(L, zm, S.dk(zm), 6.2, 1.35, [(1, 10, l * .55), (-1, -10, l * .55)] if z > 0 else [(1, 170, l * .55), (-1, 190, l * .55)])
    p0, p1 = -h * .93, -h * .93 + 3.4
    pw = min(1.7, S.w(p0) - .55)
    a = cabin(S, 'aft', 'poop_house', pw, d, p0, p1, 'cargo', door_fwd=True); L.station('cargo', (pw - .6, d + .9, p1 - .8)); add_ladder(L, 'aft', pw - .4, d, a, p1, face='fwd', width=.36); rails(L, a, -pw, pw, p0, p1, g='aft', gaps=('fwd',))
    if logs:                                                 # deck cargo of timber secured between stanchions
        for z, l in holds:
            dd = S.dk(z) + .69
            for row in range(3):
                for k in range(7 - row): L.cyl('deckgear', 'timber', 'wood' if (row + k) % 3 else 'wood_door', (k - (6 - row) / 2) * .40, dd + .17 + row * .34, z, .19, l * .96, axis='z', sides=8)
            L.solid(-1.35, dd - .1, z - l * .48, 1.35, dd + 1.0, z + l * .48)
            for s in (-1, 1):
                for zz in (z - l * .34, z + l * .34): L.box('deckgear', 'timber_stanchion', 'metal', s * 1.44 - .05, dd - .72, zz - .05, s * 1.44 + .05, dd + 1.05, zz + .05)
    if guns:
        for z, arc in ((h * .84, BOW), (None, STERN)):
            zz, y = (z, S.dk(z)) if z else ((p0 + p1) / 2 - .4, a)
            L.cyl('deckgear', 'gun_tub', 'super_dark', 0, y + .02, zz, 1.0, .10, axis='y', sides=18); mount(L, 'open', (0, y + .05, zz), arc, 1, 1.5)
    scuttles(S, -h * .86, h * .86, 1.6, 1.0, .1, skip=[(-h * .30 - .4, -h * .30 + 2.8)])
    anchors(S, h * .86 if not guns else h * .76, h * .92, 1.1); dress(S, (-h * .97 + .6, -h * .5 if False else h * .74), vents=(), hatches=((0, h * .765) if not guns else (0, h * .69),) if False else ())
    lettering(S, text, h * .80, .44); lettering(S, text, -h * .86, .40, mat='sternname'); ensign(S, 'red_flag'); running_gear(S, 1, r=.95)
    return merch(S, year, speed, height=11, oil=oil)


def tanker():
    """Sovetskaya Neft: long ocean tanker, bridge island amidships, engines and funnel right aft."""
    h, hw, d = 30, 4.1, 2.0
    S = Ship('su_sovetskaya_neft', h, hw, -3.0, d, 'merchant', pal('#2f3234', '#ddd6c4', steel='#7a3b2e'), sheer=.7, fb=h * .5, stern_cut=4, bow_cut=4.4, boarding=(-6.6, -4.2))
    L = S.L
    below(S, 'pump_room', 2.4, -14.6, -10.4, 'engine', depth=2.5, hatch_z=-14.1, stations=[('repair', 1.1, -12.6)])
    x = 2.7
    m = cabin(S, 'super', 'midship_house', x, d, 2.2, 6.6, 'quarters', door_aft=True, door_fwd=True, seats=2); L.station('info', (0, d + 1.2, 6.8)); add_ladder(L, 'super', 2.2, d, m, 2.2)
    b = bridge_room(S, 'wheelhouse', 2.0, m, 3.6, 6.2, wings=hw); add_ladder(L, 'bridge', 1.6, m, b, 3.6); rails(L, b, -2, 2, 3.6, 6.2, gaps=('aft',)); mast(L, 4.2, b, 6.6, .13, yards=((.6, 1.8), (.82, 1.1)), rake=2, wires=((-20, 11),))
    a = cabin(S, 'aft', 'engine_house', 2.6, d, -26.2, -18.4, 'engine', door_fwd=True, door_aft=True); L.station('fuel', (1.4, d + 1.0, -19.6)); add_ladder(L, 'aft', 2.1, d, a, -18.4, face='fwd'); rails(L, a, -2.6, 2.6, -26.2, -18.4, g='aft', gaps=('fwd',))
    a2 = cabin(S, 'aft', 'crew_house', 1.9, a, -24.6, -20.2, 'mess', door_fwd=True); add_ladder(L, 'aft', 1.45, a, a2, -20.2, face='fwd', width=.36); soviet_funnel(L, -22.6, a2, 3.6, .95, 4); mast(L, -20.9, a2, 5.0, .10, yards=((.7, 1.0),), rake=2)
    tanks = [-8.4, -6.0 - .9, -3.2 + .1, -.6, 8.8, 11.4, 14.0, 16.6, 19.2]
    for z in tanks:                                          # tank hatches, valves, vents
        for s in (-1, 1):
            y = S.dk(z)
            L.cyl('deckgear', 'tank_trunk', 'super_dark', s * 1.75, y + .24, z, .52, .54, axis='y', sides=16); L.cyl('deckgear', 'tank_lid', 'steeldeck', s * 1.75, y + .55, z, .56, .09, axis='y', sides=16); L.box('deckgear', 'lid_dog', 'metal', s * 1.75 - .60, y + .56, z - .04, s * 1.75 + .60, y + .63, z + .04); L.solid(s * 1.75 - .45, y, z - .45, s * 1.75 + .45, y + .6, z + .45)
            L.cyl('deckgear', 'valve_spindle', 'brass', s * 2.7, y + .42, z + .5, .04, .86, axis='y', sides=8); L.cyl('deckgear', 'valve_wheel', 'red', s * 2.7, y + .86, z + .5, .19, .05, axis='y', sides=12)
    for s in (-1, 1): L.cyl('deckgear', 'cargo_line', 'engine', s * .82, d + .24, -4.9 - 1.6, .14, 17.6, axis='z', sides=12); L.cyl('deckgear', 'cargo_line', 'engine', s * .82, d + .24, 11.8 - 1.2, .14, 7.6, axis='z', sides=12)
    for z in (0.9, -9.4):                                    # athwartship manifolds
        L.cyl('deckgear', 'manifold', 'engine', 0, d + .52, z, .13, hw * 1.7, axis='x', sides=12)
        for s in (-1, 1): L.cyl('deckgear', 'manifold_flange', 'red', s * hw * .84, d + .52, z, .20, .08, axis='x', sides=12); L.box('deckgear', 'manifold_leg', 'metal', s * 2.2 - .06, d - .02, z - .06, s * 2.2 + .06, d + .5, z + .06)
    for z0, z1 in ((-18.2, 2.0), (6.9, 19.6)):               # raised fore-and-aft gangway
        y = d + 1.72
        L.box('deckgear', 'gangway', 'grating', -.42, y - .10, z0, .42, y, z1, solid=True); k = z0 + .8
        while k < z1: L.box('deckgear', 'gangway_leg', 'metal', -.38, S.dk(k) - .03, k - .05, -.30, y - .05, k + .05); L.box('deckgear', 'gangway_leg', 'metal', .30, S.dk(k) - .03, k - .05, .38, y - .05, k + .05); k += 2.4
        for s in (-1, 1):
            L.box('deckgear', 'gangway_rail', 'metal', s * .42 - .025, y + .8, z0, s * .42 + .025, y + .85, z1); k = z0
            while k <= z1: L.box('deckgear', 'gangway_post', 'metal', s * .42 - .025, y - .05, k - .025, s * .42 + .025, y + .82, k + .025); k += 1.6
    add_ladder(L, 'deckgear', 0, d, d + 1.72, -18.2 + 0.0, width=.36) if False else None
    for s in (-1, 1): boat(S, s * 2.55, m + .45, 3.0 - .1, 2.4, .34, deck=m) if False else None; boat(S, s * 2.3, a + .45, -24.9 + .9, 2.8, .36, deck=a); cowl(L, s * 1.5, a, -19.4, 1.2, .17); lifebuoy(L, s * x, d + 1.3, 5.6, s); derrick(L, s * 1.2, d, -1.9, 3.8, 2.6, s * 60, r=.12) if s > 0 else None
    mast(L, 21.4, S.dk(21.4), 6.6, .13, yards=((.75, 1.0),), rake=2, wires=((9, 9.8),))
    L.station('cargo', (.9, d + .8, -9.4)); scuttles(S, -27, -18, 1.4, 1.0); scuttles(S, 20.5, 26, 1.4, 1.2)
    anchors(S, 25.4, 27.4, 1.1); dress(S, (-28.6, 23.6)); lettering(S, 'СОВЕТСКАЯ НЕФТЬ', 23.4, .42); lettering(S, 'СОВЕТСКАЯ НЕФТЬ', -26.4, .36, mat='sternname'); ensign(S, 'red_flag'); running_gear(S, 2, .36, .72)
    return merch(S, 1936, .23, height=12)


def passenger(id, text, year, half, hw, hull, tiers, funnels, speed, boats, sup='#efece2', d=2.2, form='liner', stripe=False, hold_z=None, cruiser=False, masts=(.64, -.62), oil=True):
    """Passenger ships: stacked saloon decks with promenades, boats under davits, wheelhouse over the fore end."""
    S = Ship('su_' + id, half, hw, -2.7, d, form, pal(hull, sup, deck='#b08f5e'), deck_mat='wooddeck', sheer=.8, fb=half * .52, stern_cut=half * .13, bow_cut=half * .15, boarding=(-half * .58 - 2.4, -half * .58) if hold_z else (-half * .72, -half * .72 + 2))
    L, h = S.L, half
    L.mat('sofa', '#7a2f2a', 'canvas'); L.mat('carpet', '#8b3b30', 'canvas')
    for n, z in enumerate(hold_z or ()): hold(S, f'hold_{n + 1}', z, hw * 1.05, 3.0)
    y, spec = d, []
    for i, (z0, z1, inset) in enumerate(tiers):
        x = hw - inset
        top = cabin(S, 'super', f'saloon_{i + 1}', x, y, z0, z1, 'saloon', wall='super', door_aft=True, door_fwd=True, seats=8 if i == 0 else 4, floor='wooddeck')
        panel_windows(L, x, y, z0, z1)
        if inset > .7 and i:                                 # covered promenade posts
            px = min(hw - .22, x + .75); z = z0 + .3
            while z < z1:
                for s in (-1, 1): L.box('super', 'promenade_post', 'super', s * px - .04, y - .02, z - .04, s * px + .04, top - .02, z + .04)
                z += 2.2
            for s in (-1, 1): L.box('super', 'promenade_roof', 'steeldeck', s * (x + .05), top - .13, z0, s * (px + .1), top - .02, z1, solid=True); L.box('super', 'promenade_rail', 'wood', s * px - .04, y + .84, z0, s * px + .04, y + .92, z1, solid=False)
        add_ladder(L, 'super', x - .55, y, top, z0)
        spec.append((x, y, z0, z1, top)); y = top
    x, _, z0, z1, _ = spec[-1]
    rails(L, y, -x, x, z0, z1, gaps=('aft',))
    L.station('info', (0, d + 1.2, spec[0][3] + .15))
    b = bridge_room(S, 'wheelhouse', min(1.9, x - .2), y, z1 - 3.2, z1 - .5, wings=hw); add_ladder(L, 'bridge', min(1.9, x - .2) - .4, y, b, z1 - 3.2); rails(L, b, -min(1.9, x - .2), min(1.9, x - .2), z1 - 3.2, z1 - .5, gaps=('aft',)); L.cyl('bridge', 'standard_compass', 'brass', 0, b + .45, z1 - 1.3, .14, .9, axis='y', sides=10)
    for zf, r, rake, ht in funnels: soviet_funnel(L, zf, y, ht, r, rake, cap='hood' if rake > 4 else 'flat', pipes=4)
    n = boats
    for k in range(n):
        zz = z0 + 2.4 + k * (z1 - 4.0 - z0 - 3.2) / max(1, n - 1)
        for s in (-1, 1): boat(S, s * (x + .12), y + .55, zz, 2.7, .38, deck=y)
    for s in (-1, 1):
        for zf, r, *_ in funnels: cowl(L, s * (r + .5), y, zf + r + .6, 1.1, .16)
        for zz in (spec[0][2] + 2, spec[0][3] - 2): lifebuoy(L, s * spec[0][0], d + 1.35, zz, s)
    # service rooms in the hull below the saloons
    zb = spec[0][2] + 2.2
    a0 = spec[0][2] - 3.3
    pw = min(1.8, S.w(a0) - .7)
    a = cabin(S, 'aft', 'purser_house', pw, d, a0, a0 + 2.8, 'engine', door_aft=True); L.station('repair', (pw - .4, d + 1.0, a0 + 1.0)); L.station('fuel', (-pw + .4, d + 1.0, a0 + 1.0)); soviet = None
    locker(L, 0, S.dk(spec[0][3] + 1.6), spec[0][3] + 1.6, 1.4, .8, .6); L.station('cargo', (0, S.dk(spec[0][3] + 1.6) + .9, spec[0][3] + 1.6))
    for f in masts:
        z = h * f; mast(L, z, S.dk(z), 11.5 if h > 22 else 9, .15, yards=((.70, 1.6), (.85, .9)), rake=5 if len(funnels) > 1 or cruiser else 2, wires=((z1 * .3, y + 2.4),)); shrouds(L, 0, S.dk(z), z - .3, S.dk(z) + 7, min(1.6, S.w(z) - .3))
    if hold_z:
        for z in hold_z:
            zz = z + 2.0 if z < 0 else z - 2.7 + .2
            for s in (-1, 1): derrick(L, s * 1.5, S.dk(zz), zz, 3.6, 2.6, (180 if z < 0 else 0) + s * 18, r=.11, g='masts')
    for yy in (.62, 1.36) if h > 24 else (.95,): scuttles(S, -h * .88, h * .86, 1.15, yy, .10, skip=[(S.boarding[0] - .2, S.boarding[1] + .2)])
    if stripe:
        zz = -h * .86
        while zz < h * .84: hull_plate(S, zz + .7, d - .42, d - .30, 1.42, 'red', 'sheer_line', t=.02); zz += 1.4
    anchors(S, h * .84, h * .915); dress(S, (-h * .93, h * .78 if h > 20 else h * .74), mushrooms=((1.0, -h * .82), (-1.0, -h * .82)))
    lettering(S, text, h * .80, .44, y=d - .75); lettering(S, text, -h * .84, .36, y=d - .75, mat='sternname'); ensign(S, 'red_flag'); running_gear(S, 2, .38, .7)
    return merch(S, year, speed, height=14 + (len(tiers) - 2) * 2, oil=oil)


def icebreaker(id, text, year, half, hw, funnels, hull, sup, long_house, lenin=False, armed=False, plane=False):
    """Icebreakers: rounded ice bow, ice belt, very deep freeboard, tall funnels."""
    d = 2.3
    S = Ship('su_' + id, half, hw, -3.0, d, 'ice', pal(hull, sup, boot='#6d2a24'), sheer=.6, fb=half * .5, stern_cut=half * .20, bow_cut=half * .34, boarding=(-half * .52 - 1.2, -half * .52 + 1.0), deck_mat='wooddeck')
    L, h = S.L, half
    zz = -h * .90
    while zz < h * .90: hull_plate(S, zz + .6, -.30, .52, 1.24, 'super_dark', 'ice_belt', t=.05); zz += 1.2
    z0, z1 = long_house; x = hw - 1.15
    ez = z0 - 5.0
    below(S, 'engine', 2.4, ez, z0 - .8, 'engine', depth=2.6, hatch_z=ez + .5, stations=[('repair', 1.1, ez + 2.0)])
    r = cabin(S, 'super', 'main_house', x, d, z0, z1, 'mess', door_aft=True, door_fwd=True, seats=4); L.station('info', (0, d + 1.2, z1 + .15)); add_ladder(L, 'super', x - .55, d, r, z0); rails(L, r, -x, x, z0, z1 - 4.8, gaps=('aft', 'fwd'))
    r2 = cabin(S, 'super', 'officers_house', x - .5, r, z1 - 5.0, z1 - .4, 'quarters', door_aft=True, seats=2); add_ladder(L, 'super', x - 1.0, r, r2, z1 - 5.0)
    b = bridge_room(S, 'wheelhouse', 2.0, r2, z1 - 3.6, z1 - .8, wings=hw - .05); add_ladder(L, 'bridge', 1.6, r2, b, z1 - 3.6); rails(L, b, -2.0, 2.0, z1 - 3.6, z1 - .8, gaps=('aft',)); searchlight(L, 0, b, z1 - 1.3, .30)
    for zf, rr, ht in funnels: soviet_funnel(L, zf, r, ht, rr, 0, pipes=4)
    fz = z1 - 4.3
    mast(L, fz, r2, 11.5, .17, yards=((.62, 2.0), (.82, 1.2)), rake=1, top=(.55, .55), wires=((z0 - 2, 9.5),)); shrouds(L, 0, r2, fz - .2, r2 + 7.5, 1.6)
    mast(L, -h * .74, d, 9.5, .15, yards=((.72, 1.4),), rake=1, wires=((z0, 9),))
    for s in (-1, 1):
        for k in range(3 if h > 17 else 2): boat(S, s * (x - .05), r + .5, z0 + 1.9 + k * 3.1, 2.7, .38, deck=r)
        for zf, rr, _ in funnels: cowl(L, s * (rr + .45), r, zf - rr - .35, 1.4, .2)
        derrick(L, s * 1.6, S.dk(z1 + 1.6), z1 + 1.6, 4.4, 3.4, s * 24, r=.15); lifebuoy(L, s * x, d + 1.35, z1 - 1.2, s); winch(L, s * 1.5, d, -h * .64)
        if armed: mount(L, 'aa', (s * (x - .55), r2, z1 - .9 - 3.6) if False else (s * (hw - .8), d, z1 - 1.0), (10, 160) if s > 0 else (-160, -10), 1, 1.0)
    if armed: mount(L, 'open', (0, S.dk(h * .72), h * .72), BOW, 1, 1.7); mount(L, 'open', (0, d, -h * .86), STERN, 1, 1.7)
    hatch(L, 0, S.dk(z1 + 3.4), z1 + 3.4, 2.2, 1.8, .5)
    if plane: platform(L, -1.4, 1.4, d + 1.5, -h * .72, -h * .72 + 4.0, g='amid', stays=d, rail=False); seaplane(L, 0, d + 1.5, -h * .72 + 1.9, 3.3); add_ladder(L, 'amid', 1.0, d, d + 1.5, -h * .60, width=.36) if False else None
    L.station('cargo', (1.3, S.dk(z1 + 3.4) + .8, z1 + 3.4)); L.station('fuel', (-1.3, S.dk(z1 + 3.4) + .8, z1 + 3.4))
    L.box('hull', 'towing_notch', 'rubber', -.8, d - .9, -h - .10, .8, d - .1, -h + .35) if not lenin else None
    scuttles(S, -h * .82, h * .84, 1.2, 1.1, .11, skip=[(S.boarding[0] - .3, S.boarding[1] + .3)]); anchors(S, h * .84, h * .91, 1.15); dress(S, (-h * .92, h * .78 if not armed else h * .60), mushrooms=((1.4, -h * .70), (-1.4, -h * .70)))
    lettering(S, text, h * .74, .48, y=d - .75); lettering(S, text, -h * .80, .38, y=d - .75, mat='sternname'); ensign(S, 'red_flag'); running_gear(S, 3, .46, .8, blades=4)
    return merch(S, year, .235 if not lenin else .22, height=13, oil=False, k=9.0, icebreaker=2 if not lenin else 1)


def river(id, text, half, hw, tiers, keel, d, screws, year, speed, wheel, kind='saloon'):
    """Shallow river passenger ships with full-length glazed saloons."""
    S = Ship('su_' + id, half, hw, keel, d, 'river', pal('#f1efe6', '#f4f2ea', '#e9e6da', boot='#2d5a78'), deck_mat='wooddeck', stern_cut=half * .12, bow_cut=half * .2, rail_h=.8, boarding=(-half * .80, -half * .80 + 1.7) if half > 10 else (-6.6, -5.6), bilge_factor=.3)
    L, h = S.L, half
    L.mat('sofa', '#345a7c', 'canvas'); L.mat('carpet', '#345a7c', 'canvas')
    y = d
    for i, (z0, z1, inset) in enumerate(tiers):
        x = hw - inset; top = cabin(S, 'super', f'saloon_{i + 1}', x, y, z0, z1, 'saloon', door_aft=True, door_fwd=True, seats=8, ports=99); panel_windows(L, x, y, z0, z1, .78, h=.68, w=.58)
        L.box('super', 'blue_line', 'canopy_blue' if 'canopy_blue' in L.mats else L.mat('canopy_blue', '#2f6187') or 'canopy_blue', -x - .02, y + .28, z0 + .02, x + .02, y + .38, z1 - .02) if False else None
        for s in (-1, 1): L.box('super', 'blue_line', 'canopy_blue' if 'canopy_blue' in L.mats else (L.mat('canopy_blue', '#2f6187') or 'canopy_blue'), s * x, y + .62, z0, s * (x + .025), y + .72, z1)
        add_ladder(L, 'super', x - (.45 if half > 10 else .62), y, top, z0, width=.36); last = (x, y, z0, z1, top); y = top
    x, _, z0, z1, _ = last
    rails(L, y, -x, x, z0, z1, gaps=('aft',))
    L.station('info', (0, d + 1.2, tiers[0][1] + .15))
    wx = min(1.35, x - .3); b = bridge_room(S, 'wheelhouse', wx, y, *wheel, wings=x if half > 10 else 0); mast(L, wheel[0] + .4, b, 3.4, .07, yards=((.6, .9),), rake=6, wires=((-h + .6, d + 2),)); L.cyl('bridge', 'horn', 'brass', .5, b + .16, wheel[1] - .4, .07, .5, axis='z', sides=8, r2=.13)
    zf = z0 + (z1 - z0) * .30; soviet_funnel(L, zf, y, 1.9 if half > 10 else 1.1, .55 if half > 10 else .32, 8, pipes=0)
    for s in (-1, 1):                                        # sun-deck benches with passengers' places, boats, fenders
        n = 0; zz = zf + 1.3
        while zz + 1.0 < wheel[0] - .5 and n < 4:
            L.box('super', 'deck_bench', 'wood', s * (x - .62), y, zz, s * (x - .18), y + .42, zz + .9, solid=True); L.station('seat_deck', (s * (x - .4), y + .72, zz + .45), (s * (x - .4), y + .44, zz + .45)); zz += 1.5; n += 1
        lifebuoy(L, s * (hw - tiers[0][2]), d + 1.3, tiers[0][0] + 1.0, s)
        if half > 10: boat(S, s * (x - .42), y + .3, z0 + 1.9, 2.0, .28, deck=y)
        for zz in (-h * .55, 0, h * .5): L.cyl('hull', 'fender', 'rope', s * (S.w(zz) + .09), .30, zz, .12, .55, axis='y', sides=8)
        zz = -h * .86
    while zz < h * .84: hull_plate(S, zz + .6, d - .20, d - .08, 1.22, 'canopy_blue', 'sheer_line', t=.02); zz += 1.2
    a0 = -h * .94; lw = min(.9, S.w(a0) - .55)
    locker(L, .0, d, -h * .90, 1.1, .7, .5); L.station('repair', (0, d + .8, -h * .90)); L.station('fuel', (-.5, d + .8, -h * .90)); L.station('cargo', (0, d + .8, h * .80)); locker(L, 0, d, h * .80, 1.0, .6, .5)
    scuttles(S, -h * .8, h * .78, 1.1, d * .42, .08); anchors(S, h * .875, h * .94, .6); dress(S, (-h * .95 + .15, h * .72)); lettering(S, text, h * .70, .34 if half > 10 else .24, y=d - .55 if half > 10 else d - .42); ensign(S, 'red_flag', staff=1.6); running_gear(S, screws, .45, .36 if half > 10 else .28, keels=False)
    return merch(S, year, speed, rows=2 if half > 10 else 1, height=8 if len(tiers) > 1 else 6, oil=True, k=3.2)


def barge():
    """Self-propelled river cargo barge."""
    h, hw, d = 15, 2.7, 1.25
    S = Ship('su_river_barge', h, hw, -1.35, d, 'barge', pal('#3c4a44', '#cfc7b0', steel='#6b4a3b'), stern_cut=1.8, bow_cut=2.4, rail_h=.6, boarding=(-7.2, -5.4), bilge_factor=.25)
    L = S.L
    for n, z in enumerate((-2.2, 3.0, 8.2)): hold(S, f'hold_{n + 1}', z, 3.4, 2.7, .7) if n == 1 else hold(S, f'hold_{n + 1}', z, 3.4, 3.4, .7, below_deck=False)
    a = cabin(S, 'super', 'crew_house', 1.7, d, -13.2, -8.0, 'engine', door_fwd=True); L.station('repair', (1.1, d + 1.0, -9.4)); L.station('fuel', (-1.1, d + 1.0, -9.4)); L.station('info', (0, d + 1.2, -7.85)); add_ladder(L, 'super', 1.25, d, a, -8.0, face='fwd', width=.36); rails(L, a, -1.7, 1.7, -13.2, -8.0, gaps=('fwd',))
    b = bridge_room(S, 'wheelhouse', 1.25, a, -11.4, -9.0); soviet_funnel(L, -12.3, a, 1.7, .42, 0, pipes=0); mast(L, -11.0, b, 2.6, .06, yards=((.6, .7),), rake=0)
    goal_mast(L, 5.35, d, 4.4, 1.2, [(1, 12, 2.6), (-1, 190, 2.6)], 1.2); L.station('cargo', (1.4, d + .9, 3.0))
    for s in (-1, 1):
        for z in (-6, -1, 4, 9): L.cyl('hull', 'tyre_fender', 'rubber', s * (S.w(z) + .06), .55, z, .28, .16, axis='x', sides=12)
        lifebuoy(L, s * 1.7, d + 1.25, -10.4, s)
    boat(S, 0, a + .1, -12.9 + 0, 1.2, .2, deck=None) if False else None
    anchors(S, 12.0, 13.6, .6); dress(S, (-14.0, 11.0)); lettering(S, 'ВОЛГА-7', 11.4, .34, y=.72); ensign(S, 'red_flag', staff=1.3); running_gear(S, 2, .45, .42, keels=False)
    return merch(S, 1936, .17, rows=6, height=8, k=3.6)


def tug(id, text, half, hw, rescue):
    """Harbour tug and the larger EPRON sea rescue tug."""
    d, fd = (1.05, 1.75) if not rescue else (1.3, 2.4)
    S = Ship('su_' + id, half, hw, -1.6 if not rescue else -1.9, d, 'trawler', pal('#25292b' if not rescue else '#1f2f3a', '#c9b78c' if not rescue else '#e6e2d3', boot='#8b3226'), fd=fd, fb=half * .36, bulwark=True, rail_h=.72, stern_cut=half * .2, bow_cut=half * .22, boarding=(-half * .42, -half * .42 + 1.4), deck_mat='steeldeck')
    L, h = S.L, half
    if rescue: below(S, 'engine', 1.7, -3.4, .5, 'engine', hatch_z=-2.9, stations=[('repair', .9, -1.9)])
    z0, z1 = (-1.6, 2.0) if not rescue else (1.0, 4.0)
    if not rescue:
        x = hw - .75; r = cabin(S, 'super', 'boiler_house', x, d, z0, z1, 'engine', door_aft=True); L.station('repair', (x - .4, d + 1.0, z0 + 1.0)); L.station('info', (0, d + 1.2, z0 - .15)); add_ladder(L, 'super', x - .4, d, r, z0, width=.36); rails(L, r, -x, x, z0, z1, gaps=('aft', 'fwd'))
        b = bridge_room(S, 'wheelhouse', 1.05, r, z1 - 1.55, z1 - .02); soviet_funnel(L, z0 + .72, r, 2.7, .46, 3); mast(L, z1 - 1.55, b, 2.8, .06, yards=((.6, .7),), rake=3)
        for s in (-1, 1): cowl(L, s * .82, r, z0 + .5, .8, .12)
    else:
        x = 1.35; r = cabin(S, 'super', 'house', x, d, z0 - .3, h * .36 - .1, 'mess', door_aft=True) if False else None
        f0 = h * .36 + .6; r = cabin(S, 'super', 'fore_house', 1.45, fd, f0, f0 + 3.6, 'quarters', door_aft=True, seats=2); L.station('info', (0, fd + 1.2, f0 - .15)); add_ladder(L, 'super', 1.05, fd, r, f0, width=.36)
        b = bridge_room(S, 'wheelhouse', 1.25, r, f0 + 1.1, f0 + 3.4, wings=2.1); searchlight(L, 0, b, f0 + 2.8, .24); mast(L, f0 + .5, r, 7.4, .11, yards=((.6, 1.3), (.8, .8)), rake=2, wires=((-h * .7, 5.4),)); soviet_funnel(L, 1.9, d, 4.4, .62, 3)
        a = cabin(S, 'aft', 'dive_store', 1.2, d, -6.2, -3.9, 'cargo', door_aft=True); rails(L, a, -1.2, 1.2, -6.2, -3.9, g='aft'); derrick(L, 0, d, -3.0 - .55 + .2, 5.0, 4.0, 196, r=.15) if False else derrick(L, 1.45, d, -.2 + .9, 4.8, 3.2, 150, r=.15)
        for s in (-1, 1):
            L.cyl('amid', 'fire_monitor', 'red', s * .8, a + .45, -4.6, .09, .9, axis='y', sides=10); L.cyl('amid', 'monitor_nozzle', 'brass', s * .8, a + .95, -4.95, .07, .9, axis='z', sides=10, r2=.05, rot=(24, 0, 0)); boat(S, s * (hw - .58), d + .5, 2.0 - .1, 2.0, .28, deck=d); cowl(L, s * 1.0, d, .95, .9, .13)
    zt = z0 - 1.6 if not rescue else -7.6                    # towing hook, bitts and tow beams
    L.box('deckgear', 'tow_bed', 'metal', -.32, d - .02, zt - .3, .32, d + .5, zt + .3, solid=True); L.box('deckgear', 'tow_hook', 'metal', -.09, d + .5, zt - .55, .09, d + .7, zt + .15); L.cyl('deckgear', 'tow_ring', 'brass', 0, d + .62, zt - .5, .16, .10, axis='x', sides=12)
    for z in (-h * .62, -h * .78):
        w = S.w(z) - .10; L.cyl('deckgear', 'tow_beam', 'metal', 0, d + 1.95, z, .07, w * 2, axis='x', sides=10)
        for s in (-1, 1): strut(L, 'deckgear', 'tow_beam_leg', 'metal', (s * w, d + .5, z), (s * w, d + 1.97, z), .06)
    for s in (-1, 1):
        z = -h * .7
        while z < h * .75: L.cyl('hull', 'tyre_fender', 'rubber', s * (S.w(z) + .07), .52, z, .28, .17, axis='x', sides=12); z += 1.5
        locker(L, s * .95, d, -h * .56 if rescue else zt - .1, .5, .55, .6)
    zl = -h * .56 if rescue else zt - .1
    L.station('cargo', (.95, d + .7, zl)); L.station('fuel', (-.95, d + .7, zl))
    L.box('hull', 'bow_pudding', 'rope', -.30, fd - .75, h - .34, .30, fd + .2, h + .12); anchors(S, h * .74, h * .88, .7); bollards(S, (-h * .9, h * .58)); lettering(S, text, h * .60, .30, y=fd - .62); ensign(S, 'red_flag', staff=1.5); running_gear(S, 1, r=.62 if not rescue else .72)
    return merch(S, 1936, .22 if not rescue else .26, rows=2 if not rescue else 4, height=8 if not rescue else 10, oil=False, k=7.5)


def fishing(id, text, half, hw, size, year):
    """Fishing fleet: decked motor boat, Black Sea seiner and steam trawler. The stern works the shared animated trawl rig."""
    d = {0: .70, 1: .95, 2: 1.15}[size]
    fd = {0: None, 1: 1.5, 2: 2.1}[size]
    cuts = (.2, 2.0) if size == 0 else ()
    S = Ship('su_' + id, half, hw, {0: -.85, 1: -1.35, 2: -1.7}[size], d, 'fisher', pal({0: '#3e6c78', 1: '#2f5d74', 2: '#26292b'}[size], {0: '#d8cfb6', 1: '#e2dcc8', 2: '#b98c4e'}[size]), fd=fd, fb=half * .38, bulwark=size > 0, rail_h=.45 if size == 0 else .72,
             stern_cut=half * .2, bow_cut=half * .24, deck_mat='wooddeck', cuts=cuts, boarding=(-1.05, -.05) if size == 0 else (-1.9, -.9) if size == 1 else (-half * .20, -half * .20 + 1.5))
    L, h = S.L, half
    k = {0: .58, 1: .86, 2: 1.0}[size]
    rig_z = -h + 8 * k
    if size == 0:
        t = trunk(S, 'wheelhouse', .80, .2, 2.0, -.28, 1.78, None, helm=True, stations=[('repair', .6, .9, .45), ('info', -.6, 1.2, .55)], wall='super'); mast(L, 2.35, d, 3.6, .06, yards=((.7, .6),), rake=0, wires=((-h + .5, 2.0),)); soviet_funnel(L, .75, t, .6, .14, 0, pipes=0) if False else L.cyl('amid', 'exhaust', 'funnel', .45, t + .4, .6, .08, .85, axis='y', sides=10, cap='rubber')
        hatch(L, 0, d, 3.15 if False else -1.35, .7, .55, .2, cover='wood'); L.station('cargo', (.3, d + .4, -1.35)); L.station('fuel', (-.3, d + .4, -1.35)); boat(S, 0, d + .1, 3.0, 1.0, .2, deck=None) if False else None
        zc = 3.3
    elif size == 1:
        r = cabin(S, 'super', 'engine_house', 1.05, d, -.6 + .1, 2.4, 'engine', door_aft=True, ports=1.0); L.station('repair', (.7, d + 1.0, .5)); L.station('info', (0, d + 1.2, -.62)); add_ladder(L, 'super', .72, d, r, -.5, width=.34); b = bridge_room(S, 'wheelhouse', .98, r, .55, 2.35); soviet_funnel(L, .02 + .1, r, 1.5, .26, 0, x=-.75, pipes=0); mast(L, 3.9, S.dk(3.9), 5.6, .09, yards=((.7, .9),), rake=0, wires=((-2.2, 3.6),)); _boom(L, 0, S.dk(3.9), 3.9, 5.0, 2.6, 160) if False else None
        for s in (-1, 1): locker(L, s * 1.2, d, 1.2 - .1, .34, .5, .8) if hw > 1.7 else None
        hatch(L, 0, S.dk(4.75), 4.75, .7, .6, .18, cover='wood'); L.station('cargo', (.8, d + .6, -1.5)); L.station('fuel', (-.8, d + .6, -1.5))
    else:
        below(S, 'fish_hold', 1.5, 1.0, 3.3, 'fish', hatch_z=1.45) if False else None
        r = cabin(S, 'super', 'engine_casing', 1.25, d, -2.7 + .3, 1.6, 'engine', door_aft=True, ports=1.2); L.station('repair', (.8, d + 1.0, -.9)); L.station('info', (0, d + 1.2, -2.52)); add_ladder(L, 'super', .9, d, r, -2.4, width=.36); rails(L, r, -1.25, 1.25, -2.4, 1.6, gaps=('aft', 'fwd'))
        b = bridge_room(S, 'wheelhouse', 1.15, r, -.08, 1.55); soviet_funnel(L, -1.35, r, 3.0, .50, 0); cowl(L, .85, r, -1.5 + .1, .8, .12); cowl(L, -.85, r, -1.4, .8, .12)
        fz = h * .38 + .5; a = cabin(S, 'super', 'fish_house', 1.2, S.dk(fz) if False else fd, fz, fz + 2.3, 'fish', door_aft=True, ports=9); mast(L, fz + 2.8, S.dk(fz + 2.8), 7.2, .11, yards=((.65, 1.2), (.82, .8)), rake=0, wires=((-1.4, 7.4),))
        for s in (-1, 1): strut(L, 'deckgear', 'trawl_gallows', 'metal', (s * (hw - .30), d, 1.9), (s * (hw - .45), d + 2.2, 2.3), .08); strut(L, 'deckgear', 'trawl_gallows', 'metal', (s * (hw - .30), d, 2.75), (s * (hw - .45), d + 2.2, 2.3), .08); L.cyl('deckgear', 'gallows_block', 'brass', s * (hw - .42), d + 2.0, 2.3, .16, .12, axis='x', sides=12)
        boat(S, 0, r + .32, -2.05 + 0, .1, .1, deck=None) if False else None
        L.station('cargo', (.9, fd + .9, fz + 1.2)); L.station('fuel', (-.9, fd + .9, fz + 1.2)); hatch(L, 0, d, 2.45, 1.1, .8, .24, cover='wood')
    for s in (-1, 1):                                        # fishermen stand clear of the net gallows on both quarters
        x, z = 1.2 * k, rig_z - 6.0 * k; L.station('deckhand', (s * x, d + .8, z), (s * x, d + .02, z))
        lifebuoy(L, s * {0: .8, 1: 1.05, 2: 1.25}[size], d + {0: .75, 1: 1.25, 2: 1.25}[size], {0: 1.1, 1: 1.2, 2: .9}[size], s)
        for n in range(3): L.box('deckgear', 'fish_box', 'wood_door', s * (S.w(h * .2) - .62) - .24, S.dk(h * .2) - .01 + n * .19, h * .2 - .3, s * (S.w(h * .2) - .62) + .24, S.dk(h * .2) + .17 + n * .19, h * .2 + .3) if size == 1 else None
    for z in (-h * .3, h * .25):
        for s in (-1, 1): L.cyl('hull', 'net_float', 'red' if z > 0 else 'white', s * (S.w(z) + .03), d - .28, z, .11, .14, axis='x', sides=10)
    if size: scuttles(S, h * .42, h * .8, .9, fd - .45, .07)
    anchors(S, h * .76, h * .87, .5 if size < 2 else .8); bollards(S, (h * .52,) if size == 0 else (h * .60,), .06 if size < 2 else .08); lettering(S, text, h * .60, {0: .20, 1: .26, 2: .32}[size], y=S.dk(h * .6) - {0: .36, 1: .48, 2: .60}[size]); ensign(S, 'red_flag', staff=1.0 if size == 0 else 1.4); running_gear(S, 1, r={0: .34, 1: .5, 2: .62}[size], keels=size > 0)
    return merch(S, year, {0: .20, 1: .215, 2: .235}[size], rows={0: 1, 1: 2, 2: 5}[size], height={0: 5, 1: 8, 2: 10}[size], oil=size < 2, k=5.0, fishing=True, rig=[round(d - 1.0 * k, 3), round(-h + 8 * k, 3), k])


KRIM = [(-9.8, 8.8, .80), (-8.6, 7.8, 1.25), (-7.0, 6.8, 1.6)]
SOVIET_CIVILIAN = {
    'su_motobot': partial(fishing, 'motobot', 'ЧАЙКА', 4.7, 1.25, 0, 1936), 'su_seiner': partial(fishing, 'seiner', 'СЕЙНЕР 12', 6.8, 1.75, 1, 1936), 'su_trawler_rt': partial(fishing, 'trawler_rt', 'РТ-38 АСКОЛЬД' if False else 'РТ-43', 9.2, 2.2, 2, 1936),
    'su_harbour_tug': partial(tug, 'harbour_tug', 'СИЛЬНЫЙ', 6.4, 1.95, False), 'su_epron_rescue': partial(tug, 'epron_rescue', 'ЭПРОН', 11, 2.35, True),
    'su_moskvitch': partial(river, 'moskvitch', 'МОСКВИЧ', 7.6, 1.6, [(-5.6, 3.8, .34)], -.75, .72, 1, 1948, .22, (1.4, 3.5)),
    'su_moscow_canal': partial(river, 'moscow_canal', 'ИОСИФ СТАЛИН', 17, 2.9, [(-12.0, 11.2, .55), (-10.0, 9.2, .9)], -1.0, 1.0, 3, 1937, .24, (5.6, 8.2)),
    'su_river_barge': barge,
    'su_lesovoz': partial(freighter, 'lesovoz', 'ТОВАРИЩ КРАСИН', 1936, 23, 3.5, 'merchant', '#2c3032', holds=((9.6, 4.6), (-11.2, 5.0)), logs=True),
    'su_liberty': partial(freighter, 'liberty', 'ОДЕССА', 1943, 29, 3.95, 'liberty', '#6d757a', holds=((9.2, 4.0), (17.0, 4.2), (-10.0, 4.0), (-18.0, 4.2)), oil=True, guns=True, sup='#9aa1a3', d=2.3, speed=.225),
    'su_sovetskaya_neft': tanker,
    'su_kooperatsiya': partial(passenger, 'kooperatsiya', 'КООПЕРАЦИЯ', 1936, 22.5, 3.5, '#26292c', [(-8.4, 7.6, .85), (-6.8, 6.8, 1.3)], [(-.6, .95, 2, 3.6)], .26, 3, hold_z=(-15.4, 13.2), form='merchant'),
    'su_krim': partial(passenger, 'krim', 'КРЫМ', 1936, 25.5, 3.6, '#f0eee6', KRIM, [(1.6, .95, 3, 2.6), (-3.0, .95, 3, 2.6)], .285, 4, stripe=True, hold_z=(-17.0, 15.2)),
    'su_abkhaziya': partial(passenger, 'abkhaziya', 'АБХАЗИЯ', 1936, 25.5, 3.6, '#26292c', KRIM, [(1.6, .95, 0, 2.4), (-3.0, .95, 0, 2.4)], .28, 4, hold_z=(-17.0, 15.2)),
    'su_iosif_stalin': partial(passenger, 'iosif_stalin', 'ИОСИФ СТАЛИН', 1940, 30, 4.2, '#2a2d30', [(-15.0, 13.0, .85), (-13.4, 11.6, 1.2), (-11.0, 10.4, 1.6)], [(2.6, 1.2, 7, 3.4), (-4.4, 1.2, 7, 3.4)], .33, 6, cruiser=True, masts=(.62, -.68)),
    'su_ib_stalin': partial(icebreaker, 'ib_stalin', 'И. СТАЛИН', 1938, 20.5, 4.4, [(3.2, 1.2, 4.4), (-2.6, 1.2, 4.4)], '#26282a', '#e2d9bf', (-5.4, 11.0), plane=True),
    'su_ib_kaganovich': partial(icebreaker, 'ib_kaganovich', 'Л. КАГАНОВИЧ', 1939, 20.5, 4.4, [(3.2, 1.2, 4.4), (-2.6, 1.2, 4.4)], '#262a2e', '#c9ac6b', (-5.4, 11.0)),
    'su_ib_mikoyan': partial(icebreaker, 'ib_mikoyan', 'А. МИКОЯН', 1941, 20.5, 4.4, [(3.2, 1.2, 4.2), (-2.6, 1.2, 4.2)], '#6f7b80', '#949d9e', (-5.4, 11.0), armed=True),
    'su_ib_lenin': partial(icebreaker, 'ib_lenin', 'ЛЕНИН', 1936, 16.5, 3.9, [(2.2, .85, 5.0), (-1.6, .85, 5.0)], '#1f2224', '#d9bd84', (-3.8, 8.6), lenin=True),
}
