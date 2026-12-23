"""Soviet battleships and the two unfinished capital ship projects. Gameplay dimensions in blocks."""
from functools import partial
from fleet.soviet_kit import *

GREY = dict(hull_col='#7d868a', super_col='#99a1a3', deck_col='#a08659', steel_col='#565c5f', funnel_col='#8f979a', boot_col='#7b2b23')


def tower_mast(L, z, y, tiers, r0=1.5, legs=True, x=0.):
    """Heavy built-up foremast of the modernised Sevastopol type: stacked galleries round a thick trunk."""
    for i, (h, r) in enumerate(tiers):
        L.cyl('super', 'tower_trunk', 'super', x, y + h / 2, z, r * .72, h, axis='y', sides=16)
        L.cyl('super', 'tower_gallery', 'steeldeck', x, y + h - .06, z, r, .13, axis='y', sides=20)
        L.cyl('super', 'tower_bulwark', 'super', x, y + h + .20, z, r, .44, axis='y', sides=20, cap='steeldeck')
        L.cyl('super', 'tower_glazing', 'window', x, y + h * .62, z, r * .745, .30, axis='y', sides=16)
        y += h
    return y


def gangut(name, year, text, funnel_kind, camo=None, bulge=0., plane=False, hull='#7d868a'):
    pal = dict(GREY, hull_col=hull, camo=camo)
    S = Ship('su_' + name, 36, 5.2 + bulge, -3.1, 2.3, 'gangut', pal, deck_mat='wooddeck', stern_cut=6.5, bow_cut=5.5, boarding=(-16.2, -13.4))
    L, d = S.L, 2.3
    wall = 'super_camo' if camo else 'super'
    below(S, 'engine', 3.0, -5.4, .2, 'engine', depth=2.3, hatch_x=1.9, hatch_z=-5.0, stations=[('repair', 1.2, -3.6)])
    below(S, 'berths', 2.8, 12.9, 18.9, 'mess', depth=2.3, hatch_z=13.4)
    # four low triple gunhouses on the centreline
    mount(L, 'mk3', (0, d, 24.2), BOW, 3, 4.7, .95)
    mount(L, 'mk3', (0, d, 4.7), (-160, 160), 3, 4.5, .95, blind=28)
    mount(L, 'mk3', (0, d, -8.6), (20, 340), 3, 4.5, .95, blind=28)
    mount(L, 'mk3', (0, d, -24.6), STERN, 3, 4.7, .95)
    for z in (-19.6, -16.9, -10.8, 9.8, 17.4, 20.2): casemate(S, z)
    # fore superstructure, conning tower and tower mast
    r = cabin(S, 'super', 'fore_house', 2.5, d, 13.9, 20.4, 'quarters', wall=wall, door_aft=True, door_fwd=True, seats=2)
    L.station('info', (0, d + 1.2, 13.7))
    add_ladder(L, 'super', 2.0, d, r, 13.9)
    L.cyl('super', 'conning_tower', 'turret', 0, r + .8, 19.3, .95, 1.6, axis='y', sides=18, cap='turret_top')
    L.box('super', 'conning_slit', 'rubber', -.60, r + 1.05, 20.10, .60, r + 1.16, 20.22)
    L.solid(-.7, r, 18.6, .7, r + 1.6, 20)
    b = bridge_room(S, 'navigation', 1.95, r, 15.3, 18.2, wings=3.6, wall=wall)
    add_ladder(L, 'bridge', 1.5, r, b, 15.3)
    rails(L, b, -1.95, 1.95, 15.3, 18.2, gaps=('aft',))
    tiers = {'marat': [(1.5, 1.5), (1.5, 1.35), (1.4, 1.2)], 'oktyabrskaya_revolyutsiya': [(1.5, 1.7), (1.4, 1.6), (1.4, 1.45), (1.2, 1.1)],
             'parizhskaya_kommuna': [(1.6, 1.8), (1.5, 1.7), (1.5, 1.35), (1.1, 1.2)]}[name]
    top = tower_mast(L, 16.9, b, tiers)
    rangefinder(L, 0, top + .4, 16.9, 3.4, .62)
    mast(L, 16.2, top - .6, 5.2, .10, yards=((.55, 2.2), (.8, 1.3)), rake=5, wires=((-13.6, 12.2),))
    for s in (-1, 1):
        searchlight(L, s * 1.35, r + 0, 14.6)
        mount(L, 'aa', (s * 2.0, r, 19.6), (5, 160) if s > 0 else (-160, -5), 1, 1.15)
    # funnels: the kinked fore trunk kept smoke off the masthead position
    fr = d
    if funnel_kind == 'bent': funnel(L, 12.0, fr, 7.4, 1.12, 0, 1.0, cap='flat', bend=(.52, 27), band=None, pipes=4)
    elif funnel_kind == 'swept': funnel(L, 12.0, fr, 7.6, 1.15, 4, 1.05, cap='hood', bend=(.60, 33), pipes=4)
    else: funnel(L, 12.0, fr, 8.0, 1.18, 6, 1.08, cap='hood', bend=(.45, 21), pipes=4)
    funnel(L, -2.3, fr, 6.2, 1.18, 0, 1.12, cap='flat', pipes=4)
    # after superstructure
    a = cabin(S, 'aft', 'aft_house', 2.35, d, -19.6, -14.0, 'cargo', wall=wall, door_aft=True, door_fwd=True)
    L.station('cargo', (1.6, d + .9, -16.4)); L.station('fuel', (-1.6, d + .9, -16.4))
    add_ladder(L, 'aft', -1.9, d, a, -19.6)
    L.cyl('aft', 'aft_conning', 'turret', 0, a + .7, -18.0, .80, 1.4, axis='y', sides=16, cap='turret_top')
    L.solid(-.6, a, -18.6, .6, a + 1.4, -17.4)
    mast(L, -15.0, a, 11.0, .17, 'tripod' if name != 'marat' else 'pole', yards=((.62, 2.3), (.82, 1.5)), rake=0, spread=1.1, top=(.42, .85), wires=((-35.3, d + 2.2),))
    rangefinder(L, 0, a + 1.4, -18.0, 2.6, .46)
    rails(L, a, -2.35, 2.35, -19.6, -14.0, g='aft', gaps=('aft',))
    for s in (-1, 1):
        mount(L, 'open', (s * 1.7, a, -16.6), (20, 160) if s > 0 else (-160, -20), 1, 1.7, elev=(-5, 75))
        for z in (-.6, 1.4) if not plane else (.6,): boat(S, s * 3.6, d + .62, z, 3.4 if z < 1 else 2.6, deck=d)
        for z in (9.0, -12.2): raft(L, s * 3.7, d, z)
        derrick(L, s * 2.75, d, -4.9, 4.6, 3.2, s * 40, r=.15)
        cowl(L, s * 2.0, d, -.3); cowl(L, s * 2.0, d, 9.8, 1.2, .16)
        lifebuoy(L, s * 2.5, d + 1.2, 18, s)
        L.box('hull', 'torpedo_net_shelf', 'super_dark', s * S.side(0, .5), .42, -11, s * (S.side(0, .5) + .10), .52, 11)
    if plane:
        catapult(L, d, -12.0, 4.6, plane=False)
        seaplane(L, 0, d + .66, -12.0, 3.4)
    scuttles(S, -28, 29, 1.45, 1.1, skip=[(-20.6, -9.8), (8.8, 10.8), (16.4, 21.2)] + [(-16.4, -13.2)])
    anchors(S, 30.2, 32.4)
    dress(S, (-32, -28, 27.6), vents=((1.6, 27), (-1.6, 27)), hatches=((0, -29.4), (0, 28.4)), reels=((1.2, -31.4), (-1.6, 21.4)), mushrooms=((.9, -28), (-.9, -28)))
    lettering(S, text, -31.6, .46)
    for s in (-1, 1): L.box('hull', 'bow_star', 'red', s * (S.side(33.6, 1.4) - .02), 1.2, 33.4, s * (S.side(33.4, 1.4) + .06), 1.65, 33.85)
    ensign(S)
    running_gear(S, 3, .46, .82, rudders=2)
    return finish(S, 'military', year, 3300 + 200 * bool(bulge), .255 if bulge else .27, 2450 + 180 * bool(bulge), 6, 17, 190000, 5.2)


def arkhangelsk():
    S = Ship('su_arkhangelsk', 37, 5.75, -3.3, 2.0, 'dreadnought', dict(GREY, camo=('#8b979b', '#4f6068', '#b7bfbd')), fd=3.4, fb=6.0,
             deck_mat='wooddeck', stern_cut=5.5, bow_cut=5, boarding=(-15.5, -12.8))
    L, d, f = S.L, 2.0, 3.4
    below(S, 'engine', 3.1, -6.2, -.4, 'engine', depth=2.3, hatch_x=1.9, hatch_z=-5.8, stations=[('repair', 1.2, -4.4)])
    below(S, 'berths', 3.0, 9.6, 16.0, 'mess', depth=2.3, hatch_z=10.0, floor_y=.6)
    mount(L, 'mk4', (0, f, 26.4), BOW, 2, 5.4, 1.1)
    barbette(L, 20.8, f, f + 1.75, 1.75); mount(L, 'mk4', (0, f + 1.75, 20.8), BOW, 2, 5.4, 1.1)
    barbette(L, -20.4, d, d + 1.75, 1.75); mount(L, 'mk4', (0, d + 1.75, -20.4), STERN, 2, 5.4, 1.1)
    mount(L, 'mk4', (0, d, -26.2), STERN, 2, 5.4, 1.1)
    r = cabin(S, 'super', 'fore_house', 2.6, f, 11.2, 18.4, 'quarters', wall='super_camo', door_aft=True, seats=2)
    L.station('info', (0, f + 1.2, 11.0))
    add_ladder(L, 'super', 2.1, f, r, 11.2)
    r2 = cabin(S, 'super', 'upper_house', 2.2, r, 12.6, 17.8, 'saloon' if False else None, wall='super_camo', door_aft=True)
    add_ladder(L, 'super', 1.8, r, r2, 12.6)
    b = bridge_room(S, 'compass', 1.8, r2, 14.0, 17.4, wings=3.3, wall='super_camo')
    add_ladder(L, 'bridge', 1.4, r2, b, 14.0); rails(L, b, -1.8, 1.8, 14.0, 17.4, gaps=('aft',))
    rangefinder(L, 0, b, 16.2, 3.2, .60)
    mast(L, 13.0, r2, 11.5, .24, 'tripod', yards=((.66, 2.6), (.84, 1.6)), spread=1.2, top=(.55, 1.15), wires=((-12.6, 12.5),))
    funnel(L, 7.8, f, 7.4, 1.55, 0, 1.45, cap='hood', pipes=4)
    a = cabin(S, 'aft', 'aft_house', 2.5, d, -16.4, -9.6, 'cargo', wall='super_camo', door_aft=True, door_fwd=True)
    L.station('cargo', (1.7, d + .9, -12.6)); L.station('fuel', (-1.7, d + .9, -12.6))
    add_ladder(L, 'aft', -2.0, d, a, -16.4); rails(L, a, -2.5, 2.5, -16.4, -9.6, g='aft', gaps=('aft',))
    L.box('aft', 'aft_control', 'super_camo', -1.2, a, -15.0, 1.2, a + 1.9, -13.2, solid=True)
    rangefinder(L, 0, a + 1.9, -14.1, 2.8, .5)
    mast(L, -11.6, a, 12, .20, 'tripod', yards=((.6, 2.2), (.8, 1.4)), rake=0, spread=1.1, top=(.45, .8), wires=((-36, d + 2),))
    for z in (-7.6, -3.9, 1.6, 5.0): casemate(S, z, 1.8)
    for s in (-1, 1):
        mount(L, 'shield', (s * 3.9, d, -8.4), (20, 160) if s > 0 else (-160, -20), 2, 1.9, .46, elev=(-5, 75))
        mount(L, 'shield', (s * 3.9, f, 9.0), (20, 160) if s > 0 else (-160, -20), 2, 1.9, .46, elev=(-5, 75))
        mount(L, 'aa', (s * 1.9, r, 18.0), (0, 160) if s > 0 else (-160, 0), 4, 1.1, .16)
        mount(L, 'aa', (s * 1.9, a, -10.4), (10, 170) if s > 0 else (-170, -10), 4, 1.1, .16)
        boat(S, s * 3.7, d + .62, .2, 3.4, deck=d); boat(S, s * 2.0, d + .62, 3.4, 3.0, deck=d)
        derrick(L, s * 1.3, d, -1.2, 5.6, 4.2, s * 28, r=.17)
        cowl(L, s * 2.6, f, 7.2, 1.1, .17); raft(L, s * 3.4, f, 12.4); raft(L, s * 3.4, d, -16.9)
        L.cyl('hull', 'bulge', 'boot', s * 5.35, -1.35, 0, .85, 46, axis='z', sides=14, r2=.85)
        for z, r3 in ((-24.4, .28), (24.4, .28)): L.cyl('hull', 'bulge_end', 'boot', s * 5.35, -1.35, z, .85 if z < 0 else .85 * .4, 2.85, axis='z', sides=14, r2=.85 if z > 0 else .85 * .4)
    scuttles(S, -29, -8.4, 1.5, 1.05, skip=[(-15.8, -12.6)]); scuttles(S, 8, 30, 1.5, 2.3)
    anchors(S, 31.0, 33.0); dress(S, (-33, -29.5, 29.4), vents=((1.6, 29), (-1.6, 29)), hatches=((0, -31.4), (0, 29.6)), reels=((1.3, -32.6),), mushrooms=((1, -30.2), (-1, -30.2)))
    lettering(S, 'АРХАНГЕЛЬСК', -32.2, .44); ensign(S)
    running_gear(S, 2, .42, .95, rudders=1)
    return finish(S, 'military', 1944, 3900, .245, 2700, 6, 18, 210000, 5.6)


def unfinished(id, year, half, hw, twin_funnels, text):
    """Project 23 and Project 69 as designed: alternate-history hulls that were never completed."""
    big = half > 43
    S = Ship('su_' + id, half, hw, -3.5 if big else -3.2, 2.6, 'soyuz', dict(GREY, hull_col='#86909a', super_col='#a3acb2'), fb=half * .30, sheer=.8,
             deck_mat='wooddeck', stern_cut=7, bow_cut=7, flare_from=half * .42, flare=1.12, boarding=(-19.5, -16.6))
    L, d, w = S.L, 2.6, hw
    k = half / 45
    below(S, 'engine', 3.4, -4.6, 2.2, 'engine', depth=2.5, hatch_x=2.4, hatch_z=-4.2, stations=[('repair', 1.2, -2.6)])
    below(S, 'berths', 3.2, 10.6 * k - 1.6, 16.0, 'mess', depth=2.5, hatch_z=10.6 * k - 1.2)
    n = 6.2 if big else 5.2
    sp = 1.25 if big else .98
    st = 'mk6'
    z1, z2, za = half * .655, half * .655 - n - 1.7, -half * .52
    mount(L, st, (0, S.dk(z1), z1), BOW, 3, n, sp)
    y2 = S.dk(z2) + 1.95
    barbette(L, z2, S.dk(z2) - .1, y2, 2.0 if big else 1.7); mount(L, st, (0, y2, z2), BOW, 3, n, sp)
    mount(L, st, (0, d, za), STERN, 3, n, sp)
    x = w * .47
    f0, f1 = 10.6 * k, z2 - 3.4
    r = cabin(S, 'super', 'citadel_fwd', x, d, f0, f1, 'quarters', door_aft=True, seats=2)
    L.station('info', (0, d + 1.2, f0 - .2)); add_ladder(L, 'super', x - .5, d, r, f0)
    r2 = cabin(S, 'super', 'citadel_upper', x - .5, r, f0 + 1.4, f1 - .4, None, door_aft=True); add_ladder(L, 'super', x - 1.0, r, r2, f0 + 1.4)
    b = bridge_room(S, 'admiral_bridge', 2.2, r2, f0 + 2.8, f1 - .8, wings=x + .3)
    add_ladder(L, 'bridge', 1.8, r2, b, f0 + 2.8)
    zt = (f0 + 2.8 + f1 - .8) / 2 + .3
    top = tower_mast(L, zt, b, [(1.9, 1.75), (1.8, 1.6), (1.6, 1.35)] if big else [(1.8, 1.55), (1.6, 1.3)])
    rangefinder(L, 0, top + .4, zt, 4.6 if big else 3.8, .72)
    mast(L, zt - 1.5, b, 10.5 if big else 9, .15, yards=((.7, 2.6), (.86, 1.6)), rake=3, wires=((-15, 11.5),))
    aft = cabin(S, 'aft', 'citadel_aft', x, d, za + n * .62 + 3.4, -7.0, 'cargo', door_aft=True, door_fwd=True)
    zaft = za + n * .62 + 3.4
    L.station('cargo', (x - .8, d + .9, -8.6)); L.station('fuel', (-x + .8, d + .9, -8.6))
    add_ladder(L, 'aft', -x + .5, d, aft, zaft); rails(L, aft, -x, x, zaft, -7.0, g='aft', gaps=('aft',))
    L.cyl('aft', 'aft_tower', 'super', 0, aft + 1.2, zaft + 2.4, 1.05, 2.4, axis='y', sides=16); L.solid(-.8, aft, zaft + 1.6, .8, aft + 2.4, zaft + 3.2)
    rangefinder(L, 0, aft + 2.4, zaft + 2.4, 3.6, .60)
    mast(L, -8.2, aft, 11.5, .19, 'tripod', yards=((.62, 2.4), (.82, 1.5)), rake=0, spread=1.1, wires=((-half + 1, d + 2.2),))
    for zf in ((7.6, .6) if big else (6.6, .2)): funnel(L, zf, d, 8.4, 1.45 if big else 1.25, 5, 1.35 if big else 1.15, cap='hood', pipes=4)
    for s in (-1, 1):
        for z in ((-13.4, -4.6, 13.2) if big else (-11.8, 11.6)):
            mount(L, 'b2', (s * (w - 1.35), d, z), (15, 165) if s > 0 else (-165, -15), 2, 2.7, .50)
        for z in (3.4, -1.4) if big else (3.0,):
            mount(L, 'shield', (s * (w - 1.2), d, z), (15, 165) if s > 0 else (-165, -15), 2, 1.9, .46, elev=(-5, 75))
        mount(L, 'aa', (s * (x - .7), aft, -8.0), (10, 170) if s > 0 else (-170, -10), 4, 1.15, .16)
        mount(L, 'aa', (s * (x - .5), r, f1 - .9), (0, 160) if s > 0 else (-160, 0), 4, 1.15, .16)
        boat(S, s * 3.0, d + .62, 5.0 * k, 3.6, deck=d) if big else boat(S, s * 2.4, d + .62, 3.4, 3.0, deck=d)
        for z in (f0 - 1.2,): cowl(L, s * 2.6, d, z, 1.1, .16)
        raft(L, s * (x + .9), d, f0 + 3); raft(L, s * (x + .9), d, zaft + 1)
        derrick(L, s * 3.4, d, za - 6.4, 4.6, 3.6, 180 - s * 24, r=.16)
    zc = za - 10.4
    catapult(L, d, zc, 6.4)
    seaplane(L, 2.1 if big else 1.9, d, zc + 3.2, 3.0)
    scuttles(S, -half * .82, f0 - 1.6, 1.5, 1.25, skip=[(-19.8, -16.3)])
    scuttles(S, f0, half * .84, 1.5, 2.0)
    anchors(S, half * .83, half * .90)
    dress(S, (-half * .93, -half * .80, half * .76), vents=((1.7, half * .76), (-1.7, half * .76)), hatches=((0, half * .775),), reels=((1.6, -half * .9), (-1.6, -half * .9)), mushrooms=((2.4, -half * .72), (-2.4, -half * .72)))
    lettering(S, text, -half * .90, .50); ensign(S)
    running_gear(S, 3, .46, 1.0, rudders=2)
    return finish(S, 'military', year, 5200 if big else 3700, .275 if big else .31, 3300 if big else 2500, 6, 19, 240000, 6.2)


SOVIET_CAPITAL = {
    'su_marat': partial(gangut, 'marat', 1936, 'МАРАТ', 'bent'),
    'su_oktyabrskaya_revolyutsiya': partial(gangut, 'oktyabrskaya_revolyutsiya', 1936, 'ОКТЯБРЬСКАЯ РЕВОЛЮЦИЯ', 'swept', ('#8e999d', '#56646b', '#b9c1bf')),
    'su_parizhskaya_kommuna': partial(gangut, 'parizhskaya_kommuna', 1936, 'ПАРИЖСКАЯ КОММУНА', 'raked', None, .45, True, '#727d85'),
    'su_arkhangelsk': arkhangelsk,
    'su_sovetsky_soyuz': partial(unfinished, 'sovetsky_soyuz', 1943, 45, 6.6, True, 'СОВЕТСКИЙ СОЮЗ'),
    'su_kronshtadt': partial(unfinished, 'kronshtadt', 1943, 41, 5.3, True, 'КРОНШТАДТ'),
}
