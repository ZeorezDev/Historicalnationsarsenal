"""Patrol ships, motor boats, minesweepers, river forces, auxiliaries and the salvage ship Kommuna."""
from functools import partial
from fleet.soviet_kit import *

NAVY = dict(hull_col='#87918f', super_col='#a3aaa7', deck_col='#8d7550', steel_col='#64493c', funnel_col='#969d9a', boot_col='#7d2d25')


def uragan():
    h = 11.5
    S = Ship('su_uragan', h, 1.75, -1.6, 1.25, 'destroyer', dict(NAVY), fd=2.3, fb=2.6, stern_cut=2.4, bow_cut=2.4, flare_from=4, flare=1.1, boarding=(-7.0, -5.4))
    L, d, f = S.L, 1.25, 2.3
    below(S, 'engine', 1.45, -5.0, -1.6, 'engine', hatch_z=-4.5, stations=[('repair', .7, -3.5)])
    r = cabin(S, 'super', 'fore_house', 1.12, f, 3.1, 6.2, 'quarters', door_aft=True, ports=1.1); L.station('info', (0, f + 1.2, 2.9)); add_ladder(L, 'super', .82, f, r, 3.1, width=.34)
    b = bridge_room(S, 'wheelhouse', 1.05, r, 4.1, 6.1, wings=1.75); add_ladder(L, 'bridge', .72, r, b, 4.1, width=.32); rangefinder(L, 0, b, 5.4, 1.7, .34)
    mast(L, 3.75, r, 7.2, .10, yards=((.62, 1.4), (.82, .8)), rake=5, wires=((-6.4, 5.4),)); mast(L, -7.6, d, 5.0, .08, yards=((.75, .9),), rake=4, wires=((-h + .3, d + 1.7),))
    for z in (1.2, -2.4): funnel(L, z, d, 3.7, .55, 5, .52, pipes=1)
    torpedo_tubes(L, d, -.75, 3, 2.1)
    mount(L, 'shield', (0, f, 8.2), BOW, 1, 1.9); mount(L, 'shield', (0, d, -8.9), STERN, 1, 1.9)
    for s in (-1, 1):
        mount(L, 'aa', (s * 1.15, d, -6.0 + .9), (15, 165) if s > 0 else (-165, -15), 1, 1.0); boat(S, s * 1.32, d + .5, 1.0, 1.9, .27, deck=d); cowl(L, s * .85, d, 2.2, .8, .11)
        locker(L, s * .95, d, -7.2, .5, .6, .8); lifebuoy(L, s * 1.12, f + 1.2, 5.4, s); raft(L, s * 1.3, d, -2.7, .4, .9)
    L.station('cargo', (.95, d + .7, -7.2)); L.station('fuel', (-.95, d + .7, -7.2))
    scuttles(S, -9.5, 2.2, 1.0, .66, .07, skip=[(-7.3, -5.1)]); scuttles(S, 3.1, 9.2, 1.0, 1.6, .07); charges(S, -10.9, .55, 2); mines(S, -10.1, -9.5, 1.0) if False else None
    anchors(S, 9.4, 10.3, .7); dress(S, (-9.9, 9.0 - 2.2)); lettering(S, 'УРАГАН', -8.6, .26, y=.5); ensign(S, staff=1.7); running_gear(S, 2, .45, .42)
    return finish(S, 'military', 1936, 280, .31, 260, 2, 10, 38000, 1.5)


def fugas():
    h = 10.5
    S = Ship('su_fugas', h, 1.8, -1.55, 1.2, 'trawler', dict(NAVY, hull_col='#7d8885'), fd=2.2, fb=1.6, stern_cut=2.2, bow_cut=2.0, boarding=(-5.4, -3.9))
    L, d, f = S.L, 1.2, 2.2
    r = cabin(S, 'super', 'deckhouse', 1.15, d, -3.4, 1.1, 'engine', door_aft=True, ports=1.1); L.station('repair', (.8, d + 1.0, -1.0))
    b0 = cabin(S, 'super', 'fore_house', 1.12, f, 2.2, 4.9, 'quarters', door_aft=True, ports=1.0); L.station('info', (0, f + 1.2, 2.0)); add_ladder(L, 'super', .82, f, b0, 2.2, width=.34)
    b = bridge_room(S, 'wheelhouse', 1.05, b0, 3.0, 4.85, wings=1.8); add_ladder(L, 'bridge', .72, b0, b, 3.0, width=.32)
    add_ladder(L, 'super', .8, d, r, -3.4, width=.34); rails(L, r, -1.15, 1.15, -3.4, 1.1, gaps=('aft', 'fwd'))
    funnel(L, -1.2, r, 2.3, .52, 6, .5, pipes=1); mast(L, 2.65, b0, 6.6, .10, yards=((.6, 1.3), (.8, .8)), rake=3, wires=((-3.2, 5.8),)); searchlight(L, 0, b, 4.3, .20)
    mount(L, 'shield', (0, f, 6.9), BOW, 1, 1.8); mount(L, 'open', (0, r, -2.7), (30, 330), 1, 1.1, kind='LIGHT', axis=.6)
    for s in (-1, 1):
        mount(L, 'aa', (s * .8, b0 - 0, 2.55) if False else (s * 1.3, d, -6.2), (15, 165) if s > 0 else (-165, -15), 1, .95)
        L.cyl('deckgear', 'paravane', 'red', s * 1.05, d + .32, -8.4, .15, 1.3, axis='z', sides=10, r2=.07); L.box('deckgear', 'paravane_fin', 'metal', s * 1.05 - .3, d + .30, -8.8, s * 1.05 + .3, d + .34, -8.6); L.box('deckgear', 'paravane_chock', 'wood', s * 1.05 - .16, d - .01, -8.5, s * 1.05 + .16, d + .20, -8.2)
        derrick(L, s * 1.25, d, -9.0 + .1, 1.9, 1.3, 180, r=.07, g='deckgear'); raft(L, s * 1.4, d, .4, .32, .9); cowl(L, s * .7, r, .6, .7, .11); lifebuoy(L, s * 1.15, d + 1.2, -2.3, s)
    boat(S, 1.45, d + .5, -1.4, 1.8, .26, deck=d)
    reel(L, 0, d, -7.0, 1.3, .36); locker(L, .9, d, -4.4 - .1, .4, .6, .5) if False else None
    L.box('deckgear', 'sweep_winch', 'engine', -.55, d, -5.9, .55, d + .55, -5.3, solid=True); L.cyl('deckgear', 'winch_drum', 'rope', 0, d + .62, -5.6, .24, .9, axis='x', sides=12)
    L.station('cargo', (.55, d + .7, -5.6)); L.station('fuel', (-.55, d + .7, -5.6))
    scuttles(S, -8.6, 1.2, 1.0, .64, .07, skip=[(-5.7, -3.6)]); scuttles(S, 2.2, 8.2, 1.0, 1.55, .07); mines(S, -8.9, -7.7, 1.45) if False else None
    anchors(S, 8.4, 9.3, .7); dress(S, (-9.4, 7.6)); lettering(S, 'ФУГАС', -8.2, .26, y=.5); ensign(S, staff=1.6); running_gear(S, 2, .42, .42)
    return finish(S, 'military', 1937, 260, .245, 240, 2, 10, 34000, 1.2)


def pr122():
    h = 9
    S = Ship('su_pr122', h, 1.5, -1.25, 1.1, 'destroyer', dict(NAVY), fd=1.75, fb=1.6, stern_cut=1.7, bow_cut=1.9, flare_from=3, flare=1.1, boarding=(-4.6, -3.2), cuts=(-3.0, -.2))
    L, d, f = S.L, 1.1, 1.75
    trunk(S, 'engine_trunk', 1.0, -3.0, -.2, -.35, 1.95, 'engine', windows=False, stations=[('repair', .7, 1.0, -1.5)])
    b = bridge_room(S, 'wheelhouse', 1.0, f, 2.2, 4.4); L.station('info', (0, f + 1.2, 2.1)); add_ladder(L, 'bridge', .60, f, b, 2.2, width=.32); rails(L, b, -1.0, 1.0, 2.2, 4.4, gaps=('aft',))
    L.box('bridge', 'open_bridge_screen', 'super', -.85, b, 4.1, .85, b + .7, 4.2); searchlight(L, .5, b, 3.0, .18); mast(L, 2.6, b, 4.6, .08, yards=((.55, 1.0), (.78, .6)), rake=4, wires=((-7.4, 3.0),))
    funnel(L, -1.4, 1.95, 1.2, .36, 10, .32, pipes=0, solid=False)
    mount(L, 'open', (0, f, 6.0), BOW, 1, 1.6); mount(L, 'aa', (0, d, -4.1 - .9), (30, 330), 1, 1.05); mount(L, 'aa', (0, 1.95, -2.5), (25, 335), 1, 1.0)
    for s in (-1, 1): locker(L, s * .85, d, .7, .5, .55, .8); cowl(L, s * .55, 1.95, -.55, .5, .09); lifebuoy(L, s * 1.0, f + 1.1, 3.6, s); L.cyl('deckgear', 'smoke_float', 'super_dark', s * .5, d + .24, -8.2 + .3, .16, .5, axis='y', sides=10)
    L.station('cargo', (.85, d + .6, .7)); L.station('fuel', (-.85, d + .6, .7)); raft(L, 0, d, .75, .6, .9)
    charges(S, -7.4, .95, 3); scuttles(S, 2, 7.2, .95, 1.15, .065); anchors(S, 7.3, 8.1, .6); dress(S, (-6.0, 5.2 - .3)); lettering(S, 'БО-201', 5.4, .24, y=.55, color='#f2efe4'); ensign(S, staff=1.4); running_gear(S, 3, .5, .34)
    return finish(S, 'military', 1941, 170, .315, 170, 1, 8, 24000, .95)


def mo4():
    h = 6.9
    S = Ship('su_mo4', h, 1.4, -1.0, .95, 'destroyer', dict(NAVY, hull_col='#7e8b8c'), stern_cut=1.2, bow_cut=1.6, flare_from=2.4, flare=1.1, rail_h=.6, boarding=(-3.3, -2.1), cuts=(-1.7, .9), deck_mat='wooddeck')
    L, d = S.L, .95
    t = trunk(S, 'cabin', 1.0, -1.7, .9, -.25, 1.80, 'engine', stations=[('repair', .7, 1.0, -.4)])
    add_ladder(L, 'super', .62, d, t, -1.7, width=.32)       # open bridge on the cabin roof
    L.box('bridge', 'bridge_screen', 'super', -.96, t, .74, .96, t + .92, .84, solid=True); L.box('glass', 'wind_glass', 'glass', -.9, t + .92, .77, .9, t + 1.22, .80)
    for s in (-1, 1): L.box('bridge', 'bridge_side', 'super', s * .96, t, -.55, s * .88, t + .92, .75, solid=True); L.box('bridge', 'side_lamp', 'red' if s > 0 else 'green', s * .96, t + .5, .3, s * 1.06, t + .72, .62)
    rails(L, t, -.95, .95, -1.65, -.6, gaps=('aft', 'fwd')); add_helm_console(L, 'bridge', 0, t, .42)
    mast(L, -1.2 + .25, t, 3.6, .06, yards=((.6, .8),), rake=6, wires=((-h + .3, d + 1.2),)); searchlight(L, -.6, t, -.75 - .1, .14)
    mount(L, 'aa', (0, d, 3.4), BOW, 1, 1.25, kind='SECONDARY', axis=.60); mount(L, 'aa', (0, d, -3.6), STERN, 1, 1.25, kind='SECONDARY', axis=.60)
    mount(L, 'aa', (0, d, 1.75), (-150, 150), 1, .8)
    for s in (-1, 1): locker(L, s * .85, d, 2.45, .4, .42, .6); cowl(L, s * .8, t, .55 - .2, .3, .07) if False else None; L.cyl('hull', 'exhaust', 'rubber', s * S.side(-2.0, .3), .32, -1.0, .08, .12, axis='x', sides=8); raft(L, s * .9, d, -2.6 - .4, .3, .6)
    L.station('cargo', (.85, d + .5, 2.45)); L.station('fuel', (-.85, d + .5, 2.45)); L.station('info', (0, d + 1.0, -1.72))
    hatch(L, 0, d, 4.75, .5, .5, .14); charges(S, -6.4, .75, 3); scuttles(S, 1.4, 4.8, .8, .55, .06); anchors(S, 5.5, 6.2, .5); dress(S, (-5.0, 4.4)); lettering(S, '012', 4.6, .30, y=.42); ensign(S, staff=1.2); running_gear(S, 3, .5, .28)
    return finish(S, 'military', 1937, 70, .37, 90, 1, 6.5, 14000, .6)


def torpedo_boat(id, half, hw, d3):
    """G-5: all-metal turtleback with stern troughs. D-3: hard-chine wooden boat with side-launching racks."""
    d, top = (.62, 1.72) if not d3 else (.95, 1.92)
    z0, z1 = (-.5, 1.3) if not d3 else (.2, 2.2)
    S = Ship('su_' + id, half, hw, -.62 if not d3 else -.9, d, 'boat', dict(NAVY, hull_col='#7f8d92', steel_col='#7b878a' if not d3 else '#6a6e6d', boot_col='#4c5557' if not d3 else '#7d2d25'), stern_cut=.6, bow_cut=1.4,
             rail_h=0 if not d3 else .5, flare_from=half * .1, flare=1.12, boarding=(-1.5, -.7) if not d3 else (-1.6, -.5), cuts=(z0, z1), bilge_factor=.3)
    L = S.L
    x = .78 if not d3 else .85
    trunk(S, 'wheelhouse', x, z0, z1, top - 2.02, top, None, helm=True, stations=[('repair', x - .2, .9, z0 + .35), ('info', -x + .2, 1.2, z0 + .5)])
    L.box('below', 'gauge_board', 'super_dark', -x + .08, top - .80, z1 - .16, x - .08, top - .5, z1 - .09)
    if not d3:                                               # rounded turtleback foredeck, fairing and stern troughs
        for k, (a, b, w, y) in enumerate(((1.3, 2.6, .74, .74), (2.6, 3.7, .55, .60), (3.7, 4.6, .34, .42))):
            L.cyl('hull', 'turtleback', 'hull', 0, d - .30, (a + b) / 2, y, b - a + .02, axis='z', sides=16, r2=(.60, .42, .30)[k])
        for s in (-1, 1):
            L.box('deckgear', 'trough_side', 'metal', s * .20, d - .02, -4.95, s * .27, d + .34, -1.6); L.box('deckgear', 'trough_side', 'metal', s * .84, d - .02, -4.95, s * .91, d + .34, -1.6); L.box('deckgear', 'trough_bed', 'super_dark', s * .27, d - .02, -4.95, s * .84, d + .05, -1.6)
            L.cyl('deckgear', 'torpedo', 'engine', s * .555, d + .27, -3.2, .20, 2.5, axis='z', sides=12, r2=.20); L.cyl('deckgear', 'torpedo_nose', 'brass', s * .555, d + .27, -1.88, .20, .18, axis='z', sides=12, r2=.09); L.cyl('deckgear', 'torpedo_tail', 'engine', s * .555, d + .27, -4.62, .06, .36, axis='z', sides=10, r2=.20)
            for z in (-2.2, -4.0): L.box('deckgear', 'torpedo_strap', 'metal', s * .30, d + .44, z - .05, s * .81, d + .49, z + .05)
            L.solid(s * .2, d, -4.9, s * .91, d + .46, -1.75); L.cyl('hull', 'exhaust', 'rubber', s * S.side(-.2, .35), .36, -.2, .08, .14, axis='x', sides=8)
        L.solid(-.5, d, 1.3, .5, d + .4, 2.6)
        mount(L, 'cup', (0, top, -.05 + .1), (-170, 170), 1, .85)
        L.station('cargo', (.55, d + .5, -1.7)); L.station('fuel', (-.55, d + .5, -1.7))
        mast(L, .9, top, 1.7, .04, yards=((.6, .5),), rake=12)
    else:
        for s in (-1, 1):
            L.cyl('deckgear', 'torpedo', 'engine', s * 1.0, d + .30, -2.9, .20, 2.7, axis='z', sides=12); L.cyl('deckgear', 'torpedo_nose', 'brass', s * 1.0, d + .30, -1.46, .20, .2, axis='z', sides=12, r2=.09); L.cyl('deckgear', 'torpedo_tail', 'engine', s * 1.0, d + .30, -4.42, .06, .36, axis='z', sides=10, r2=.20)
            for z in (-3.9, -2.0): L.box('deckgear', 'drop_gear', 'metal', s * .74, d - .02, z - .08, s * 1.24, d + .16, z + .08); strut(L, 'deckgear', 'drop_arm', 'metal', (s * .74, d, z), (s * 1.0, d + .56, z), .035); strut(L, 'deckgear', 'drop_arm', 'metal', (s * 1.0, d + .56, z), (s * 1.24, d, z), .035)
            L.solid(s * .78, d, -4.4, s * 1.22, d + .5, -1.5); L.cyl('hull', 'exhaust', 'rubber', s * S.side(-1, .4), .45, -4.6, .09, .14, axis='x', sides=8)
        mount(L, 'aa', (0, d, -3.0), (20, 340), 1, .9); mount(L, 'cup', (0, d, 3.0), (-150, 150), 1, .8)
        hatch(L, 0, d, -4.9, .7, .6, .14); hatch(L, 0, d, -1.55, .5, .45, .12) if False else None
        L.station('cargo', (.4, d + .3, -4.9)); L.station('fuel', (-.4, d + .3, -4.9)); mast(L, .7, top, 2.4, .05, yards=((.6, .6),), rake=8, wires=((-half + .3, d + 1.1),)); searchlight(L, .5, top, 1.6, .13)
    if d3: anchors(S, 4.0, 4.9, .45)
    else:
        L.station('anchor', (0, d + .4, 3.6)); L.pivots['anchor'] = [-.42, .5, 3.9]; L.box('anchor', 'anchor_stock', 'metal', -.50, .12, 3.84, -.36, .56, 3.96); L.box('anchor', 'anchor_fluke', 'metal', -.62, .06, 3.82, -.24, .18, 3.98)
    bollards(S, (-half * .86,), .055) if d3 else None
    lettering(S, '122' if not d3 else '32', half * .42, .32, y=.16 if not d3 else .35); ensign(S, staff=1.0)
    running_gear(S, 2 if not d3 else 3, .42, .24, keels=False)
    return finish(S, 'military', 1936 if not d3 else 1940, 38 if not d3 else 60, .46 if not d3 else .41, 50 if not d3 else 75, 1, 3.6, 9000, .55)


def bka(id, half, hw, turrets, text):
    """Armoured river gunboats with tank turrets and a low armoured conning cabin."""
    z0, z1 = -1.2, 1.3
    S = Ship('su_' + id, half, hw, -.72, .62, 'monitor', dict(NAVY, hull_col='#6e7a68', super_col='#7f8b77', steel_col='#59604f', boot_col='#3b3f3c'), stern_cut=1.1, bow_cut=1.5, rail_h=.45, boarding=(-3.6, -2.5) if turrets > 1 else (-3.2, -2.2), cuts=(z0, z1), bilge_factor=.3)
    L, d = S.L, .62
    t = trunk(S, 'armoured_cabin', .98, z0, z1, -.42, 1.60, 'engine' if half > 6 else None, stations=[('repair', .7, 1.0, -.3)], windows=False)
    c = t                                                    # conning cabin with vision slits, steered from the open top
    for s in (-1, 1):
        L.box('bridge', 'conning_side', 'turret', s * .74, c, -.30, s * .64, c + .82, 1.05, solid=True); L.box('bridge', 'slit', 'rubber', s * .74, c + .52, .1, s * .755, c + .60, .8)
        L.box('hull', 'belt_armour', 'super_dark', s * (S.w(0) + .0), -.18, -2.2, s * (S.w(0) + .06), d - .06, 2.2); L.box('bridge', 'side_lamp', 'red' if s > 0 else 'green', s * .74, c + .2, .7, s * .84, c + .4, .95)
        raft(L, s * 1.15, d, -1.7, .24, .6) if False else None; cowl(L, s * .62, t, -.85, .3, .08); lifebuoy(L, s * .98, 1.15, -.2, s)
    L.box('bridge', 'conning_front', 'turret', -.64, c, .95, .64, c + .82, 1.05, solid=True); L.box('bridge', 'slit', 'rubber', -.5, c + .52, 1.05, .5, c + .60, 1.065); add_helm_console(L, 'bridge', 0, c, .62)
    add_ladder(L, 'bridge', -.5, d, t, z0, width=.32)
    mast(L, -.62, t, 3.2, .05, yards=((.62, .7), (.8, .4)), rake=4, wires=((-half + .4, d + .9),)); searchlight(L, .45, t, -.75 + .1, .13)
    zf = half * .46
    mount(L, 'tank', (0, d, zf), BOW, 1, 1.5)
    if turrets > 1: mount(L, 'tank', (0, d, -half * .62), STERN, 1, 1.5); mount(L, 'cup', (0, d, -2.05), (30, 330), 2, .8, .14)
    else: mount(L, 'cup', (0, d, -half * .62), STERN, 2, .8, .14); mount(L, 'cup', (0, d, zf - 1.5) , (-150, 150), 1, .8) if half > 6 else None
    for s in (-1, 1): locker(L, s * .8, d, -half * .82, .4, .36, .5)
    L.station('cargo', (.8, d + .4, -half * .82)); L.station('fuel', (-.8, d + .4, -half * .82)); L.station('info', (.4, d + .8, z0 - .02))
    mines(S, -half * .5, -half * .5 + .6, .95) if False else None
    anchors(S, half * .73, half * .86, .5); dress(S, (-half * .92, half * .62)); lettering(S, text, half * .60, .27, y=.18); ensign(S, staff=1.1); running_gear(S, 2 if turrets > 1 else 1, .4, .27, keels=False)
    return finish(S, 'military', 1936, 62 if turrets > 1 else 45, .27 if turrets > 1 else .26, 130 if turrets > 1 else 95, 1, 5, 12000, .5)


def zheleznyakov():
    h, d = 10, .85
    S = Ship('su_zheleznyakov', h, 1.95, -.95, d, 'monitor', dict(NAVY, hull_col='#7b867d', super_col='#929c91', steel_col='#565e55', boot_col='#33383a'), stern_cut=1.6, bow_cut=1.9, rail_h=.55, boarding=(-5.4, -4.0), cuts=(-3.4, -.8, .2, 3.0), bilge_factor=.3)
    L = S.L
    trunk(S, 'engine_casing', 1.3, -3.4, -.8, -.60, 1.55, 'engine', windows=False, stations=[('repair', .95, 1.0, -1.7)])
    t = trunk(S, 'command_post', 1.25, .6, 3.0, -.30, 2.0, 'mess' if False else None, stations=[], out=.12) if False else trunk(S, 'command_post', 1.25, .2, 3.0, -.45, 1.75, None, out=-.3)
    b = bridge_room(S, 'conning', 1.05, t, 1.25, 2.95, wall='turret'); add_ladder(L, 'super', .85, d, t, .2, width=.32); add_ladder(L, 'bridge', .72, t, b, 1.25, width=.32); rails(L, b, -1.05, 1.05, 1.25, 2.95, gaps=('aft',), h=.7)
    rangefinder(L, 0, b, 2.2, 1.9, .36); mast(L, 1.75, b, 5.0, .10, 'tripod', yards=((.62, 1.2), (.8, .7)), rake=3, spread=.45, wires=((-8.8, 2.6),))
    mount(L, 'mk5', (0, d, 6.0), BOW, 2, 2.4, .52, kind='SECONDARY', axis=.62); mount(L, 'aa', (0, 1.55, -2.7), (30, 330), 2, 1.1, .16, kind='LIGHT'); mount(L, 'open', (0, d, -7.6), STERN, 1, 1.3, axis=.6)
    funnel(L, -1.5, 1.55, 1.5, .42, 4, .4, pipes=1, solid=False)
    for s in (-1, 1): cowl(L, s * .8, 1.55, -1.1, .5, .1); boat(S, s * 1.55, d + .42, -2.0, 1.7, .24, deck=d); locker(L, s * 1.2, d, -6.6, .5, .5, .7); mount(L, 'aa', (s * 1.4, d, 3.7), (5, 150) if s > 0 else (-150, -5), 1, .9); lifebuoy(L, s * 1.05, t + 1.1, 2.2, s)
    L.station('cargo', (1.2, d + .5, -6.6)); L.station('fuel', (-1.2, d + .5, -6.6)); L.station('info', (0, d + .8, .15))
    hatch(L, 0, d, -5.9, .7, .7, .16); scuttles(S, -7.4, 4.4, 1.1, .42, .065, skip=[(-5.7, -3.7)]); anchors(S, 8.0, 8.9, .6); dress(S, (-8.8, 7.7 - .2)); lettering(S, 'ЖЕЛЕЗНЯКОВ', -8.0, .22, y=.42); ensign(S, staff=1.4); running_gear(S, 2, .42, .34, keels=False)
    return finish(S, 'military', 1936, 190, .21, 300, 2, 8, 26000, .9)


def marti():
    """Minelayer Marti, the rebuilt imperial yacht: clipper bow, three raked masts, two tall funnels."""
    h = 21
    S = Ship('su_marti', h, 2.7, -2.1, 1.9, 'svetlana', dict(NAVY, hull_col='#6f7a7e', super_col='#949d9e'), sheer=.9, fb=h * .45, deck_mat='wooddeck', stern_cut=4, bow_cut=4.2, boarding=(-9.6, -7.8))
    L, d = S.L, 1.9
    strut(L, 'hull', 'bowsprit', 'wood', (0, S.dk(h - .6) - .1, h - .9), (0, S.dk(h) + .75, h + 1.6), .13, .07); L.box('hull', 'bow_scroll', 'brass', -.10, S.dk(h) - .55, h - .5, .10, S.dk(h) - .25, h + .1)
    below(S, 'engine', 2.0, -5.2, .0, 'engine', depth=2.2, hatch_z=-4.7, stations=[('repair', 1.0, -3.2)])
    r = cabin(S, 'super', 'long_house', 1.65, d, 2.8, 9.0, 'saloon' if False else 'quarters', door_aft=True, door_fwd=True, seats=4); L.station('info', (0, d + 1.2, 2.6)); add_ladder(L, 'super', 1.25, d, r, 2.8); rails(L, r, -1.65, 1.65, 2.8, 9.0, gaps=('aft',))
    b = bridge_room(S, 'wheelhouse', 1.4, r, 6.2, 8.4, wings=2.6); add_ladder(L, 'bridge', 1.05, r, b, 6.2, width=.36); rangefinder(L, 0, b, 7.5, 2.0, .4)
    a = cabin(S, 'aft', 'aft_house', 1.55, d, -13.4, -9.2 - .4, 'cargo', door_fwd=True, door_aft=True); L.station('cargo', (.95, d + .9, -10.8)); L.station('fuel', (-.95, d + .9, -10.8)); add_ladder(L, 'aft', 1.15, d, a, -9.6, face='fwd'); rails(L, a, -1.55, 1.55, -13.4, -9.6, g='aft', gaps=('fwd',))
    for z in (1.0, -6.6): funnel(L, z, d, 6.2, .82, 11, .8, pipes=2)
    mast(L, 4.4, r, 10.5, .15, yards=((.6, 2.0), (.8, 1.2)), rake=9, wires=((-7.2, 11.2),)); mast(L, -8.2, d, 12, .15, yards=((.66, 1.7),), rake=9, wires=((-15.4, 10.4),)); mast(L, -15.2, d, 10.2, .13, yards=((.7, 1.4),), rake=9, wires=((-h + .4, d + 2),))
    mount(L, 'shield', (0, S.dk(12.8), 12.8), BOW, 1, 2.0); mount(L, 'shield', (0, d, -17.0), STERN, 1, 2.0)
    for s in (-1, 1):
        arc = (15, 165) if s > 0 else (-165, -15)
        mount(L, 'shield', (s * 1.75, d, 11.0 - .6), (0, 150) if s > 0 else (-150, 0), 1, 1.9); mount(L, 'open', (s * 1.6, d, -14.6), arc, 1, 1.4); mount(L, 'aa', (s * 1.2, r, 4.0), arc, 1, 1.0)
        for z in (3.9, 7.0): boat(S, s * 2.18, d + .55, z, 2.4, .30, deck=d)
        cowl(L, s * 1.3, d, -.6, 1.0, .14); cowl(L, s * 1.3, d, -5.4 + .2, 1.0, .14); lifebuoy(L, s * 1.65, d + 1.2, 5.4, s)
        for z in (-19.0,): L.box('deckgear', 'mine_chute', 'metal', s * .62 - .22, d - .25, -20.4, s * .62 + .22, d - .02, -19.2) if False else None
    mines(S, -5.0, -1.4, 1.95); scuttles(S, -17.5, 16, 1.2, 1.0, .09, skip=[(-9.9, -7.5)])
    anchors(S, 17.4, 18.9); dress(S, (-18.4, 15.8), hatches=((0, 15.4),), mushrooms=((.7, -18.8), (-.7, -18.8))); lettering(S, 'МАРТИ', -17.6, .36); ensign(S); running_gear(S, 2, .45, .6)
    return finish(S, 'military', 1936, 900, .27, 620, 6, 14, 80000, 2.6)


def kommuna():
    """Salvage catamaran: two complete hulls joined by four lattice arches with lifting tackle."""
    h, off = 17.5, 2.35
    S = Ship('su_kommuna', h, 1.25, -1.6, 1.5, 'svetlana', dict(NAVY, hull_col='#5f6a6d', super_col='#c8bd9c', funnel_col='#c2a35a'), stern_cut=3, bow_cut=3, rail_h=0, deck_mat='wooddeck')
    L, d, w = S.L, 1.5, S.w
    hull = L.lofts.pop(0); cols, L.solids = L.solids, []
    for s in (-1, 1):
        L.lofts.append(dict(hull, n=f'hull_{"p" if s > 0 else "s"}', ox=s * off))
        for c in cols: L.solid(c[0] + s * off, c[1], c[2], c[3] + s * off, c[4], c[5])
    S.w = lambda z: off + w(z); S.side = lambda z, y: off + w(z); S.hw = off + 1.25; S.boarding = (-3.2, -1.8)
    zs = [-15.5, -12, -8, -3.2, -1.8, 3, 7, 11, 14.5]
    for a, b in zip(zs, zs[1:]):                             # outer and inner rails follow both hulls
        for s in (-1, 1):
            if a != -3.2: strut(L, 'hull', 'rail', 'metal', (s * (S.w(a) - .06), d + .8, a), (s * (S.w(b) - .06), d + .8, b), .03); strut(L, 'hull', 'rail', 'metal', (s * (S.w(a) - .06), d + .42, a), (s * (S.w(b) - .06), d + .42, b), .025); L.solid(s * (max(S.w(a), S.w(b)) - .1), d, a, s * max(S.w(a), S.w(b)), d + .8, b)
            L.box('hull', 'stanchion', 'metal', s * (S.w(a) - .09), d - .03, a - .03, s * (S.w(a) - .03), d + .83, a + .03)
    ix = off - 1.15
    platform(L, -off, off, d + .02, 8.9, 15.0, g='deckgear', rail=False); platform(L, -off, off, d + .02, -14.6, -9.9, g='deckgear', rail=False)
    for z in (8.95, -9.95):
        for x in (-ix, -ix / 3, ix / 3, ix): L.box('deckgear', 'stanchion', 'metal', x - .03, d - .02, z - .03, x + .03, d + .83, z + .03)
        L.box('deckgear', 'bridge_rail', 'metal', -ix, d + .76, z - .03, ix, d + .82, z + .03); L.box('deckgear', 'bridge_rail', 'metal', -ix, d + .4, z - .03, ix, d + .45, z + .03); L.solid(-ix, d, z - .04, ix, d + .8, z + .04)
    for zc in (7.6, 3.4, -4.6, -8.8):                        # arches: braced legs on both hulls, trussed crown, tackle
        for s in (-1, 1):
            for dz in (-.55, .55):
                strut(L, 'amid', 'arch_leg', 'super_dark', (s * (off + .55), d, zc + dz), (s * (off - .1), d + 5.2, zc + dz * .55), .10); strut(L, 'amid', 'arch_knee', 'super_dark', (s * (off - .1), d + 5.2, zc + dz * .55), (0, d + 6.5, zc + dz * .55), .09)
                strut(L, 'amid', 'arch_chord', 'super_dark', (s * (off + .1), d + 4.0, zc + dz * .65), (0, d + 5.3, zc + dz * .55), .07)
            for k in range(4): strut(L, 'amid', 'arch_brace', 'metal', (s * (off + .55 - .16 * k), d + 1.3 * k, zc - .55 + .06 * k), (s * (off + .55 - .16 * (k + 1)), d + 1.3 * (k + 1), zc + .55 - .06 * (k + 1)), .04, sides=6)
            for k in range(3): f0, f1 = k / 3, (k + 1) / 3; strut(L, 'amid', 'arch_web', 'metal', (s * (off - .1) * (1 - f0), d + 5.2 + 1.3 * f0, zc + .33), (s * (off + .1) * (1 - f1), d + 4.0 + 1.3 * f1, zc + .33), .04, sides=6)
            L.solid(s * (off + .45), d, zc - .6, s * (off + .68), d + 1.8, zc + .6)
        L.box('amid', 'crown_block', 'metal', -.30, d + 4.7, zc - .36, .30, d + 5.35, zc + .36); L.cyl('amid', 'sheave', 'brass', 0, d + 4.8, zc, .28, .30, axis='x', sides=12)
        for x in (-.12, .12): strut(L, 'amid', 'lift_wire', 'metal', (x, d + 4.8, zc), (x, d + 1.6, zc), .02, sides=5)
        L.box('amid', 'lift_hook', 'metal', -.16, d + 1.2, zc - .12, .16, d + 1.62, zc + .12)
    r = cabin(S, 'super', 'fore_house', 1.9, d + .02, 10.3, 14.0, 'quarters', door_aft=True, seats=2); L.station('info', (0, d + 1.2, 10.1)); add_ladder(L, 'super', 1.45, d + .02, r, 10.3)
    b = bridge_room(S, 'wheelhouse', 1.5, r, 11.4, 13.8, wings=2.6); add_ladder(L, 'bridge', 1.15, r, b, 11.4, width=.36); mast(L, 12.2, b, 6, .11, yards=((.6, 1.5), (.8, .9)), rake=0, wires=((-12.6, 10.5),))
    a = cabin(S, 'aft', 'workshop', 1.9, d + .02, -14.2, -11.0, 'engine', door_fwd=True); L.station('repair', (1.4, d + 1.0, -12.4)); mast(L, -12.8, a, 6.2, .10, yards=((.7, 1.2),), rake=0)
    for s in (-1, 1):
        funnel(L, 5.5, d, 4.2, .42, 0, .40, x=s * (off + .05), pipes=0, band='red'); boat(S, s * (off + .55), d + .5, .2, 2.4, .30, deck=d); locker(L, s * off, d, -6.7, .7, .7, 1.2); reel(L, s * off, d, 1.9 - 3.9, .6, .3) if False else None
        L.box('amid', 'air_receiver_bed', 'metal', s * off - .3, d, -.9 - .6, s * off + .3, d + .12, -.4 - .6) if False else None; cowl(L, s * off, d, 9.0 - .2, .9, .13); L.cyl('hull', 'towing_bitt', 'metal', s * off, d + .28, -16, .13, .6, axis='y', sides=10)
        for z in range(-12, 13, 2): L.cyl('hull', 'scuttle', 'brass', s * S.w(z), .9, z, .09, .07, axis='x', sides=10, cap='glasspane')
    L.station('cargo', (off, d + .8, -6.7)); L.station('fuel', (-off, d + .8, -6.7))
    y = d + .02
    L.cyl('deckgear', 'windlass', 'metal', 0, y + .28, 14.6 - .05, .24, 2.0, axis='x', sides=12); L.station('anchor', (0, y + .6, 14.55)); ax = -(S.w(14.4) + .05)
    L.pivots['anchor'] = [round(ax, 3), .95, 14.4]; L.box('anchor', 'anchor_shank', 'metal', ax - .06, .25, 14.34, ax + .06, 1.05, 14.46); L.box('anchor', 'anchor_flukes', 'metal', ax - .1, .15, 14.12, ax + .1, .36, 14.68)
    S.h = 17.5; L.cyl('deckgear', 'ensign_staff', 'wood', 0, y + 1.1, -14.4, .04, 2.2, axis='y', sides=8); L.box('deckgear', 'ensign', 'red_flag', -.018, y + 1.2, -15.9, .018, y + 2.1, -14.4)
    lettering(S, 'КОММУНА', -9.5, .32); running_gear(S, 2, off / S.hw, .42, rudders=2, rudder_x=off, keels=False)
    return finish(S, 'civilian', 1936, 780, .165, 520, 6, 11, 60000, 1.8, oil=False)


SOVIET_SMALL = {
    'su_uragan': uragan, 'su_g5': partial(torpedo_boat, 'g5', 5.2, 1.12, False), 'su_d3': partial(torpedo_boat, 'd3', 6.0, 1.38, True), 'su_mo4': mo4, 'su_fugas': fugas, 'su_pr122': pr122,
    'su_bka1124': partial(bka, 'bka1124', 6.8, 1.42, 2, 'БК-41'), 'su_bka1125': partial(bka, 'bka1125', 5.8, 1.3, 1, 'БК-73'), 'su_zheleznyakov': zheleznyakov, 'su_marti': marti, 'su_kommuna': kommuna}
