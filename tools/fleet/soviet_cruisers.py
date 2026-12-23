"""Soviet cruisers. Gameplay dimensions in blocks."""
from functools import partial
from fleet.soviet_kit import *

GREY = dict(hull_col='#87908f', super_col='#a2a9a8', deck_col='#a28a5e', steel_col='#5a5f60', funnel_col='#979e9d', boot_col='#7c2c24')


def kirov(name, year, text, late=False, pacific=False, camo=None):
    """Project 26 (tetrapod foremast, Kirov / Voroshilov) and 26bis (compact tower)."""
    h = 28
    S = Ship('su_' + name, h, 2.95, -2.2, 1.55, 'cruiser', dict(GREY, camo=camo), fd=2.95, fb=5.4, deck_mat='wooddeck', stern_cut=5, bow_cut=5.2,
             flare_from=h * .5, flare=1.12, sheer=.35, boarding=(-13.0, -10.6))
    L, d, f = S.L, 1.55, 2.95
    W = 'super_camo' if camo else 'super'
    below(S, 'engine', 2.1, -6.0, -1.0, 'engine', hatch_x=1.15, hatch_z=-5.5, stations=[('repair', 1.0, -4.2)])
    below(S, 'berths', 2.0, 6.4, 11.6, 'mess', hatch_z=6.9, floor_y=.45)
    z1, z2 = 19.6, 15.2
    mount(L, 'mk5', (0, S.dk(z1), z1), BOW, 3, 3.6, .58)
    y2 = S.dk(z2) + 1.4
    barbette(L, z2, S.dk(z2) - .05, y2, 1.15, W); mount(L, 'mk5', (0, y2, z2), BOW, 3, 3.6, .58)
    mount(L, 'mk5', (0, d, -17.6), STERN, 3, 3.6, .58)
    r = cabin(S, 'super', 'fore_house', 1.85, f, 7.6, 12.6, 'quarters', wall=W, door_aft=True, seats=2)
    L.station('info', (0, f + 1.2, 7.4)); add_ladder(L, 'super', 1.4, f, r, 7.6)
    b = bridge_room(S, 'running_bridge', 1.6, r, 8.9, 12.2, wings=2.9, wall=W)
    add_ladder(L, 'bridge', 1.2, r, b, 8.9)
    rails(L, b, -1.6, 1.6, 8.9, 12.2, gaps=('aft',))
    if not late:                                             # four-legged mast with the director on top
        for sx in (-1, 1):
            for sz in (-1, 1): strut(L, 'masts', 'tetrapod', 'super_dark', (sx * 1.25, b, 10.55 + sz * 1.2), (sx * .42, b + 5.0, 10.4 + sz * .42), .13, .10)
        for yy, w in ((1.7, 1.15), (3.4, .95)):
            L.box('masts', 'mast_platform', 'grating', -w, b + yy, 10.45 - w, w, b + yy + .10, 10.45 + w); rails(L, b + yy + .1, -w, w, 10.45 - w, 10.45 + w, g='masts', solid=False, h=.55)
        L.box('masts', 'control_top', W, -.85, b + 4.9, 9.5, .85, b + 5.5, 11.3)
        rangefinder(L, 0, b + 5.5, 10.4, 3.3, .62); mast(L, 9.4, b + 5.4, 3.4, .08, yards=((.5, 1.5), (.75, .9)), wires=((-9.5, 9.4),))
    else:                                                    # solid tower
        y = b
        for hh, rr in ((1.7, 1.15), (1.5, 1.0), (1.2, .85)):
            L.cyl('super', 'tower', W, 0, y + hh / 2, 10.8, rr, hh, axis='y', sides=16, r2=rr * .93)
            L.cyl('super', 'tower_deck', 'steeldeck', 0, y + hh - .04, 10.8, rr * 1.22, .11, axis='y', sides=18)
            L.cyl('super', 'tower_slit', 'window', 0, y + hh * .66, 10.8, rr * .985, .22, axis='y', sides=16)
            y += hh
        rangefinder(L, 0, y, 10.8, 3.3, .60); mast(L, 9.3, b, 8.0, .11, yards=((.62, 1.9), (.8, 1.2)), rake=4, wires=((-9.5, 9.4),))
    funnel(L, 4.0, d, 6.4, 1.02, 9, .95, cap='hood', pipes=4)
    funnel(L, -7.6, d, 5.9, 1.02, 9, .95, cap='hood', pipes=4)
    a = cabin(S, 'aft', 'aft_house', 1.7, d, -14.0, -9.4, 'cargo', wall=W, door_aft=True, door_fwd=True)
    L.station('cargo', (1.0, d + .9, -11.3)); L.station('fuel', (-1.0, d + .9, -11.3))
    add_ladder(L, 'aft', -1.3, d, a, -14.0); rails(L, a, -1.7, 1.7, -14.0, -9.4, g='aft', gaps=('aft',))
    rangefinder(L, 0, a, -12.3, 2.5, .48, solid=True)
    mast(L, -10.3, a, 8.6, .15, 'tripod' if late else 'pole', yards=((.6, 1.9), (.8, 1.2)), rake=1, spread=.8, wires=((-h + .5, d + 2),))
    zc = 1.0
    catapult(L, d, zc - .1, 4.6 if not late else 4.2, plane=name in ('kirov', 'voroshilov', 'maxim_gorky'))
    for s in (-1, 1):
        arc = (15, 165) if s > 0 else (-165, -15)
        for z in ((-6.9, -9.6, -12.4) if not pacific else (-7.0, -9.4)):
            mount(L, 'open' if not pacific else 'shield', (s * 2.25, d, z), arc, 1, 1.9, elev=(-5, 80), mat='turret')
        mount(L, 'aa', (s * 1.35, r, 8.4) if False else (s * 2.2, f, 13.1), (0, 150) if s > 0 else (-150, 0), 1 if not late else 2, 1.1, .16)
        mount(L, 'aa', (s * 1.2, a, -10.2 if not late else -13.0), (10, 170) if s > 0 else (-170, -10), 1, 1.1)
        torpedo_tubes(L, d, -1.8, 3, 3.0, x=s * 2.0)
        boat(S, s * 2.25, d + .6, 3.8, 2.6, .36, deck=d); derrick(L, s * 1.35, d, 2.1, 3.8, 2.8, s * 35, r=.13)
        cowl(L, s * 1.3, d, 5.0, .9, .13) if False else raft(L, s * 2.25, f, 9.8, .6, 1.2)
        lifebuoy(L, s * 1.85, f + 1.2, 11.6, s); searchlight(L, s * 1.35, a, -11.6)
    scuttles(S, -24, 4.4, 1.35, .82, skip=[(-13.3, -10.3)]); scuttles(S, 6.2, 24, 1.35, 2.1, .09); scuttles(S, 6.2, 22, 1.35, .95, .09)
    charges(S, -26.6, .75); mines(S, -25.0, -21.6, 1.5) if name == 'voroshilov' else reel(L, 1.2, d, -23.4)
    anchors(S, 23.6, 25.6); dress(S, (-25.6, -21.4, 22.4), vents=((1.1, 22.2), (-1.1, 22.2)), hatches=((0, -21.2), (0, 22.6)), mushrooms=((.8, -19.9 - .6), (-.8, -20.5)))
    lettering(S, text, -24.8, .34); ensign(S); running_gear(S, 2, .46, .62)
    return finish(S, 'military', year, 1420 + 60 * late, .365, 1120 + 60 * late + 30 * pacific, 5, 14, 110000, 3.6)


def svetlana(name, year, text, kavkaz=False, camo=None):
    """The former Svetlana class: tall raked masts and three (Kavkaz: two) upright funnels."""
    h = {'krasny_kavkaz': 25, 'krasny_krym': 23.5, 'chervona_ukraina': 24.5}[name]
    S = Ship('su_' + name, h, 2.75, -2.05, 1.5, 'svetlana', dict(GREY, hull_col='#7f898b', camo=camo), fd=2.65, fb=h * .36, deck_mat='wooddeck',
             stern_cut=4.4, bow_cut=4.0, boarding=(-10.6, -8.6), **(dict(flare_from=h * .55, flare=1.15) if kavkaz else {}))
    L, d, f, fb = S.L, 1.5, 2.65, h * .36
    W = 'super_camo' if camo else 'super'
    below(S, 'engine', 2.0, -6.0, -1.4, 'engine', hatch_x=1.05, hatch_z=-5.5, stations=[('repair', .95, -4.2)])
    r = cabin(S, 'super', 'fore_house', 1.7, f, fb + .7, fb + 5.0, 'quarters', wall=W, door_aft=True, seats=2)
    L.station('info', (0, f + 1.2, fb + .5)); add_ladder(L, 'super', 1.25, f, r, fb + .7)
    b = bridge_room(S, 'navigation', 1.45, r, fb + 2.0, fb + 4.7, wings=2.6, wall=W)
    add_ladder(L, 'bridge', 1.1, r, b, fb + 2.0); rails(L, b, -1.45, 1.45, fb + 2.0, fb + 4.7, gaps=('aft',))
    rangefinder(L, 0, b, fb + 3.9, 2.5, .46)
    mast(L, fb + 1.3, r, 12.5 if not kavkaz else 11, .19, 'pole' if not kavkaz else 'tripod', yards=((.55, 2.3), (.76, 1.5)), rake=5, spread=.9, top=(.42, .72), wires=((-h * .36, 11.0),))
    arcs = lambda s: (15, 165) if s > 0 else (-165, -15)
    if kavkaz:
        z1, z2 = h * .78, h * .78 - 4.1
        mount(L, 'mk5', (0, f, z1), BOW, 1, 3.5)
        barbette(L, z2, f, f + 1.4, .95, W); mount(L, 'mk5', (0, f + 1.4, z2), BOW, 1, 3.5)
        barbette(L, -14.6, d, d + 1.4, .95, W); mount(L, 'mk5', (0, d + 1.4, -14.6), STERN, 1, 3.5)
        mount(L, 'mk5', (0, d, -18.8), STERN, 1, 3.5)
        funnel(L, 6.4, d, 6.2, 1.05, 3, .98, cap='flat', pipes=4); funnel(L, -.4, d, 6.2, 1.05, 3, .98, cap='flat', pipes=4)
        for s in (-1, 1):
            for z in (-7.2, 1.7): mount(L, 'shield', (s * 1.95, d, z), arcs(s), 2, 1.8, .40, elev=(-5, 80))
        catapult(L, d, -7.4, 4.0)
    else:
        mount(L, 'shield', (0, f, h * .70), BOW, 1, 2.3)
        mount(L, 'shield', (0, d, -h * .79), STERN, 1, 2.3)
        for z in (7.0, 3.2, -.4): funnel(L, z - (0 if name[0] == 'k' else .2), d, 5.9, .84, 0, .82, cap='flat', pipes=2)
        for s in (-1, 1):
            zs = (fb + 5.9, 1.4, -2.2) if name == 'krasny_krym' else (fb + 5.9, 1.3, -2.0, -6.6)
            for z in zs: mount(L, 'shield', (s * (S.w(z) - .85), S.dk(z), z), arcs(s) if z < fb else ((5, 150) if s > 0 else (-150, -5)), 1, 2.1)
        if name == 'krasny_krym':
            for s in (-1, 1): mount(L, 'shield', (s * 1.85, d, -6.8), arcs(s), 2, 1.7, .40, elev=(-5, 80))
        else: seaplane(L, 0, d, -4.0, 2.7) if False else None
    za0, za1 = -h * .36 - 4.0, -h * .36
    if kavkaz: za0, za1 = -13.2, -9.7
    a = cabin(S, 'aft', 'aft_house', 1.6, d, za0, za1, 'cargo', wall=W, door_aft=True, door_fwd=True)
    L.station('cargo', (.9, d + .9, za1 - 1.2)); L.station('fuel', (-.9, d + .9, za1 - 1.2))
    add_ladder(L, 'aft', -1.2, d, a, za0); rails(L, a, -1.6, 1.6, za0, za1, g='aft', gaps=('aft',))
    if kavkaz: pass
    rangefinder(L, 0, a, za0 + 1.6, 2.0, .42, solid=True)
    mast(L, za1 - .7, a, 10.4, .16, yards=((.6, 1.9), (.8, 1.2)), rake=5, wires=((-h + .5, d + 2),))
    for s in (-1, 1):
        mount(L, 'aa', (s * 1.1, a, za1 - 1.6), arcs(s), 1, 1.05)
        torpedo_tubes(L, d, -4.4 if kavkaz else -4.6, 3, 2.7, x=s * 1.95)
        for z in ((4.0,) if kavkaz else (5.4,)): boat(S, s * 1.95, d + .6, z, 2.6, .36, deck=d)
        derrick(L, s * 1.35, d, -2.4 if kavkaz else 1.35 + 0 * s, 3.6, 2.6, s * 150, r=.12) if kavkaz else None
        searchlight(L, s * 1.2, r, fb + 1.5); cowl(L, s * 1.35, d, 8.3 if not kavkaz else 8.0, 1.0, .14)
        raft(L, s * 2.15, f, fb + 2.4, .5, 1.2); lifebuoy(L, s * 1.7, f + 1.2, fb + 3.6, s)
    scuttles(S, -h * .86, fb - .4, 1.3, .78, skip=[(-11, -8.2)]); scuttles(S, fb + .6, h * .84, 1.3, 1.8, .09)
    mines(S, -h * .93, -h * .84, .9)
    anchors(S, h * .85, h * .92); dress(S, (-h * .66, h * .80), vents=((1.0, h * .60), (-1.0, h * .60)) if not kavkaz else (), hatches=((0, h * .79) if not kavkaz else (0, h * .895 - .3),), mushrooms=((.8, -h * .70), (-.8, -h * .70)) if not kavkaz else ())
    lettering(S, text, -h * .88, .32, y=.62); ensign(S); running_gear(S, 2, .46, .58)
    return finish(S, 'military', year, 1200, .325, 960 + 70 * kavkaz, 5, 15, 98000, 3.4, oil=True)


def makarov():
    """Ex-Nuernberg in Soviet service after 1946: single trunked funnel, triple turrets offset aft, no aircraft."""
    h = 25
    S = Ship('su_admiral_makarov', h, 3.0, -2.15, 1.55, 'cruiser', dict(GREY, hull_col='#8d9698', super_col='#abb2b1'), fd=2.9, fb=h * .30, deck_mat='wooddeck',
             stern_cut=4.4, bow_cut=4.6, flare_from=h * .55, flare=1.10, boarding=(-11.4, -9.2))
    L, d, f = S.L, 1.55, 2.9
    below(S, 'engine', 2.1, -4.8, .2, 'engine', hatch_x=1.2, hatch_z=-4.3, stations=[('repair', 1.0, -3.0)])
    mount(L, 'mk5', (0, f, 17.2), BOW, 3, 3.3, .56)
    mount(L, 'mk5', (0, d, -18.6), STERN, 3, 3.3, .56)
    a = cabin(S, 'aft', 'aft_house', 1.75, d, -16.0, -6.6, 'cargo', door_aft=True, door_fwd=True)
    L.station('cargo', (1.0, d + .9, -8.6)); L.station('fuel', (-1.0, d + .9, -8.6))
    add_ladder(L, 'aft', 1.3, d, a, -6.6, face='fwd')
    mount(L, 'mk5', (0, a, -13.6), STERN, 3, 3.3, .56)
    r = cabin(S, 'super', 'fore_house', 1.9, f, 8.4, 13.4, 'quarters', door_aft=True, seats=2)
    L.station('info', (0, f + 1.2, 8.2)); add_ladder(L, 'super', 1.4, f, r, 8.4)
    b = bridge_room(S, 'admiral', 1.65, r, 9.7, 13.0, wings=2.8); add_ladder(L, 'bridge', 1.25, r, b, 9.7)
    y = b
    for hh, rr in ((1.8, 1.2), (1.6, .95)):
        L.box('super', 'tower_block', 'super', -rr, y, 11.0 - rr, rr, y + hh, 11.0 + rr); L.box('super', 'tower_walk', 'steeldeck', -rr - .3, y + hh - .1, 10.7 - rr, rr + .3, y + hh, 11.3 + rr)
        L.box('super', 'tower_window', 'window', -rr * .8, y + hh * .5, 11.0 + rr, rr * .8, y + hh * .78, 11.03 + rr); y += hh
    rangefinder(L, 0, y, 11.0, 3.1, .55); mast(L, 9.6, b, 9.2, .13, yards=((.62, 2.0), (.8, 1.2)), rake=1, wires=((-8, 10),))
    L.box('masts', 'radar_frame', 'grating', -.75, y + 1.3, 10.9, .75, y + 2.1, 11.0)
    funnel(L, 3.6, d, 6.8, 1.35, 5, 1.2, cap='hood', pipes=4)
    L.cyl('amid', 'funnel_platform', 'steeldeck', 0, d + 3.4, 3.3, 1.75, .12, axis='y', sides=18)
    mast(L, -8.0, a, 9.0, .15, 'tripod', yards=((.6, 1.8), (.8, 1.1)), rake=0, spread=.8, wires=((-h + .5, d + 2),))
    rangefinder(L, 0, a, -9.9, 2.6, .5, solid=True)
    for s in (-1, 1):
        arc = (15, 165) if s > 0 else (-165, -15)
        mount(L, 'shield', (s * 2.1, d, 5.8), arc, 2, 1.8, .40, elev=(-5, 80)); mount(L, 'shield', (s * 2.1, d, 1.0), arc, 2, 1.8, .40, elev=(-5, 80))
        mount(L, 'aa', (s * 1.3, a, -7.3), arc, 2, 1.1, .16); mount(L, 'aa', (s * 1.9, f, 14.3), (0, 150) if s > 0 else (-150, 0), 2, 1.1, .16)
        torpedo_tubes(L, d, -2.0 - 1.2, 3, 2.7, x=s * 2.15); boat(S, s * 2.25, d + .6, -6.0 + .1, 2.4, .34, deck=d)
        derrick(L, s * 1.5, d, -.6, 4.2, 3.0, s * 40, r=.14); cowl(L, s * 1.5, d, 6.9, 1.0, .14); raft(L, s * 2.2, f, 10.6, .5, 1.2); lifebuoy(L, s * 1.9, f + 1.2, 12, s)
    scuttles(S, -21, 7, 1.35, .82, skip=[(-11.8, -8.8)]); scuttles(S, 8, 21, 1.35, 2.0, .09)
    anchors(S, 21.0, 22.9); dress(S, (-22.6, 20.0), vents=((1.0, 20.0), (-1.0, 20.0)), hatches=((0, -21.8),), reels=((0, -23.2),), mushrooms=((.9, -21), (-.9, -21)))
    lettering(S, 'АДМИРАЛ МАКАРОВ', -21.6, .30); ensign(S); running_gear(S, 3, .48, .6)
    return finish(S, 'military', 1946, 1300, .345, 1020, 5, 14, 104000, 3.5)


CAMO = ('#8f9a9b', '#56666c', '#bcc4c0')
SOVIET_CRUISERS = {'su_' + a[0]: partial(kirov, *a) for a in [
    ('kirov', 1938, 'КИРОВ'), ('voroshilov', 1940, 'ВОРОШИЛОВ', False, False, CAMO), ('maxim_gorky', 1940, 'МАКСИМ ГОРЬКИЙ', True),
    ('molotov', 1941, 'МОЛОТОВ', True, False, ('#76858c', '#48565e', '#a7b1b1')), ('kalinin', 1942, 'КАЛИНИН', True, True), ('kaganovich', 1944, 'КАГАНОВИЧ', True, True, ('#7e8b8f', '#5c6b70', '#a9b2ae'))]}
SOVIET_CRUISERS |= {'su_' + a[0]: partial(svetlana, *a) for a in [
    ('krasny_kavkaz', 1936, 'КРАСНЫЙ КАВКАЗ', True), ('krasny_krym', 1936, 'КРАСНЫЙ КРЫМ', False, ('#7b888d', '#4c5a61', '#a9b3b1')), ('chervona_ukraina', 1936, 'ЧЕРВОНА УКРАИНА')]}
SOVIET_CRUISERS['su_admiral_makarov'] = makarov
